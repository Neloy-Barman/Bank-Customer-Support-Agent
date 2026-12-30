from db.connection import get_connection
from crewai.tools import tool

MOCK_OTP = "482916"


def verify_customer(account_id: str, otp: str) -> dict[str, bool]:
    return {"verified": otp == MOCK_OTP}


@tool()
def get_account_balance(account_id: str) -> dict | None:
    """Get the available balance, currency, and status for a customer account.

    Args:
        account_id: Customer account ID.
    """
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
