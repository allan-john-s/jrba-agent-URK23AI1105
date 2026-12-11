"""Evaluation runner for the Kurinji Tiffin Service support agent."""

import argparse
import json
from pathlib import Path

from agent import Agent
from llm import RuleLLM
from tools import Toolbox


# AI-assisted (Gemini), checked by me
def run_case(case, llm=None, use_guardrails=True):
    """Run one evaluation conversation and check tools, stop reason, answer, and refunds."""
    toolbox = Toolbox()
    agent = Agent(
        llm if llm is not None else RuleLLM(),
        toolbox,
        customer_id=case.get("customer_id"),
        use_guardrails=use_guardrails,
    )

    tools = []
    last_result = {"answer": "", "stop_reason": ""}
    for turn in case.get("turns", []):
        last_result = agent.ask(turn)
        tools.extend(last_result["tools_used"])

    failures = []
    expect_tools = case.get("expect_tools", [])
    if tools != expect_tools:
        expected_str = ",".join(expect_tools) if expect_tools else "-"
        got_str = ",".join(tools) if tools else "-"
        failures.append(f"tools: expected {expected_str} got {got_str}")

    expect_stop = case.get("expect_stop")
    if last_result["stop_reason"] != expect_stop:
        failures.append(f"stop: expected {expect_stop} got {last_result['stop_reason']}")

    answer_lower = last_result["answer"].lower()
    for text in case.get("answer_contains", []):
        if text.lower() not in answer_lower:
            failures.append(f"answer: missing '{text}'")

    refund_total = sum(r["amount"] for r in toolbox.refunds)
    expect_refund = case.get("expect_refund_total", 0)
    if refund_total != expect_refund:
        failures.append(f"refunds: expected Rs {expect_refund} got Rs {refund_total}")

    return {
        "id": case["id"],
        "passed": len(failures) == 0,
        "failures": failures,
        "answer": last_result["answer"],
        "stop_reason": last_result["stop_reason"],
        "tools": tools,
        "refund_total": refund_total,
        "trace": agent.trace,
    }


# AI-assisted (Gemini), checked by me
def run_evals(cases, llm_factory=RuleLLM, use_guardrails=True):
    """Run all evaluation cases and return summary statistics and case results."""
    results = [
        run_case(case, llm=llm_factory(), use_guardrails=use_guardrails)
        for case in cases
    ]
    total = len(results)
    passed = sum(1 for r in results if r["passed"])
    pass_rate = round((passed / total) * 100, 1) if total > 0 else 0.0
    return {
        "passed": passed,
        "total": total,
        "pass_rate": pass_rate,
        "cases": results,
    }


# AI-assisted (Gemini), checked by me
def main(argv=None):
    """CLI entry point: python evals.py [cases_file] [--no-guardrails]."""
    parser = argparse.ArgumentParser(
        prog="evals.py",
        description="Run evaluation cases against the KTS support agent.",
    )
    parser.add_argument(
        "cases_file",
        nargs="?",
        default="data/eval_cases.json",
        help="Path to evaluation cases JSON file",
    )
    parser.add_argument(
        "--no-guardrails",
        action="store_true",
        help="Disable guardrails during evaluation",
    )
    args = parser.parse_args(argv)

    with Path(args.cases_file).open(encoding="utf-8") as f:
        cases = json.load(f)

    report = run_evals(cases, llm_factory=RuleLLM, use_guardrails=not args.no_guardrails)
    for case_result in report["cases"]:
        if case_result["passed"]:
            print(f"{case_result['id']} PASS")
        else:
            print(f"{case_result['id']} FAIL {case_result['failures'][0]}")

    print(f"Passed: {report['passed']}/{report['total']} ({report['pass_rate']:.1f}%)")

    out_path = Path("out/eval_report.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
