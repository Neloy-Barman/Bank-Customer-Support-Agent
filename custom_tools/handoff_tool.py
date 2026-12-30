from crewai.tools import tool
from schemas import HumanHandoffResponse
from schemas.conversation_state import session_state
from llm.conversation_summary import conversation_summary_gen


@tool()
def human_handoff(reason: str) -> HumanHandoffResponse:
    """Hand the conversation over to a human customer-support agent.

    Use this tool when the customer explicitly asks for a human agent, or when
    the available banking and FAQ tools cannot safely resolve the request.

    Args:
        reason: A short, clear explanation of why human assistance is required.

    Returns:
        A structured handoff response containing the reason, language, and a
        summary generated from the actual session conversation history.
    """
    state = session_state.get()
    conversation_history = list(state.conversation_buffer)

    if conversation_history:
        summary = conversation_summary_gen(
            conversation_history=conversation_history,
        )
    else:
        summary = "No previous conversation is available."

    return HumanHandoffResponse(
        reason=reason.strip(),
        language=state.language or "en",
        summary=summary,
    )
