from crewai import LLM

from config.llm_conf import (
    LLM_API_KEY,
    LLM_BASE_URL,
    LLM_MODEL,
    LLM_TEMPERATURE,
)


def get_llm(temperature: float | None = None) -> LLM:
    return LLM(
        model=LLM_MODEL,
        api_key=LLM_API_KEY,
        base_url=LLM_BASE_URL,
        temperature=LLM_TEMPERATURE if temperature is None else temperature,
    )
