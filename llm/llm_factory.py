from crewai import LLM
from pydantic import BaseModel
from typing import List, Dict

from config.llm_conf import (
    LLM_API_KEY,
    LLM_BASE_URL,
    LLM_MODEL,
    LLM_TEMPERATURE,
    FALLBACK_LLM_API_KEY,
    FALLBACK_LLM_BASE_URL,
    FALLBACK_LLM_MODEL,
)


def get_llm(temperature: float | None = None) -> LLM:
    return LLM(
        model=LLM_MODEL,
        api_key=LLM_API_KEY,
        base_url=LLM_BASE_URL,
        temperature=LLM_TEMPERATURE if temperature is None else temperature,
    )


class LLMFactory:
    def __init__(
        self,
        temperature: float = 0.3,
        max_completion_tokens: int = 1024,
    ):
        self.primary_llm = self._build_llm(
            model=LLM_MODEL,
            api_key=LLM_API_KEY,
            base_url=LLM_BASE_URL,
            temperature=temperature,
            max_completion_tokens=max_completion_tokens,
        )
        self.fallback_llm = self._build_llm(
            model=FALLBACK_LLM_MODEL,
            api_key=FALLBACK_LLM_API_KEY,
            base_url=FALLBACK_LLM_BASE_URL,
            temperature=temperature,
            max_completion_tokens=max_completion_tokens,
        )

    def _build_llm(
        self,
        *,
        model: str,
        api_key: str,
        base_url: str,
        temperature: float,
        max_completion_tokens: int | None,
    ) -> LLM:
        kwargs: dict = {
            "model": model,
            "api_key": api_key,
            "base_url": base_url,
            "temperature": temperature,
            "max_completion_tokens": max_completion_tokens,
        }
        return LLM(**kwargs)

    def _call_llm(
        self,
        llm: LLM,
        messages: List[Dict],
        response_model: type[BaseModel] | None = None,
    ):
        if response_model is None:
            response = llm.call(
                messages=messages,
            )
            print(f"Normal Response: {response}, type: {type(response)}")
            result = response
        else:
            response = llm.call(
                messages=messages,
                response_model=response_model,
            )
            # print(f"Normal Response: {response}, type: {type(response)}")
            result = response_model.model_validate(
                response,
            )
        return result

    def make_llm_call(
        self,
        messages: List[Dict],
        response_model: type[BaseModel] | None = None,
    ):
        try:
            return self._call_llm(
                self.primary_llm,
                messages,
                response_model,
            )
        except Exception as e:
            print(f"Exception Message: {e}")
            print("Secondary LLM call required...")
            return self._call_llm(
                self.fallback_llm,
                messages,
                response_model,
            )
