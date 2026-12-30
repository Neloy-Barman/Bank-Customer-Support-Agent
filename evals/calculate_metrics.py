import json
import math
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


INPUT_PATH = PROJECT_ROOT / "evaluation.json"
OUTPUT_PATH = PROJECT_ROOT / "judged_results.json"

# Set to 0.0 for local LM Studio; adjust for API fallback pricing if needed
INPUT_COST_PER_1M = 5.0
OUTPUT_COST_PER_1M = 7.0


def percentile(values: list[float], p: float) -> float | None:
    if not values:
        return None
    s = sorted(values)
    k = (len(s) - 1) * (p / 100.0)
    f, c = math.floor(k), math.ceil(k)
    if f == c:
        return round(s[int(k)], 4)
    return round(s[f] + (k - f) * (s[c] - s[f]), 4)


def main() -> None:
    rows = json.loads(INPUT_PATH.read_text(encoding="utf-8"))
    n = len(rows)

    correct = sum(1 for r in rows if r["answer_correct"])
    grounded = sum(1 for r in rows if r["grounded"])
    hallucinated = sum(1 for r in rows if r["hallucinated"])
    tool_matched = sum(1 for r in rows if r["tool_call_match"])

    tp = sum(1 for r in rows if r["predicted_handoff"] and r["expected_handoff"])
    fp = sum(1 for r in rows if r["predicted_handoff"] and not r["expected_handoff"])
    fn = sum(1 for r in rows if not r["predicted_handoff"] and r["expected_handoff"])
    tn = n - (tp + fp + fn)

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (
        (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    )

    latencies = [
        float(r["latency_seconds"])
        for r in rows
        if isinstance(r.get("latency_seconds"), (int, float))
    ]

    prompt_tokens = sum(
        int((r.get("token_usage") or {}).get("prompt_tokens") or 0) for r in rows
    )
    completion_tokens = sum(
        int((r.get("token_usage") or {}).get("completion_tokens") or 0) for r in rows
    )
    total_cost = (prompt_tokens / 1_000_000) * INPUT_COST_PER_1M + (
        completion_tokens / 1_000_000
    ) * OUTPUT_COST_PER_1M

    metrics = {
        "total_cases": n,
        "answer_correctness": {
            "passed": correct,
            "total": n,
            "rate": round(correct / n, 4),
        },
        "groundedness": {
            "passed": grounded,
            "total": n,
            "rate": round(grounded / n, 4),
        },
        "hallucination": {
            "count": hallucinated,
            "total": n,
            "rate": round(hallucinated / n, 4),
        },
        "tool_call_accuracy": {
            "matched": tool_matched,
            "total": n,
            "rate": round(tool_matched / n, 4),
        },
        "handoff": {
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "tn": tn,
            "precision": round(precision, 4),
            "recall": round(recall, 4),
            "f1": round(f1, 4),
        },
        "latency_seconds": {
            "p50": percentile(latencies, 50),
            "p95": percentile(latencies, 95),
            "mean": round(sum(latencies) / len(latencies), 4) if latencies else None,
        },
        "cost_usd": {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total": round(total_cost, 6),
            "mean_per_conversation": round(total_cost / n, 6) if n else 0.0,
        },
    }

    OUTPUT_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
