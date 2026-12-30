def extract_tool_calls(result):
    """Extract tool calls (with sequence numbers) from a crew run result."""
    tool_calls_list = []
    try:
        tasks_output = getattr(result, "tasks_output", None) or []
        if not tasks_output:
            return tool_calls_list
        messages = getattr(tasks_output[0], "messages", None) or []
        results_map = {
            m.get("tool_call_id"): m for m in messages if "tool_call_id" in m
        }
        seq = 0
        for msg in messages:
            if "tool_calls" in msg and msg["tool_calls"]:
                seq += 1
                for tc in msg["tool_calls"]:
                    res_msg = results_map.get(tc.get("id"), {}) or {}
                    tool_calls_list.append(
                        {
                            "sequence": seq,
                            "tool_name": tc.get("function", {}).get("name"),
                            "arguments": tc.get("function", {}).get("arguments"),
                            "content": res_msg.get("content", ""),
                        }
                    )
    except Exception as e:
        print(f"Error extracting tool calls: {e}")
    return tool_calls_list
