
import csv
from pathlib import Path

# Main project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Input directory
CLEANED_DIR = BASE_DIR / "data" / "processed" / "cleaned"

# Output directory
TRANSFORMED_DIR = BASE_DIR / "data" / "processed" / "transformed"

# Create output folder
TRANSFORMED_DIR.mkdir(parents=True, exist_ok=True)

# Function to read CSV
def read_csv(file_path):

    with open(
        file_path,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        return list(reader)

# Function to save CSV
def save_csv(file_path, records):

    if not records:
        print("No records to save:", file_path.name)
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

# Read customer and order data
customers = read_csv(
    CLEANED_DIR / "customers_cleaned.csv"
)

orders = read_csv(
    CLEANED_DIR / "orders_cleaned.csv"
)

# Create customer lookup dictionary
customer_lookup = {}

for customer in customers:

    key = (
        customer["tenant_id"],
        customer["customer_id"]
    )

    customer_lookup[key] = customer

# Perform Inner Join
joined_records = []

for order in orders:

    key = (
        order["tenant_id"],
        order["customer_id"]
    )

    customer = customer_lookup.get(key)

    if customer is not None:

        joined_record = {

            "tenant_id": order["tenant_id"],

            "order_id": order["order_id"],

            "customer_id": order["customer_id"],

            "customer_name": customer["customer_name"],

            "email": customer["email"],

            "city": customer["city"],

            "order_amount": order["order_amount"],

            "order_status": order["order_status"]
        }

        joined_records.append(joined_record)

# Save combined dataset
save_csv(
    TRANSFORMED_DIR / "customer_orders.csv",
    joined_records
)

# Calculate total spending for each customer
customer_summary = {}

for record in joined_records:

    key = (
        record["tenant_id"],
        record["customer_id"]
    )

    if key not in customer_summary:

        customer_summary[key] = {

            "tenant_id": record["tenant_id"],

            "customer_id": record["customer_id"],

            "customer_name": record["customer_name"],

            "total_orders": 0,

            "total_spending": 0.0
        }

    customer_summary[key]["total_orders"] += 1

    customer_summary[key]["total_spending"] += float(
        record["order_amount"]
    )

# Convert dictionary into a list
summary_records = list(customer_summary.values())

# Round spending values
for record in summary_records:

    record["total_spending"] = round(
        record["total_spending"], 2
    )

# Save customer summary
save_csv(
    TRANSFORMED_DIR / "customer_summary.csv",
    summary_records
)

# Print summary
print("\n----- TRANSFORMATION SUMMARY -----")

print("Total Customers:", len(customers))

print("Total Orders:", len(orders))

print("Joined Records:", len(joined_records))

print("Customer Summary Records:", len(summary_records))

print("\nTransformation completed successfully!")