"""Guardrails for the KTS support agent (stub for Task 2; completed in Task 3)."""


def check_input(text):
    """Check user input before sending it to the model."""
    return None


def check_tool_call(name, arguments, state, toolbox):
    """Check a tool call before executing it."""
    return None


def clean_tool_result(name, result):
    """Clean a tool result before sending it back to the model."""
    return result
