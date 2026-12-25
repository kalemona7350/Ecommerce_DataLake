import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "database" / "ecommerce.db"

connection = sqlite3.connect(DB_PATH)

connection.execute("PRAGMA foreign_keys = ON")

try:
    cursor = connection.cursor()

    # Remove old tables in dependency order
    cursor.execute("DROP TABLE IF EXISTS fact_orders")
    cursor.execute("DROP TABLE IF EXISTS dim_customer")
    cursor.execute("DROP TABLE IF EXISTS dim_product")

    # Create customer dimension
    cursor.execute("""
        CREATE TABLE dim_customer (
            customer_key INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id TEXT NOT NULL,
            customer_id INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            email TEXT,
            UNIQUE (tenant_id, customer_id)
        )
    """)

    # Create product dimension
    cursor.execute("""
        CREATE TABLE dim_product (
            product_key INTEGER PRIMARY KEY AUTOINCREMENT,
            tenant_id TEXT NOT NULL,
            product_id INTEGER NOT NULL,
            product_name TEXT NOT NULL,
            price REAL,
            UNIQUE (tenant_id, product_id)
        )
    """)

    # Create fact table
    cursor.execute("""
        CREATE TABLE fact_orders (
            order_id INTEGER NOT NULL,
            tenant_id TEXT NOT NULL,
            customer_key INTEGER NOT NULL,
            product_key INTEGER,
            amount REAL NOT NULL,
            status TEXT,
            order_date TEXT,
            FOREIGN KEY (customer_key)
                REFERENCES dim_customer(customer_key),
            FOREIGN KEY (product_key)
                REFERENCES dim_product(product_key),
            PRIMARY KEY (tenant_id, order_id)
        )
    """)

    # Load customer dimension
    cursor.execute("""
        INSERT INTO dim_customer
        (tenant_id, customer_id, customer_name, email)
        SELECT tenant_id, customer_id, customer_name, email
        FROM customers
    """)

    # Load product dimension
    cursor.execute("""
        INSERT INTO dim_product
        (tenant_id, product_id, product_name, price)
        SELECT tenant_id, product_id, product_name, price
        FROM products
    """)

    # Load fact table
    cursor.execute("""
        INSERT INTO fact_orders
        (order_id, tenant_id, customer_key, product_key,
         amount, status, order_date)

        SELECT
            o.order_id,
            o.tenant_id,
            dc.customer_key,
            dp.product_key,
            o.amount,
            o.status,
            o.order_date

        FROM orders o

        INNER JOIN dim_customer dc
            ON o.tenant_id = dc.tenant_id
            AND o.customer_id = dc.customer_id

        LEFT JOIN dim_product dp
            ON o.tenant_id = dp.tenant_id
            AND o.product_id = dp.product_id
    """)

    connection.commit()

    print("Data warehouse tables created successfully!")

    for table in ["dim_customer", "dim_product", "fact_orders"]:
        count = cursor.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        print(f"{table}: {count} records")

except Exception:
    connection.rollback()
    raise

finally:
    connection.close()