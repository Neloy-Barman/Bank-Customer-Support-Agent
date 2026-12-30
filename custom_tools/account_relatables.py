from db.connection import get_connection
from crewai.tools import tool
from schemas.conversation_state import session_state
from crewai.hooks import before_tool_call
from custom_tools.handoff_tool import human_handoff
from custom_tools.human_input_bridge import request_human_input

MOCK_OTP = "482916"


@before_tool_call(
    tools=[
        "get_account_balance",
        "get_card_status",
        "block_card",
    ],
)
def verify_customer(context) -> bool | None:
    """Verify the customer immediately before fetching the account balance."""

    # Use your existing state exactly as it is.
    state = session_state.get()

    # 1. Already verified: allow the original balance tool to execute.
    if state.verified:
        return None

    # 2. Not verified: ask for OTP while attempts are available.
    # verification_retry_count is treated as the number of attempts remaining.
    while state.verification_retry_count > 0:
        otp = request_human_input(
            context=context,
            prompt="Customer verification is required to continue.",
            default_message=(
                "Enter OTP "
                f"({state.verification_retry_count} attempt(s) remaining).\n"
                "Enter `E` to exit."
            ),
        ).strip()

        # The user cancelled verification: leave the loop and deny this tool call.
        if otp.lower() == "e":
            print(
                "Verification cancelled. "
                "The requested operation will not be executed."
            )
            return False

        if otp == MOCK_OTP:
            # Correct OTP: remember verification and allow the original tool call.
            state.verified = True
            print("Verification successful. Fetching account balance...")
            return None

        # Incorrect OTP: consume one attempt.
        state.verification_retry_count -= 1

        if state.verification_retry_count > 0:
            print(
                "Incorrect OTP. "
                f"{state.verification_retry_count} attempt(s) remaining."
            )

    print("Verification failed. The requested operation will not be executed.")
    handoff_response = human_handoff.run(reason="OTP Verification Failed")
    print(f"Handoff Response: {handoff_response}")
    return False


@tool()
def get_account_balance(account_id: str) -> dict | None:
    """Get the available balance, currency, and status for a customer account.

    Args:
        account_id: Customer account ID.
    """
    state = session_state.get()
    print(
        f"[get_account_balance] session_state={state.model_dump() if state else None}"
    )

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT account_id, currency, balance, account_status
                FROM customers
                WHERE account_id = %s
                """,
                (account_id,),
            )
            row = cur.fetchone()

    if row is None:
        return None

    return {
        "account_id": row[0],
        "currency": row[1],
        "available_balance": float(row[2]),
        "status": row[3],
    }


@tool()
def get_card_status(account_id: str) -> dict | None:
    """Get the card status and last four digits for a customer account.

    Args:
        account_id: Customer account ID.
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT card_last4, card_status
                FROM customers
                WHERE account_id = %s
                """,
                (account_id,),
            )
            row = cur.fetchone()

    if row is None:
        return None

    return {
        "card_last4": row[0],
        "status": row[1],
    }


@before_tool_call(tools=["block_card"])
def confirm_block_card(context) -> bool | None:
    """Ask for approval after verification and before blocking the card."""

    while True:
        answer = (
            request_human_input(
                context=context,
                prompt="Do you want to block this card?",
                default_message=(
                    "Type 'Proceed' to block the card " "or 'Discard' to cancel:"
                ),
            )
            .strip()
            .lower()
        )

        if answer == "proceed":
            print("Approval received. Blocking the card...")
            # Allow the original block_card tool call to execute.
            return None

        if answer == "discard":
            print("Card block cancelled. No changes were made.")
            # Deny the tool call; block_card will not access the database.
            return False

        print("Please type 'proceed' or 'discard'.")


@tool()
def block_card(account_id: str, reason: str) -> dict[str, bool | str]:
    """Block the card for a customer account and record the reason.

    Args:
        account_id: Customer account ID.
        reason: Reason for blocking the card.
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE customers
                SET card_status = 'blocked', card_block_reason = %s
                WHERE account_id = %s
                RETURNING card_last4
                """,
                (reason.strip(), account_id),
            )
            updated = cur.fetchone()

    if updated is None:
        return {"success": False, "reference": ""}

    return {
        "success": True,
        "reference": f"Card ending {updated[0]} is blocked",
    }
