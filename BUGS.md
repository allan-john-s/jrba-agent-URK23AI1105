# Bugs Fixed in `agent_utils.py`

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `should_stop` | Returns `False` when `step == max_steps` instead of stopping | Used `step > max_steps` instead of `step >= max_steps` | Changed `step > max_steps` to `step >= max_steps` | Starter test `test_should_stop_at_max_steps` failed with `AssertionError` |
| 2 | `parse_tool_call` | Raises `json.JSONDecodeError` on nested JSON objects | `text.find("}")` stopped at the first `}` of `arguments` | Used `json.JSONDecoder().raw_decode(text, start)` | `test_parse_tool_call_nested_json` failed with `JSONDecodeError` |
| 3 | `trim_history` | Drops the system message `messages[0]` when trimming | Returned `messages[-max_messages:]` without preserving `messages[0]` | Kept `[messages[0]] + messages[-(max_messages - 1):]` | `test_trim_history_keeps_system_message` got `['m6', 'm7', 'm8', 'm9']` instead of `['S', 'm7', 'm8', 'm9']` |
| 4 | `should_stop` | Raises `KeyError` when `"tool_calls"` is missing from `response` | Accessed `response["tool_calls"]` directly | Changed to `response.get("tool_calls")` | `test_should_stop_missing_tool_calls` failed with `KeyError: 'tool_calls'` |
| 5 | `is_repeated_call` | Returns `True` for same tool name even when arguments differ | Only compared `previous["name"] == current["name"]` | Also compared `previous.get("arguments", {}) == current.get("arguments", {})` | `test_is_repeated_call_checks_arguments` got `True` instead of `False` |
| 6 | `estimate_tokens` | Rounds token count down instead of up | Used floor division `len(text) // 4` | Changed to ceiling division `(len(text) + 3) // 4` | `test_estimate_tokens_rounds_up` got `1` instead of `2` for `"abcde"` |
