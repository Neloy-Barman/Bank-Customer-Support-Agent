from collections.abc import Callable
from contextvars import ContextVar
from typing import Any

# A browser-specific input function will be supplied later by FastAPI.
# It receives the prompt and default message, then returns the user's response.
HumanInputHandler = Callable[[str, str], str]


human_input_handler: ContextVar[HumanInputHandler | None] = ContextVar(
    "human_input_handler",
    default=None,
)


def request_human_input(
    context: Any,
    *,
    prompt: str,
    default_message: str,
) -> str:
    """Request input from the browser when available, otherwise use CrewAI/CLI."""

    handler = human_input_handler.get()

    # No web handler means your existing CLI behavior remains unchanged.
    if handler is None:
        return context.request_human_input(
            prompt=prompt,
            default_message=default_message,
        )

    # FastAPI will use this path to ask the browser and wait for its response.
    return handler(prompt, default_message)
