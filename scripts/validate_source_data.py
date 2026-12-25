
import csv
from pathlib import Path

# Find the main project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Define folders
RAW_DIR = BASE_DIR / "data" / "raw"
VALID_DIR = BASE_DIR / "data" / "processed" / "valid"
REJECTED_DIR = BASE_DIR / "data" / "processed" / "rejected"

# Create output folders
VALID_DIR.mkdir(parents=True, exist_ok=True)
REJECTED_DIR.mkdir(parents=True, exist_ok=True)

# Function to read CSV
def read_csv(file_name):

    file_path = RAW_DIR / file_name

    with open(file_path, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        return list(reader)

# Function to save CSV
def save_csv(file_path, records):

    if not records:
        print(f"No records to save: {file_path.name}")
        return

    fieldnames = list(records[0].keys())

    with open(file_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(records)

# Validate customer records
def validate_customers(customers):

    valid = []
    rejected = []
    seen_ids = set()

    for customer in customers:

        errors = []

        customer_key = (
            customer["tenant_id"],
            customer["customer_id"]
        )

        if not customer["customer_id"].strip():
            errors.append("Missing customer ID")

        elif customer_key in seen_ids:
            errors.append("Duplicate customer ID")

        else:
            seen_ids.add(customer_key)

        if not customer["customer_name"].strip():
            errors.append("Missing customer name")

        if "@" not in customer["email"]:
            errors.append("Invalid email")

        if not customer["city"].strip():
            errors.append("Missing city")

        if errors:
            customer["rejection_reason"] = "; ".join(errors)
            rejected.append(customer)

        else:
            valid.append(customer)

    return valid, rejected

# Validate order records
def validate_orders(orders, customers):

    valid = []
    rejected = []
    seen_ids = set()

    customer_keys = {
        (c["tenant_id"], c["customer_id"])
        for c in customers
    }

    for order in orders:

        errors = []

        order_id = order["order_id"]

        if not order_id.strip():
            errors.append("Missing order ID")

        elif order_id in seen_ids:
            errors.append("Duplicate order ID")

        else:
            seen_ids.add(order_id)

        customer_key = (
            order["tenant_id"],
            order["customer_id"]
        )

        if customer_key not in customer_keys:
            errors.append("Customer does not exist")

        try:
            amount = float(order["order_amount"])

            if amount <= 0:
                errors.append("Order amount must be positive")

        except ValueError:
            errors.append("Invalid order amount")

        if order["order_status"] not in ["Completed", "Pending"]:
            errors.append("Invalid order status")

        if errors:
            order["rejection_reason"] = "; ".join(errors)
            rejected.append(order)

        else:
            valid.append(order)

    return valid, rejected

# Validate product records
def validate_products(products):

    valid = []
    rejected = []
    seen_ids = set()

    for product in products:

        errors = []

        product_id = product["product_id"]

        if not product_id.strip():
            errors.append("Missing product ID")

        elif product_id in seen_ids:
            errors.append("Duplicate product ID")

        else:
            seen_ids.add(product_id)

        try:
            price = float(product["price"])

            if price <= 0:
                errors.append("Price must be positive")

        except ValueError:
            errors.append("Invalid product price")

        if not product["product_name"].strip():
            errors.append("Missing product name")

        if errors:
            product["rejection_reason"] = "; ".join(errors)
            rejected.append(product)

        else:
            valid.append(product)

    return valid, rejected

# Read source CSV files
customers = read_csv("customers.csv")
orders = read_csv("orders.csv")
products = read_csv("products.csv")

# Validate all datasets
valid_customers, rejected_customers = validate_customers(customers)

valid_orders, rejected_orders = validate_orders(
    orders,
    valid_customers
)

valid_products, rejected_products = validate_products(products)

# Save valid customer records
save_csv(
    VALID_DIR / "customers_valid.csv",
    valid_customers
)

# Save rejected customer records
save_csv(
    REJECTED_DIR / "customers_rejected.csv",
    rejected_customers
)

# Save valid order records
save_csv(
    VALID_DIR / "orders_valid.csv",
    valid_orders
)

# Save rejected order records
save_csv(
    REJECTED_DIR / "orders_rejected.csv",
    rejected_orders
)

# Save valid product records
save_csv(
    VALID_DIR / "products_valid.csv",
    valid_products
)

# Save rejected product records
save_csv(
    REJECTED_DIR / "products_rejected.csv",
    rejected_products
)

# Print validation summary
print("\n----- DATA VALIDATION SUMMARY -----")

print("Customers - Valid:", len(valid_customers))
print("Customers - Rejected:", len(rejected_customers))

print("Orders - Valid:", len(valid_orders))
print("Orders - Rejected:", len(rejected_orders))

print("Products - Valid:", len(valid_products))
print("Products - Rejected:", len(rejected_products))

print("\nData validation completed successfully!")