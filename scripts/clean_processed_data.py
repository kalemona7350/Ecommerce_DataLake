
import csv
from pathlib import Path

# Project folder
BASE_DIR = Path(__file__).resolve().parent.parent

# Input folders
VALID_DIR = BASE_DIR / "data" / "processed" / "valid"

# Output folder
CLEANED_DIR = BASE_DIR / "data" / "processed" / "cleaned"

# Create output folder
CLEANED_DIR.mkdir(parents=True, exist_ok=True)

# Read CSV file
def read_csv(file_path):

    with open(
        file_path,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        return list(reader)

# Save CSV file
def save_csv(file_path, records):

    if not records:
        print(f"No records to save: {file_path.name}")
        return

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(records[0].keys())
        )

        writer.writeheader()
        writer.writerows(records)

# Mask email address
def mask_email(email):

    if "@" not in email:
        return "INVALID"

    username, domain = email.split("@", 1)

    if not username or not domain:
        return "INVALID"

    return username[0] + "***@" + domain

# Clean customer data
def clean_customers(customers):

    cleaned = []

    for customer in customers:

        try:

            customer["customer_name"] = (
                customer["customer_name"].strip().title()
            )

            customer["city"] = (
                customer["city"].strip().title()
            )

            customer["email"] = (
                customer["email"].strip().lower()
            )

            # Mask email
            customer["email"] = mask_email(
                customer["email"]
            )

            cleaned.append(customer)

        except (KeyError, AttributeError) as error:

            print("Customer cleaning error:", error)

    return cleaned

# Clean order data
def clean_orders(orders):

    cleaned = []

    for order in orders:

        try:

            order["order_amount"] = round(
                float(order["order_amount"]), 2
            )

            order["order_status"] = (
                order["order_status"].strip().title()
            )

            order["tenant_id"] = (
                order["tenant_id"].strip().upper()
            )

            cleaned.append(order)

        except (ValueError, KeyError, AttributeError) as error:

            print("Order cleaning error:", error)

    return cleaned

# Clean product data
def clean_products(products):

    cleaned = []

    for product in products:

        try:

            product["product_name"] = (
                product["product_name"].strip().title()
            )

            product["category"] = (
                product["category"].strip().title()
            )

            product["price"] = round(
                float(product["price"]), 2
            )

            cleaned.append(product)

        except (ValueError, KeyError, AttributeError) as error:

            print("Product cleaning error:", error)

    return cleaned

# Main program
try:

    customers = read_csv(
        VALID_DIR / "customers_valid.csv"
    )

    orders = read_csv(
        VALID_DIR / "orders_valid.csv"
    )

    products = read_csv(
        VALID_DIR / "products_valid.csv"
    )

    # Apply cleaning
    clean_customer_data = clean_customers(customers)

    clean_order_data = clean_orders(orders)

    clean_product_data = clean_products(products)

    # Save cleaned files
    save_csv(
        CLEANED_DIR / "customers_cleaned.csv",
        clean_customer_data
    )

    save_csv(
        CLEANED_DIR / "orders_cleaned.csv",
        clean_order_data
    )

    save_csv(
        CLEANED_DIR / "products_cleaned.csv",
        clean_product_data
    )

    print("\n----- CLEANING SUMMARY -----")

    print("Clean Customers:", len(clean_customer_data))

    print("Clean Orders:", len(clean_order_data))

    print("Clean Products:", len(clean_product_data))

    print("\nData cleaning completed successfully!")

except FileNotFoundError as error:

    print("Input file not found:", error)

except Exception as error:

    print("Unexpected error:", error)