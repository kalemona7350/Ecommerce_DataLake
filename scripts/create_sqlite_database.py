
import sqlite3
import csv
from pathlib import Path

# Find the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Input files
CLEANED_DIR = BASE_DIR / "data" / "processed" / "cleaned"

# Database location
DB_DIR = BASE_DIR / "data" / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DB_DIR / "ecommerce.db"

# SQL schema file
SCHEMA_PATH = BASE_DIR / "sql" / "day6_schema.sql"

def read_csv_file(file_path):
    with open(file_path, "r", newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))

def find_value(row, possible_names, required=True):
    for name in possible_names:
        if name in row:
            return row[name]

    if required:
        raise ValueError(
            f"Missing expected column. Tried: {possible_names}. "
            f"Available columns: {list(row.keys())}"
        )

    return None

def load_data(connection, table_name, file_name):
    file_path = CLEANED_DIR / file_name

    if not file_path.exists():
        raise FileNotFoundError(f"Missing input file: {file_path}")

    rows = read_csv_file(file_path)

    for row in rows:

        if table_name == "customers":
            tenant_id = find_value(row, ["tenant_id"])

            values = (
                tenant_id,
                int(find_value(row, ["customer_id"])),
                find_value(row, ["customer_name", "name"]),
                find_value(row, ["email"], required=False)
            )

            connection.execute(
                """INSERT OR REPLACE INTO customers
                (tenant_id, customer_id, customer_name, email)
                VALUES (?, ?, ?, ?)""",
                values
            )

        elif table_name == "products":
            # Our sample products belong to tenant T001.
            tenant_id = find_value(
                row, ["tenant_id"], required=False
            ) or "T001"

            values = (
                tenant_id,
                int(find_value(row, ["product_id"])),
                find_value(row, ["product_name", "name"]),
                float(find_value(row, ["price"]))
            )

            connection.execute(
                """INSERT OR REPLACE INTO products
                (tenant_id, product_id, product_name, price)
                VALUES (?, ?, ?, ?)""",
                values
            )

        elif table_name == "orders":
            tenant_id = find_value(row, ["tenant_id"])

            product_id = find_value(
                row, ["product_id"], required=False
            )

            values = (
                tenant_id,
                int(find_value(row, ["order_id"])),
                int(find_value(row, ["customer_id"])),
                int(product_id) if product_id else None,
                find_value(row, ["order_date"], required=False),
                float(find_value(row, ["order_amount", "amount", "total_amount"])),
                find_value(row, ["order_status", "status"], required=False)
            )

            connection.execute(
                """INSERT OR REPLACE INTO orders
                (tenant_id, order_id, customer_id, product_id,
                 order_date, amount, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                values
            )

    print(f"{table_name}: {len(rows)} CSV rows loaded")


def main():
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Missing SQL schema: {SCHEMA_PATH}")

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        schema = SCHEMA_PATH.read_text(encoding="utf-8")
        connection.executescript(schema)

        load_data(connection, "customers", "customers_cleaned.csv")
        load_data(connection, "products", "products_cleaned.csv")
        load_data(connection, "orders", "orders_cleaned.csv")

        connection.commit()

        print("\nDatabase created successfully!")
        print(f"Database location: {DB_PATH}")

        for table in ["customers", "products", "orders"]:
            result = connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()

            print(f"{table} total records: {result[0]}")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

if __name__ == "__main__":
    main()