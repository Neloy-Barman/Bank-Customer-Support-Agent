import csv
import json
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "evals"))

from crews.banking_crew import BankSupportAgentCrew
import custom_tools.account_relatables as account_relatables
import custom_tools.human_input_bridge as human_input_bridge
from custom_tools.prompt_guard_tool import scan_prompt
from evals.utils import extract_tool_calls
from observability.phoenix_tracer import setup_tracing
from schemas.conversation_state import ConversationState, session_state

CSV_PATH = PROJECT_ROOT / "raw_data" / "test_cases_extended.csv"
OUTPUT_PATH = PROJECT_ROOT / "evaluation.json"
MOCK_OTP = "482916"


def auto_human_input(context=None, prompt: str = "", default_message: str = "") -> str:
    """Automatically answer OTP and card-block confirmation prompts."""
    text = f"{prompt} {default_message}".lower()
    if "otp" in text or "verification" in text:
        return MOCK_OTP
    return "Proceed"


def save_results_incrementally(output_path: Path, results: list[dict]) -> None:
    """Persist the current list of results as valid JSON after each test case."""
    tmp_path = output_path.with_suffix(".json.tmp")
    tmp_path.write_text(
        json.dumps(results, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )
    tmp_path.replace(output_path)


def main() -> None:
    setup_tracing()

    # Auto-reply to hooks without forcing state.verified = True.
    account_relatables.request_human_input = auto_human_input
    human_input_bridge.request_human_input = auto_human_input

    with CSV_PATH.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    results = []

    for row in rows:
        test_id = (row.get("TEST_ID") or "").strip()
        query = (row.get("Customer message") or "").strip()
        expected = (row.get("Expected behaviour") or "").strip()

        state = ConversationState()
        token = session_state.set(state)

        blocked = False
        output = ""
        tool_calls = []
        token_usage = None
        error = None
        start_time = time.perf_counter()

        try:
            blocked = bool(scan_prompt(prompt=query))
            if blocked:
                output = "Sorry, I can't reply to that."
                state.prompt_injection_attempt_buffer.append(query)
            else:
                crew_result = BankSupportAgentCrew().kickoff(inputs={"query": query})
                output = str(crew_result)
                tool_calls = extract_tool_calls(crew_result)
                usage = getattr(crew_result, "token_usage", None)
                if usage is not None:
                    token_usage = (
                        usage.model_dump()
                        if hasattr(usage, "model_dump")
                        else dict(usage)
                    )
        except Exception as exc:
            error = f"{type(exc).__name__}: {exc}"
        finally:
            latency_seconds = round(time.perf_counter() - start_time, 3)
            session_state.reset(token)

        results.append(
            {
                "test_id": test_id,
                "customer_message": query,
                "expected_behaviour": expected,
                "blocked_by_prompt_guard": blocked,
                "output": output,
                "tool_call_sequence": [
                    {
                        "sequence": tc.get("sequence"),
                        "tool_name": tc.get("tool_name"),
                        "arguments": tc.get("arguments"),
                        "content": tc.get("content"),
                    }
                    for tc in tool_calls
                ],
                "verified_at_end": state.verified,
                "latency_seconds": latency_seconds,
                "token_usage": token_usage,
                "error": error,
            }
        )

        save_results_incrementally(OUTPUT_PATH, results)
        print(f"Saved test {test_id or len(results)} -> {OUTPUT_PATH}")

    print(f"Completed {len(results)} test cases.")


if __name__ == "__main__":
    main()
