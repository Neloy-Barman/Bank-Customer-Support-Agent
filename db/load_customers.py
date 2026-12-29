import csv
import sys
from decimal import Decimal
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from db.connection import get_connection

CSV_PATH = PROJECT_ROOT / "raw_data" / "customer_data.csv"

UPSERT_SQL = """
    INSERT INTO customers (
        account_id, holder_name, currency, balance,
        account_status, card_last4, card_status
    )
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    ON CONFLICT (account_id) DO UPDATE SET
        holder_name = EXCLUDED.holder_name,
        currency = EXCLUDED.currency,
        balance = EXCLUDED.balance,
        account_status = EXCLUDED.account_status,
        card_last4 = EXCLUDED.card_last4,
        card_status = EXCLUDED.card_status
"""


def main() -> None:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS customers (
                    account_id VARCHAR(20) PRIMARY KEY,
                    holder_name VARCHAR(255) NOT NULL,
                    currency VARCHAR(3) NOT NULL,
                    balance NUMERIC(14, 2) NOT NULL,
                    account_status VARCHAR(20) NOT NULL,
                    card_last4 VARCHAR(4) NOT NULL,
                    card_status VARCHAR(20) NOT NULL,
                    card_block_reason TEXT
                )
                """
            )
            cur.execute(
                """
                ALTER TABLE customers
                ADD COLUMN IF NOT EXISTS currency VARCHAR(3)
                """
            )
            cur.execute(
                """
                ALTER TABLE customers
                ADD COLUMN IF NOT EXISTS card_block_reason TEXT
                """
            )

            with CSV_PATH.open(newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                balance_column = next(
                    column
                    for column in reader.fieldnames or []
                    if column.startswith("Balance (")
                )
                currency = balance_column.removeprefix("Balance (").removesuffix(")")
                loaded = 0

                for row in reader:
                    cur.execute(
                        UPSERT_SQL,
                        (
                            row["Account ID"].strip(),
                            row["Holder"].strip(),
                            currency,
                            Decimal(row[balance_column].replace(",", "").strip()),
                            row["Account status"].strip().lower(),
                            row["Card last 4"].strip(),
                            row["Card status"].strip().lower(),
                        ),
                    )
                    loaded += 1

            print(f"Loaded {loaded} customers")


if __name__ == "__main__":
    main()
