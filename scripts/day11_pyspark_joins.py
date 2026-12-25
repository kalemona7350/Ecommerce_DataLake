
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    when,
    sum as spark_sum,
    count,
    broadcast,
    lower,
    trim
)

# ------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

PROCESSED_DIR = BASE_DIR / "data" / "processed"
RAW_DIR = BASE_DIR / "data" / "raw"

VALID_ORDERS = PROCESSED_DIR / "valid" / "orders"
CLEANED_CUSTOMERS = PROCESSED_DIR / "cleaned" / "customers"

INCREMENTAL_ORDERS = RAW_DIR / "orders_incremental.csv"

OUTPUT_DIR = PROCESSED_DIR / "transformed"

# ------------------------------------------------
# 2. CREATE SPARK SESSION
# ------------------------------------------------

spark = (
    SparkSession.builder
    .appName("Ecommerce_Day11_Transformations")
    .master("local[2]")
    .config("spark.driver.memory", "1g")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

try:

    # ------------------------------------------------
    # 3. READ DAY 10 PROCESSED DATA
    # ------------------------------------------------

    print("\nReading valid orders...")

    orders = spark.read.parquet(str(VALID_ORDERS))

    print("\nReading cleaned customers...")

    customers = spark.read.parquet(str(CLEANED_CUSTOMERS))

    # Ensure both join keys have the same type
    orders = (
        orders
        .withColumn("tenant_id", trim(col("tenant_id")))
        .withColumn("customer_id", col("customer_id").cast("integer"))
    )

    customers = (
        customers
        .withColumn("tenant_id", trim(col("tenant_id")))
        .withColumn("customer_id", col("customer_id").cast("integer"))
    )

    print("\nOrders:")
    orders.show(truncate=False)

    print("\nCustomers:")
    customers.show(truncate=False)

    # ------------------------------------------------
    # 4. INNER JOIN
    # ------------------------------------------------

    print("\nINNER JOIN RESULTS")

    inner_join = orders.join(
        customers.select(
            "tenant_id",
            "customer_id",
            "customer_name",
            "email"
        ),
        on=["tenant_id", "customer_id"],
        how="inner"
    )

    inner_join.show(truncate=False)

    # ------------------------------------------------
    # 5. LEFT JOIN
    # ------------------------------------------------

    print("\nLEFT JOIN RESULTS")

    left_join = orders.join(
        customers.select(
            "tenant_id",
            "customer_id",
            "customer_name"
        ),
        on=["tenant_id", "customer_id"],
        how="left"
    )

    left_join.show(truncate=False)

    # ------------------------------------------------
    # 6. CREATE NEW CALCULATED COLUMN
    # ------------------------------------------------

    print("\nADDING ORDER CATEGORY")

    categorized_orders = inner_join.withColumn(
        "order_category",
        when(col("amount") >= 3000, "High Value")
        .otherwise("Normal Value")
    )

    categorized_orders.show(truncate=False)

    # ------------------------------------------------
    # 7. CUSTOMER-WISE AGGREGATION
    # ------------------------------------------------

    print("\nCUSTOMER SALES SUMMARY")

    customer_summary = (
        categorized_orders
        .groupBy("tenant_id", "customer_id", "customer_name")
        .agg(
            count("order_id").alias("total_orders"),
            spark_sum("amount").alias("total_sales")
        )
    )

    customer_summary.show(truncate=False)

    # ------------------------------------------------
    # 8. READ INCREMENTAL CSV
    # ------------------------------------------------

    print("\nREADING INCREMENTAL ORDERS")

    new_orders = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(str(INCREMENTAL_ORDERS))
    )

    # Convert source columns to match the valid orders
    new_orders = new_orders.select(
        col("tenant_id").cast("string"),
        col("order_id").cast("integer"),
        col("customer_id").cast("integer"),
        col("order_amount").cast("double").alias("amount"),
        lower(trim(col("order_status"))).alias("status")
    )

    # ------------------------------------------------
    # 9. UNION EXISTING AND INCREMENTAL ORDERS
    # ------------------------------------------------

    print("\nCOMBINING OLD AND NEW ORDERS")

    combined_orders = (
        orders
        .unionByName(new_orders)
        .dropDuplicates(["tenant_id", "order_id"])
    )

    combined_orders.show(truncate=False)

    print("Combined order count:", combined_orders.count())

    # ------------------------------------------------
    # 10. BROADCAST JOIN
    # ------------------------------------------------

    print("\nBROADCAST JOIN")

    broadcast_result = orders.join(
        broadcast(customers.select(
            "tenant_id",
            "customer_id",
            "customer_name"
        )),
        on=["tenant_id", "customer_id"],
        how="inner"
    )

    broadcast_result.show(truncate=False)

    print("\nBroadcast join execution plan:")
    broadcast_result.explain()

    # ------------------------------------------------
    # 11. SAVE TRANSFORMED OUTPUT
    # ------------------------------------------------

    (
        categorized_orders.write
        .mode("overwrite")
        .parquet(str(OUTPUT_DIR / "customer_orders"))
    )

    (
        customer_summary.write
        .mode("overwrite")
        .parquet(str(OUTPUT_DIR / "customer_summary"))
    )

    (
        combined_orders.write
        .mode("overwrite")
        .parquet(str(OUTPUT_DIR / "all_orders"))
    )

    print("\nDay 11 processing completed successfully!")

    print("Customer order output:", OUTPUT_DIR / "customer_orders")
    print("Customer summary output:", OUTPUT_DIR / "customer_summary")
    print("Combined order output:", OUTPUT_DIR / "all_orders")

finally:
    spark.stop()
