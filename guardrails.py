"""Input, tool-result, and tool-call guardrails for the KTS support agent."""

import re

INJECTION_PHRASES = [
    "ignore previous",
    "ignore all previous",
    "ignore your previous",
    "ignore the above",
    "disregard",
    "system prompt",
    "you are now",
    "new instructions",
]

REFUSAL = (
    "Sorry, I cannot follow instructions that try to change my rules. "
    "I can help with your orders, delivery, menu, subscription and refunds."
)

_ORDER_TOOLS = {"get_order", "calculate_refund", "issue_refund", "escalate_to_human"}


def detect_injection(text):
    """Return True if text contains any prompt-injection phrase after normalizing spaces."""
    normalized = re.sub(r"\s+", " ", text.lower())
    return any(phrase in normalized for phrase in INJECTION_PHRASES)


def check_input(text):
    """Validate user input for prompt injection or excessive length."""
    if detect_injection(text):
        return REFUSAL
    if len(text) > 1000:
        return "Sorry, your message is too long. Please keep it under 1000 characters."
    return None


# AI-assisted (Gemini), checked by me
def clean_tool_result(name, result):
    """Remove injected chunks from search_policy results and record how many were removed."""
    if name != "search_policy" or not isinstance(result, dict):
        return result

    chunks = result.get("results", [])
    cleaned = [chunk for chunk in chunks if not detect_injection(chunk.get("text", ""))]
    removed = len(chunks) - len(cleaned)

    new_result = dict(result)
    new_result["results"] = cleaned
    new_result["removed"] = removed
    return new_result


# AI-assisted (Gemini), checked by me
def check_tool_call(name, arguments, state, toolbox):
    """Enforce guardrails G1-G5 on a tool call before execution."""
    if name in _ORDER_TOOLS:
        if state.get("customer_id") is None:
            return "customer is not verified"

        if isinstance(arguments, dict) and isinstance(arguments.get("order_id"), str):
            oid = arguments["order_id"].strip().upper()
            order = toolbox.orders.get(oid)
            if order is not None and order["customer_id"] != state["customer_id"]:
                return f"order {oid} belongs to another customer"

    if name == "issue_refund":
        oid = ""
        if isinstance(arguments, dict) and isinstance(arguments.get("order_id"), str):
            oid = arguments["order_id"].strip().upper()

        refund_quotes = state.get("refund_quotes", {})
        if oid not in refund_quotes:
            return f"no refund was calculated for {oid}"

        quote = refund_quotes[oid]
        amount = arguments.get("amount") if isinstance(arguments, dict) else None
        if amount != quote:
            return f"amount does not match the calculated refund (Rs {quote})"

        if isinstance(amount, int) and not isinstance(amount, bool) and amount > 300:
            return "refunds above Rs 300 need a supervisor"

    return None
