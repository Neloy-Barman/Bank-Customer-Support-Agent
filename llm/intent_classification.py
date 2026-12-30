"""
python -m llm.intent_classification
"""

from llm.llm_factory import get_llm, LLMFactory
from schemas.intent_classification import IntentClassification
from config.classification_llm_conf import SYS_PROMPT


def classify_intent(
    user_query: str,
    temp=0.3,
):

    # Messages
    messages = [
        {
            "role": "system",
            "content": SYS_PROMPT,
        },
        {
            "role": "user",
            "content": user_query,
        },
    ]

    # llm = get_llm(
    #     temperature=temp,
    # )
    # response = llm.call(
    #     messages=messages,
    #     response_model=IntentClassification,
    # )

    response = LLMFactory(
        temperature=temp,
    ).make_llm_call(
        messages=messages,
        response_model=IntentClassification,
    )

    # result = IntentClassification.model_validate_json(response)

    # print(f"Classified Intent: {result.intent.value}")
    # print(f"Detected Language: {result.language.value}")

    return response


if __name__ == "__main__":
    # query = input("Enter your query: ")

    query = "What is my account balance?"

    result = classify_intent(query)
    print(f"RESULT: {result}, Type: {type(result)}")

    print(f"\nClassified Intent: {result.intent.value}")
    print(f"Detected Language: {result.language.value}")
