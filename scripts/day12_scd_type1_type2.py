
import sqlite3
from pathlib import Path
from datetime import date, timedelta

# ---------------------------------------------
# 1. DATABASE LOCATION
# ---------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = (
    BASE_DIR
    / "data"
    / "database"
    / "ecommerce.db"
)

TODAY = date.today()
YESTERDAY = TODAY - timedelta(days=1)

connection = sqlite3.connect(DB_PATH)
connection.execute("PRAGMA foreign_keys = ON")

try:
    cursor = connection.cursor()

    # -----------------------------------------
    # 2. READ EXISTING CUSTOMER DATA
    # -----------------------------------------

    customers = cursor.execute("""
        SELECT
            tenant_id,
            customer_id,
            customer_name,
            email
        FROM customers
        ORDER BY tenant_id, customer_id
    """).fetchall()

    if not customers:
        raise ValueError(
            "No customers found. Load customer data first."
        )

    print("Source customer records:", len(customers))

    # -----------------------------------------
    # 3. CREATE SCD TYPE 1 TABLE
    # -----------------------------------------

    cursor.execute("""
        DROP TABLE IF EXISTS scd1_customer_demo
    """)

    cursor.execute("""
        CREATE TABLE scd1_customer_demo (
            tenant_id TEXT NOT NULL,
            customer_id INTEGER NOT NULL,
            customer_name TEXT,
            email TEXT,
            PRIMARY KEY (tenant_id, customer_id)
        )
    """)

    # Initial load
    cursor.executemany("""
        INSERT INTO scd1_customer_demo (
            tenant_id,
            customer_id,
            customer_name,
            email
        )
        VALUES (?, ?, ?, ?)
    """, customers)

    # -----------------------------------------
    # 4. SIMULATE CUSTOMER CHANGE FOR SCD TYPE 1
    # -----------------------------------------

    first_customer = customers[0]

    tenant_id = first_customer[0]
    customer_id = first_customer[1]
    original_name = first_customer[2]
    original_email = first_customer[3]

    updated_name = original_name + " Updated"

    updated_email = (
        "updated_" + str(original_email)
        if original_email
        else "updated@example.com"
    )

    # Overwrite the old record
    cursor.execute("""
        UPDATE scd1_customer_demo
        SET
            customer_name = ?,
            email = ?
        WHERE
            tenant_id = ?
            AND customer_id = ?
    """, (
        updated_name,
        updated_email,
        tenant_id,
        customer_id
    ))

    print("\nSCD TYPE 1 RESULTS")

    scd1_result = cursor.execute("""
        SELECT *
        FROM scd1_customer_demo
        WHERE tenant_id = ?
          AND customer_id = ?
    """, (tenant_id, customer_id)).fetchall()

    for row in scd1_result:
        print(row)

    # -----------------------------------------
    # 5. CREATE SCD TYPE 2 TABLE
    # -----------------------------------------

    cursor.execute("""
        DROP TABLE IF EXISTS scd2_customer_demo
    """)

    cursor.execute("""
        CREATE TABLE scd2_customer_demo (
            customer_key INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id TEXT NOT NULL,
            customer_id INTEGER NOT NULL,
            customer_name TEXT,
            email TEXT,
            effective_from TEXT NOT NULL,
            effective_to TEXT,
            is_current INTEGER NOT NULL
                CHECK (is_current IN (0, 1))
        )
    """)

    # Only one current version per customer
    cursor.execute("""
        CREATE UNIQUE INDEX
        idx_scd2_one_current_customer
        ON scd2_customer_demo (
            tenant_id,
            customer_id
        )
        WHERE is_current = 1
    """)

    # -----------------------------------------
    # 6. INITIAL SCD TYPE 2 LOAD
    # -----------------------------------------

    initial_date = YESTERDAY.isoformat()

    cursor.executemany("""
        INSERT INTO scd2_customer_demo (
            tenant_id,
            customer_id,
            customer_name,
            email,
            effective_from,
            effective_to,
            is_current
        )
        VALUES (?, ?, ?, ?, ?, NULL, 1)
    """, [
        (
            row[0],
            row[1],
            row[2],
            row[3],
            initial_date
        )
        for row in customers
    ])

    # -----------------------------------------
    # 7. SIMULATE CUSTOMER CHANGE
    # -----------------------------------------

    # Close previous customer version
    cursor.execute("""
        UPDATE scd2_customer_demo
        SET
            effective_to = ?,
            is_current = 0
        WHERE
            tenant_id = ?
            AND customer_id = ?
            AND is_current = 1
    """, (
        TODAY.isoformat(),
        tenant_id,
        customer_id
    ))

    # Insert the new customer version
    cursor.execute("""
        INSERT INTO scd2_customer_demo (
            tenant_id,
            customer_id,
            customer_name,
            email,
            effective_from,
            effective_to,
            is_current
        )
        VALUES (?, ?, ?, ?, ?, NULL, 1)
    """, (
        tenant_id,
        customer_id,
        updated_name,
        updated_email,
        TODAY.isoformat()
    ))

    connection.commit()

    # -----------------------------------------
    # 8. DISPLAY SCD TYPE 2 HISTORY
    # -----------------------------------------

    print("\nSCD TYPE 2 CUSTOMER HISTORY")

    history = cursor.execute("""
        SELECT
            customer_key,
            tenant_id,
            customer_id,
            customer_name,
            effective_from,
            effective_to,
            is_current
        FROM scd2_customer_demo
        WHERE tenant_id = ?
          AND customer_id = ?
        ORDER BY customer_key
    """, (tenant_id, customer_id)).fetchall()

    for row in history:
        print(row)

    # -----------------------------------------
    # 9. DISPLAY RECORD COUNTS
    # -----------------------------------------

    print("\nFINAL TABLE COUNTS")

    for table in [
        "scd1_customer_demo",
        "scd2_customer_demo"
    ]:
        count_result = cursor.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(table, ":", count_result)

    print("\nDay 12 SCD processing completed!")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()
