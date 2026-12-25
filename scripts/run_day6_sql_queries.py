
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "database" / "ecommerce.db"

connection = sqlite3.connect(DB_PATH)

queries = [
    (
        "ALL CUSTOMERS",
        "SELECT * FROM customers"
    ),
    (
        "ORDERS ABOVE 1000",
        "SELECT * FROM orders WHERE amount > 1000"
    ),
    (
        "ORDERS FROM HIGHEST AMOUNT",
        "SELECT order_id, amount FROM orders ORDER BY amount DESC"
    ),
    (
        "TOTAL SALES",
        "SELECT SUM(amount) AS total_sales FROM orders"
    ),
    (
        "SALES BY STATUS",
        """SELECT status, COUNT(*) AS total_orders,
        SUM(amount) AS total_sales
        FROM orders GROUP BY status"""
    ),
    (
        "CUSTOMER ORDER DETAILS",
        """SELECT c.customer_name, o.order_id,
        o.amount, o.status
        FROM customers c
        INNER JOIN orders o
        ON c.tenant_id = o.tenant_id
        AND c.customer_id = o.customer_id"""
    )
]

try:
    for title, query in queries:
        print("\n==========", title, "==========")

        cursor = connection.execute(query)

        print([column[0] for column in cursor.description])

        for row in cursor.fetchall():
            print(row)

finally:
    connection.close()
