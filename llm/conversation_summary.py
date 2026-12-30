"""
python -m llm.conversation_summary
"""

from config.summary_gen_llm_conf import SYS_PROMPT
from llm.llm_factory import LLMFactory


def conversation_summary_gen(
    conversation_history: list[dict],
    temp: float = 0.3,
) -> str:
    messages = [
        {
            "role": "system",
            "content": SYS_PROMPT,
        },
        {
            "role": "user",
            "content": str(conversation_history),
        },
    ]

    response = LLMFactory(
        temperature=temp,
        max_completion_tokens=150,
    ).make_llm_call(
        messages=messages,
    )

    summary = str(response).strip()

    print(f"Conversation Summary:\n{summary}")

    return summary


if __name__ == "__main__":
    sample_history = [
        {"role": "user", "content": "Hi, my debit card isn't working at ATMs."},
        {
            "role": "assistant",
            "content": "I can help with that. Has your card been recently locked or reported lost?",
        },
        {
            "role": "user",
            "content": "No, it worked yesterday. Can you check my account status?",
        },
    ]

    result = conversation_summary_gen(sample_history, temp=0.3)
    print(f"\nRESULT: {result}, Type: {type(result)}")
