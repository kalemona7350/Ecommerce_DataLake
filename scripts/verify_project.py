
import sqlite3
from pathlib import Path
import csv

# ----------------------------------------
# 1. PROJECT PATHS
# ----------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "database" / "ecommerce.db"

RAW_DIR = BASE_DIR / "data" / "raw"

PROCESSED_DIR = BASE_DIR / "data" / "processed"

LOG_FILE = (
    BASE_DIR
    / "documentation"
    / "logs"
    / "pipeline_execution.log"
)

print("=" * 55)
print("ECOMMERCE DATA LAKE - FINAL VERIFICATION")
print("=" * 55)

# ----------------------------------------
# 2. CHECK IMPORTANT FILES
# ----------------------------------------

print("\n1. FILE CHECK")

required_files = [
    RAW_DIR / "customers.csv",
    RAW_DIR / "orders.csv",
    RAW_DIR / "products.csv",
    DB_PATH
]

all_files_found = True

for file_path in required_files:

    if file_path.exists():

        print("FOUND:", file_path.name)

    else:

        print("MISSING:", file_path.name)

        all_files_found = False

# ----------------------------------------
# 3. CHECK CSV FILES
# ----------------------------------------

print("\n2. RAW CSV CHECK")

for filename in [
    "customers.csv",
    "orders.csv",
    "products.csv"
]:

    file_path = RAW_DIR / filename

    if not file_path.exists():
        continue

    try:

        with open(
            file_path,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            reader = csv.DictReader(file)

            rows = list(reader)

            print(
                filename,
                "records:",
                len(rows)
            )

    except Exception as error:

        print("CSV ERROR:", filename, error)

# ----------------------------------------
# 4. CHECK PROCESSED FOLDERS
# ----------------------------------------

print("\n3. PROCESSED FOLDER CHECK")

for folder_name in [
    "valid",
    "rejected",
    "cleaned",
    "transformed"
]:

    folder_path = PROCESSED_DIR / folder_name

    if folder_path.exists():

        print("FOUND:", folder_name)

    else:

        print("MISSING:", folder_name)

# ----------------------------------------
# 5. CHECK DATABASE TABLES
# ----------------------------------------

print("\n4. DATABASE CHECK")

if not DB_PATH.exists():

    print("Database file not found.")

else:

    connection = sqlite3.connect(DB_PATH)

    try:

        cursor = connection.cursor()

        tables = [
            "customers",
            "products",
            "orders",
            "dim_customer",
            "dim_product",
            "fact_orders",
            "scd1_customer_demo",
            "scd2_customer_demo"
        ]

        for table in tables:

            result = cursor.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                  AND name = ?
                """,
                (table,)
            ).fetchone()

            if result:

                count = cursor.execute(
                    f"SELECT COUNT(*) FROM {table}"
                ).fetchone()[0]

                print(
                    table,
                    "records:",
                    count
                )

            else:

                print(
                    table,
                    "NOT FOUND"
                )

        # Check current SCD2 records
        print("\nCURRENT SCD2 CUSTOMER RECORDS")

        result = cursor.execute("""
            SELECT COUNT(*)
            FROM scd2_customer_demo
            WHERE is_current = 1
        """).fetchone()

        print("Current records:", result[0])

    except sqlite3.Error as error:

        print("DATABASE ERROR:", error)

    finally:

        connection.close()

# ----------------------------------------
# 6. CHECK PIPELINE LOG
# ----------------------------------------

print("\n5. PIPELINE LOG CHECK")

if LOG_FILE.exists():

    print("Pipeline log found.")

    with open(
        LOG_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        log_content = file.read()

    if "ALL PIPELINE TASKS COMPLETED SUCCESSFULLY" in log_content:

        print("Success message found in log.")

    else:

        print(
            "Success message not found. "
            "Check the log for errors."
        )

else:

    print("Pipeline log not found.")

# ----------------------------------------
# 7. FINAL RESULT
# ----------------------------------------

print("\n" + "=" * 55)

if all_files_found:

    print("BASIC FILE CHECK PASSED")

else:

    print("SOME REQUIRED FILES ARE MISSING")

print("Verification completed.")

print("=" * 55)