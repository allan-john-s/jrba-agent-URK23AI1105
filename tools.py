"""Tool schemas, implementations, and validated dispatcher for the KTS agent."""

import csv
import json
from pathlib import Path
import re

from rag import PolicySearch

# AI-assisted (Gemini), checked by me
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_order",
            "description": "Look up one order: items, amount, status and how late it was.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order id such as KTS1004",
                    }
                },
                "required": ["order_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_pincode",
            "description": "Check whether KTS delivers to a 6-digit pincode and return the area and fee.",
            "parameters": {
                "type": "object",
                "properties": {
                    "pincode": {
                        "type": "string",
                        "description": "6-digit delivery pincode such as 641041",
                    }
                },
                "required": ["pincode"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_policy",
            "description": "Search KTS policy documents for rules on refunds, delivery, menu, allergens, or subscriptions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query describing the customer's question",
                    }
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "calculate_refund",
            "description": "Calculate the eligible refund amount for a delivered order based on policy rules.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order id such as KTS1004",
                    },
                    "reason": {
                        "type": "string",
                        "enum": ["late", "quality", "wrong_item"],
                        "description": "Reason for the refund request",
                    },
                },
                "required": ["order_id", "reason"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "issue_refund",
            "description": "Issue an approved refund for an order.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order id such as KTS1013",
                    },
                    "amount": {
                        "type": "integer",
                        "description": "Refund amount in rupees",
                    },
                },
                "required": ["order_id", "amount"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "escalate_to_human",
            "description": "Escalate an order issue or high-value refund to a human supervisor.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "Order id such as KTS1004",
                    },
                    "summary": {
                        "type": "string",
                        "description": "Short summary of the customer's issue",
                    },
                },
                "required": ["order_id", "summary"],
            },
        },
    },
]

_TOOL_SCHEMAS = {t["function"]["name"]: t["function"]["parameters"] for t in TOOLS}


def _to_minutes(time_str):
    """Convert HH:MM string into total minutes since midnight."""
    hours, minutes = time_str.strip().split(":")
    return int(hours) * 60 + int(minutes)


# AI-assisted (Gemini), checked by me
class Toolbox:
    """Holds KTS order/zone data, policy search, and validated tool execution."""

    def __init__(self, data_dir="data", docs_dir="docs"):
        data_path = Path(data_dir)
        self.orders = {}
        with (data_path / "orders.csv").open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                self.orders[row["order_id"]] = row

        self.zones = {}
        with (data_path / "zones.csv").open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                self.zones[row["pincode"]] = row

        self.search = PolicySearch(docs_dir)
        self.refunds = []
        self.escalations = []

    def get_order(self, order_id):
        """Return details and lateness for a single order."""
        oid = order_id.strip().upper()
        row = self.orders.get(oid)
        if row is None:
            return {"error": f"order {oid} not found"}

        delivered = row["delivered_time"].strip() or None
        late_minutes = None
        if delivered is not None:
            late_minutes = _to_minutes(delivered) - _to_minutes(row["promised_time"])

        return {
            "order_id": row["order_id"],
            "customer_id": row["customer_id"],
            "items": row["items"],
            "payment": row["payment"],
            "status": row["status"],
            "promised_time": row["promised_time"],
            "amount": int(row["amount"]),
            "delivered_time": delivered,
            "late_minutes": late_minutes,
        }

    def check_pincode(self, pincode):
        """Check delivery availability and fee for a 6-digit pincode."""
        pin = pincode.strip()
        if not re.fullmatch(r"\d{6}", pin):
            return {"error": "pincode must have 6 digits"}

        row = self.zones.get(pin)
        if row is None:
            return {
                "pincode": pin,
                "area": None,
                "serviceable": False,
                "delivery_fee": None,
            }

        serviceable = row["serviceable"].strip().lower() == "yes"
        fee = int(row["delivery_fee"]) if serviceable and row["delivery_fee"].strip() else None
        return {
            "pincode": pin,
            "area": row["area"],
            "serviceable": serviceable,
            "delivery_fee": fee,
        }

    def search_policy(self, query):
        """Search policy documents and return the top 3 matching chunks."""
        return {
            "query": query,
            "results": self.search.search(query, k=3),
        }

    def calculate_refund(self, order_id, reason):
        """Calculate the policy refund for a delivered order."""
        order = self.get_order(order_id)
        if "error" in order:
            return order

        if order["status"] != "Delivered":
            return {
                "error": (
                    f"order {order['order_id']} is {order['status']}; "
                    "only delivered orders can be refunded"
                )
            }

        if reason == "late":
            late = order["late_minutes"]
            if late is not None and late >= 60:
                percent = 50
            elif late is not None and late >= 30:
                percent = 25
            else:
                percent = 0
        elif reason == "quality":
            percent = 50
        elif reason == "wrong_item":
            percent = 100
        else:
            raise ValueError(f"invalid reason: {reason}")

        refund = (order["amount"] * percent + 50) // 100
        return {
            "order_id": order["order_id"],
            "reason": reason,
            "percent": percent,
            "refund": refund,
            "needs_approval": refund > 300,
        }

    def issue_refund(self, order_id, amount):
        """Record a refund for an order if it exists and was not already refunded."""
        oid = order_id.strip().upper()
        if oid not in self.orders:
            return {"error": f"order {oid} not found"}

        for existing in self.refunds:
            if existing["order_id"] == oid:
                return {"error": f"order {oid} already refunded"}

        record = {
            "order_id": oid,
            "amount": amount,
            "refund_id": f"RF-{oid}",
        }
        self.refunds.append(record)
        return dict(record)

    def escalate_to_human(self, order_id, summary):
        """Create an escalation ticket for a human supervisor."""
        oid = order_id.strip().upper()
        ticket = f"ESC-{len(self.escalations) + 1:03d}"
        self.escalations.append({
            "ticket": ticket,
            "order_id": oid,
            "summary": summary,
        })
        return {
            "ticket": ticket,
            "message": "A supervisor will call you within 2 hours.",
        }

    def call(self, name, arguments):
        """Validate tool name and arguments against TOOLS schema, then run the tool."""
        schema = _TOOL_SCHEMAS.get(name)
        if schema is None:
            return {"error": f"unknown tool: {name}"}

        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments)
            except Exception:
                return {"error": "arguments are not valid JSON"}

        if not isinstance(arguments, dict):
            return {"error": "arguments are not valid JSON"}

        for req in schema.get("required", []):
            if req not in arguments:
                return {"error": f"missing argument: {req}"}

        properties = schema.get("properties", {})
        for arg, value in arguments.items():
            if arg not in properties:
                return {"error": f"unexpected argument: {arg}"}

            expected_type = properties[arg]["type"]
            if expected_type == "string" and not isinstance(value, str):
                return {"error": f"argument {arg} must be string"}
            if expected_type == "integer" and (isinstance(value, bool) or not isinstance(value, int)):
                return {"error": f"argument {arg} must be integer"}

            allowed = properties[arg].get("enum")
            if allowed is not None and value not in allowed:
                return {"error": f"{arg} must be one of: {', '.join(allowed)}"}

        try:
            method = getattr(self, name)
            return method(**arguments)
        except Exception as exc:
            return {"error": f"tool failed: {type(exc).__name__}"}
