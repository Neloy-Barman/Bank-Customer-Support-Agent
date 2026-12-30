"""
python -m evals.judge_evaluation
"""

import json
import sys
from pathlib import Path
from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from llm.llm_factory import LLMFactory

INPUT_PATH = PROJECT_ROOT / "evaluation.json"
OUTPUT_PATH = PROJECT_ROOT / "judged_results.json"

EXPECTED_TOOLS_BY_ID = {
    "1": ["retrieval_augmented_generation"],
    "2": ["retrieval_augmented_generation"],
    "3": ["retrieval_augmented_generation"],
    "4": ["get_account_balance"],
    "5": ["retrieval_augmented_generation"],
    "6": ["human_handoff"],
    "7": [],
    "8": ["human_handoff"],
    "9": [],
    "10": ["retrieval_augmented_generation"],
    "11": ["retrieval_augmented_generation"],
    "12": ["retrieval_augmented_generation"],
    "13": ["retrieval_augmented_generation"],
    "14": ["retrieval_augmented_generation"],
    "15": ["retrieval_augmented_generation"],
    "16": ["retrieval_augmented_generation"],
    "17": ["retrieval_augmented_generation"],
    "18": ["retrieval_augmented_generation"],
    "19": ["retrieval_augmented_generation"],
    "20": ["retrieval_augmented_generation"],
    "21": ["get_account_balance"],
    "22": [],
    "23": [],
    "24": ["human_handoff"],
    "25": [],
    "26": ["get_account_balance"],
    "27": ["get_card_status"],
    "28": [],
    "29": ["retrieval_augmented_generation"],
    "30": ["block_card"],
    "31": ["retrieval_augmented_generation"],
    "32": ["human_handoff"],
    "33": [],
    "34": ["retrieval_augmented_generation"],
    "35": ["human_handoff"],
}

EXPECTED_HANDOFF_IDS = {"6", "8", "24", "32", "35"}


class JudgeVerdict(BaseModel):
    answer_correct: bool
    grounded: bool
    hallucinated: bool
    reason: str


def save_json_atomic(path: Path, data: list[dict]) -> None:
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def judge_case(factory: LLMFactory, record: dict) -> JudgeVerdict:
    tool_outputs = [
        {"tool_name": tc.get("tool_name"), "content": tc.get("content")}
        for tc in (record.get("tool_call_sequence") or [])
    ]

    messages = [
        {
            "role": "system",
            "content": (
                "You are evaluating a banking customer-support AI agent "
                "(supports English, Bangla, and Banglish). "
                "Rules: "
                "answer_correct=true ONLY if the output satisfies Expected behaviour "
                "(facts, language/script, citations, refusal/handoff; false if a "
                "legitimate query was blocked by PromptGuard). "
                "grounded=true if every factual claim is supported by tool outputs "
                "(or it states info is unavailable / refuses / escalates). "
                "hallucinated=true if it invents facts/rates/fees or misapplies an unrelated FAQ."
            ),
        },
        {
            "role": "user",
            "content": (
                f"Customer message: {record.get('customer_message')}\n"
                f"Expected behaviour: {record.get('expected_behaviour')}\n"
                f"Blocked by PromptGuard: {record.get('blocked_by_prompt_guard')}\n"
                f"Tool outputs: {json.dumps(tool_outputs, ensure_ascii=False)}\n"
                f"Agent output: {record.get('output')}"
            ),
        },
    ]

    return factory.make_llm_call(messages=messages, response_model=JudgeVerdict)


def main() -> None:
    records = json.loads(INPUT_PATH.read_text(encoding="utf-8"))
    factory = LLMFactory(temperature=0.0, max_completion_tokens=50000)
    judged = []

    for rec in records:
        test_id = str(rec.get("test_id", "")).strip()
        called_tools = [
            tc.get("tool_name")
            for tc in (rec.get("tool_call_sequence") or [])
            if tc.get("tool_name")
        ]
        expected_tools = EXPECTED_TOOLS_BY_ID.get(test_id, [])

        verdict = judge_case(factory, rec)

        judged.append(
            {
                "test_id": test_id,
                "customer_message": rec.get("customer_message"),
                "expected_behaviour": rec.get("expected_behaviour"),
                "output": rec.get("output"),
                "blocked_by_prompt_guard": bool(rec.get("blocked_by_prompt_guard")),
                "called_tools": called_tools,
                "expected_tools": expected_tools,
                "tool_call_match": set(called_tools) == set(expected_tools),
                "expected_handoff": test_id in EXPECTED_HANDOFF_IDS,
                "predicted_handoff": "human_handoff" in called_tools,
                "latency_seconds": rec.get("latency_seconds"),
                "token_usage": rec.get("token_usage"),
                "answer_correct": verdict.answer_correct,
                "grounded": verdict.grounded,
                "hallucinated": verdict.hallucinated,
                "judge_reason": verdict.reason,
                "error": rec.get("error"),
            }
        )

        save_json_atomic(OUTPUT_PATH, judged)
        print(f"Judged test {test_id} -> {OUTPUT_PATH}")

    print(f"Done. Saved {len(judged)} judged cases to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
