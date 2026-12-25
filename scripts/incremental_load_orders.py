
import csv
import sqlite3
from pathlib import Path
from datetime import datetime

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
DB_PATH = BASE_DIR / "data" / "database" / "ecommerce.db"

SOURCE_FILES = [
    RAW_DIR / "orders.csv",
    RAW_DIR / "orders_incremental.csv"
]

def get_value(row, possible_names):
    """Find a column using any of the supplied names."""
    for name in possible_names:
        value = row.get(name)
        if value is not None and value.strip() != "":
            return value.strip()

    return None

def load_incremental_orders():

    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DB_PATH}"
        )

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.cursor()

        # Create the destination table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS incremental_orders (
                tenant_id TEXT NOT NULL,
                order_id INTEGER NOT NULL,
                customer_id INTEGER,
                amount REAL NOT NULL,
                status TEXT,
                loaded_at TEXT,
                PRIMARY KEY (tenant_id, order_id)
            )
        """)

        # Save the latest successfully processed order ID
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS etl_watermark (
                tenant_id TEXT PRIMARY KEY,
                last_order_id INTEGER NOT NULL
            )
        """)

        total_inserted = 0
        total_skipped = 0

        # Process each source CSV file
        for source_file in SOURCE_FILES:

            if not source_file.exists():
                print(f"Source file not found, skipping: {source_file.name}")
                continue

            with open(
                source_file,
                mode="r",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                reader = csv.DictReader(file)

                for row in reader:

                    tenant_id = get_value(
                        row, ["tenant_id"]
                    )

                    order_id_text = get_value(
                        row, ["order_id"]
                    )

                    customer_id_text = get_value(
                        row, ["customer_id"]
                    )

                    amount_text = get_value(
                        row, ["order_amount", "amount"]
                    )

                    status = get_value(
                        row, ["order_status", "status"]
                    )

                    # Basic validation
                    if not tenant_id or not order_id_text or not amount_text:
                        total_skipped += 1
                        continue

                    try:
                        order_id = int(order_id_text)
                        customer_id = (
                            int(customer_id_text)
                            if customer_id_text else None
                        )
                        amount = float(amount_text)

                        if order_id <= 0 or amount <= 0:
                            total_skipped += 1
                            continue

                    except ValueError:
                        total_skipped += 1
                        continue

                    # Read the previous watermark for this tenant
                    cursor.execute("""
                        SELECT last_order_id
                        FROM etl_watermark
                        WHERE tenant_id = ?
                    """, (tenant_id,))

                    result = cursor.fetchone()

                    last_order_id = (
                        result[0] if result else 0
                    )

                    # Only process records above the watermark
                    if order_id <= last_order_id:
                        total_skipped += 1
                        continue

                    loaded_at = datetime.now().isoformat(
                        timespec="seconds"
                    )

                    cursor.execute("""
                        INSERT OR IGNORE INTO incremental_orders
                        (tenant_id, order_id, customer_id,
                         amount, status, loaded_at)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (
                        tenant_id,
                        order_id,
                        customer_id,
                        amount,
                        status,
                        loaded_at
                    ))

                    if cursor.rowcount == 1:
                        total_inserted += 1

                        # Update watermark after successful insert
                        cursor.execute("""
                            INSERT INTO etl_watermark
                            (tenant_id, last_order_id)
                            VALUES (?, ?)
                            ON CONFLICT(tenant_id)
                            DO UPDATE SET
                                last_order_id = excluded.last_order_id
                            WHERE excluded.last_order_id >
                                  etl_watermark.last_order_id
                        """, (tenant_id, order_id))

                    else:
                        total_skipped += 1

        # Commit the data and watermark together
        connection.commit()

        print("\nIncremental loading completed!")
        print(f"New records inserted: {total_inserted}")
        print(f"Records skipped: {total_skipped}")

        print("\nCurrent watermarks:")

        cursor.execute("""
            SELECT tenant_id, last_order_id
            FROM etl_watermark
            ORDER BY tenant_id
        """)

        for tenant_id, last_order_id in cursor.fetchall():
            print(f"{tenant_id}: {last_order_id}")

        print("\nTotal records in incremental_orders:")

        cursor.execute("""
            SELECT COUNT(*) FROM incremental_orders
        """)

        print(cursor.fetchone()[0])

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

if __name__ == "__main__":
    load_incremental_orders()