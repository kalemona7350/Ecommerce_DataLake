
import csv
from pathlib import Path

# Project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Raw data directory
RAW_DIR = BASE_DIR / "data" / "raw"

# Create raw folder if it does not exist
RAW_DIR.mkdir(parents=True, exist_ok=True)

# Customer source data
customers = [
    {
        "tenant_id": "T001",
        "customer_id": 101,
        "customer_name": "Amit",
        "email": "amit@example.com",
        "city": "Pune"
    },
    {
        "tenant_id": "T001",
        "customer_id": 102,
        "customer_name": "Rahul",
        "email": "rahul@example.com",
        "city": "Mumbai"
    },
    {
        "tenant_id": "T002",
        "customer_id": 103,
        "customer_name": "Priya",
        "email": "priya@example.com",
        "city": "Nashik"
    },
    {
    "tenant_id": "T002",
    "customer_id": 104,
    "customer_name": "Sneha",
    "email": "sneha@example.com",
    "city": "Pune"
},{
    "tenant_id": "T001",
    "customer_id": 105,
    "customer_name": "",
    "email": "invalidemail",
    "city": "Pune"
},
{
    "tenant_id": "T001",
    "customer_id": 106,
    "customer_name": "Neha",
    "email": "neha@example.com",
    "city": "Mumbai"
}
]

# Order source data
orders = [
    {
        "tenant_id": "T001",
        "order_id": 5001,
        "customer_id": 101,
        "order_amount": 2500.50,
        "order_status": "Completed"
    },
    {
        "tenant_id": "T001",
        "order_id": 5002,
        "customer_id": 102,
        "order_amount": 3500.00,
        "order_status": "Pending"
    },
    {
        "tenant_id": "T002",
        "order_id": 5003,
        "customer_id": 103,
        "order_amount": 1500.00,
        "order_status": "Completed"
    },
    {
    "tenant_id": "T002",
    "order_id": 5004,
    "customer_id": 104,
    "order_amount": 4000.00,
    "order_status": "Completed"
},{
    "tenant_id": "T001",
    "order_id": 5006,
    "customer_id": 101,
    "order_amount": -500,
    "order_status": "Completed"
},
{
    "tenant_id": "T001",
    "order_id": 5007,
    "customer_id": 999,
    "order_amount": 2500,
    "order_status": "Completed"
}
]

# Product source data
products = [
    {
        "product_id": 201,
        "product_name": "Laptop",
        "category": "Electronics",
        "price": 45000.00
    },
    {
        "product_id": 202,
        "product_name": "Mobile",
        "category": "Electronics",
        "price": 20000.00
    },
    {
        "product_id": 203,
        "product_name": "Chair",
        "category": "Furniture",
        "price": 3500.00
    },
    {
    "product_id": 204,
    "product_name": "Keyboard",
    "category": "Electronics",
    "price": 1500.00
}
]

# Function to save data into CSV
def save_csv(file_name, records):

    file_path = RAW_DIR / file_name

    with open(file_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=records[0].keys()
        )

        writer.writeheader()
        writer.writerows(records)

    print(f"Created: {file_name}")

# Generate source CSV files
save_csv("customers.csv", customers)
save_csv("orders.csv", orders)
save_csv("products.csv", products)

# Calculate total order value
total_order_value = sum(
    order["order_amount"] for order in orders
)

print("Total Customers:", len(customers))
print("Total Orders:", len(orders))
print("Total Products:", len(products))
print("Total Order Value:", total_order_value)



def append_csv(file_name, records):

    file_path = RAW_DIR / file_name

    file_exists = file_path.exists()

    with open(file_path, "a", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=records[0].keys()
        )

        if not file_exists or file_path.stat().st_size == 0:
            writer.writeheader()

        writer.writerows(records)

    print(f"New records added to: {file_name}")



    # New order received
new_orders = [
    {
        "tenant_id": "T002",
        "order_id": 5005,
        "customer_id": 104,
        "order_amount": 6000.00,
        "order_status": "Completed"
    }
]

new_orders = [
    {
        "tenant_id": "T002",
        "order_id": 5006,
        "customer_id": 105,
        "order_amount": 7500,
        "order_status": "Pending"
    }
]

append_csv("orders.csv", new_orders)