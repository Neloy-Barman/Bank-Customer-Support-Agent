from schemas import HumanHandoffResponse


def human_handoff(reason: str) -> HumanHandoffResponse:
    return HumanHandoffResponse(
        reason=reason,
        language="en",
        summary="Dummy conversation summary.",
    )
