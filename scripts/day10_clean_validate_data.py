from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col,
    trim,
    lower,
    initcap,
    lit,
    when,
    concat,
    substring,
    split
   
)
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType
)

# -------------------------------------------------
# 1. PROJECT PATHS
# -------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

CUSTOMER_FILE = RAW_DIR / "customers.csv"
ORDER_FILE = RAW_DIR / "orders.csv"

# -------------------------------------------------
# 2. CREATE SPARK SESSION
# -------------------------------------------------

spark = (
    SparkSession.builder
    .appName("Ecommerce_Day10_DataCleaning")
    .master("local[2]")
    .config("spark.driver.memory", "1g")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

try:

    # -------------------------------------------------
    # 3. DEFINE EXPLICIT SOURCE SCHEMAS
    # -------------------------------------------------

    customer_schema = StructType([
        StructField("tenant_id", StringType(), True),
        StructField("customer_id", StringType(), True),
        StructField("customer_name", StringType(), True),
        StructField("email", StringType(), True),
        StructField("city", StringType(), True)
    ])

    order_schema = StructType([
        StructField("tenant_id", StringType(), True),
        StructField("order_id", StringType(), True),
        StructField("customer_id", StringType(), True),
        StructField("order_amount", StringType(), True),
        StructField("order_status", StringType(), True)
    ])

    # -------------------------------------------------
    # 4. READ SOURCE CSV FILES
    # -------------------------------------------------

    print("\nReading customer CSV...")

    customers = (
        spark.read
        .option("header", True)
        .schema(customer_schema)
        .csv(str(CUSTOMER_FILE))
    )

    print("\nReading order CSV...")

    orders = (
        spark.read
        .option("header", True)
        .schema(order_schema)
        .csv(str(ORDER_FILE))
    )

    print("\nCustomer source schema:")
    customers.printSchema()

    print("\nOrder source schema:")
    orders.printSchema()

    # -------------------------------------------------
    # 5. CLEAN CUSTOMER TEXT
    # -------------------------------------------------

    customers = (
        customers
        .withColumn("tenant_id", trim(col("tenant_id")))
        .withColumn(
            "customer_name",
            initcap(trim(col("customer_name")))
        )
        .withColumn("email", lower(trim(col("email"))))
        .withColumn("city", initcap(trim(col("city"))))
    )

    # -------------------------------------------------
    # 6. VALIDATE CUSTOMER RECORDS
    # -------------------------------------------------

    customers_checked = customers.withColumn(
        "rejection_reason",
        when(
            col("tenant_id").isNull() | (col("tenant_id") == ""),
            lit("Missing tenant_id")
        ).when(
            col("customer_id").isNull()
            | (~col("customer_id").rlike("^[0-9]+$")),
            lit("Invalid customer_id")
        ).when(
            col("customer_name").isNull()
            | (col("customer_name") == ""),
            lit("Missing customer_name")
        ).when(
            col("email").isNull()
            | (~col("email").contains("@")),
            lit("Invalid email")
        )
    )

    valid_customers = (
        customers_checked
        .filter(col("rejection_reason").isNull())
        .drop("rejection_reason")
    )

    rejected_customers = (
        customers_checked
        .filter(col("rejection_reason").isNotNull())
    )

    # -------------------------------------------------
    # 7. MASK CUSTOMER EMAIL
    # Example: amit@example.com -> ***@example.com
    # -------------------------------------------------

    masked_customers = valid_customers.withColumn(
    "email",
    concat(
        lit("***@"),
        split(col("email"), "@").getItem(1)
    )
)

    # -------------------------------------------------
    # 8. VALIDATE ORDER RECORDS
    # -------------------------------------------------

    orders = (
        orders
        .withColumn("tenant_id", trim(col("tenant_id")))
        .withColumn(
            "order_status",
            lower(trim(col("order_status")))
        )
        .withColumn(
            "order_id_number",
            col("order_id").cast("integer")
        )
        .withColumn(
            "customer_id_number",
            col("customer_id").cast("integer")
        )
        .withColumn(
            "amount_number",
            col("order_amount").cast("double")
        )
    )

    orders_checked = orders.withColumn(
        "rejection_reason",
        when(
            col("tenant_id").isNull() | (col("tenant_id") == ""),
            lit("Missing tenant_id")
        ).when(
            col("order_id_number").isNull()
            | (col("order_id_number") <= 0),
            lit("Invalid order_id")
        ).when(
            col("customer_id_number").isNull()
            | (col("customer_id_number") <= 0),
            lit("Invalid customer_id")
        ).when(
            col("amount_number").isNull()
            | (col("amount_number") <= 0),
            lit("Invalid order amount")
        ).when(
            col("order_status").isNull()
            | (col("order_status") == ""),
            lit("Missing order status")
        )
    )

    valid_orders = (
        orders_checked
        .filter(col("rejection_reason").isNull())
        .select(
            "tenant_id",
            col("order_id_number").alias("order_id"),
            col("customer_id_number").alias("customer_id"),
            col("amount_number").alias("amount"),
            col("order_status").alias("status")
        )
    )

    rejected_orders = (
        orders_checked
        .filter(col("rejection_reason").isNotNull())
    )

    # -------------------------------------------------
    # 9. DISPLAY RECORD COUNTS
    # -------------------------------------------------

    print("\nCUSTOMER RESULTS")

    print("Valid customers:", valid_customers.count())
    print("Rejected customers:", rejected_customers.count())

    print("\nORDER RESULTS")

    print("Valid orders:", valid_orders.count())
    print("Rejected orders:", rejected_orders.count())

    print("\nMasked customer emails:")
    masked_customers.show(truncate=False)

    print("\nValid orders:")
    valid_orders.show(truncate=False)

    print("\nRejected orders:")

    rejected_orders.select(
        "tenant_id",
        "order_id",
        "rejection_reason"
    ).show(truncate=False)

    # -------------------------------------------------
    # 10. SAVE PARQUET OUTPUT
    # -------------------------------------------------

    output_paths = {
        "valid_customers": PROCESSED_DIR / "valid" / "customers",
        "rejected_customers": PROCESSED_DIR / "rejected" / "customers",
        "cleaned_customers": PROCESSED_DIR / "cleaned" / "customers",
        "valid_orders": PROCESSED_DIR / "valid" / "orders",
        "rejected_orders": PROCESSED_DIR / "rejected" / "orders"
    }

    (
        valid_customers.write
        .mode("overwrite")
        .parquet(str(output_paths["valid_customers"]))
    )

    (
        rejected_customers.write
        .mode("overwrite")
        .parquet(str(output_paths["rejected_customers"]))
    )

    (
        masked_customers.write
        .mode("overwrite")
        .parquet(str(output_paths["cleaned_customers"]))
    )

    (
        valid_orders.write
        .mode("overwrite")
        .parquet(str(output_paths["valid_orders"]))
    )

    (
        rejected_orders.write
        .mode("overwrite")
        .parquet(str(output_paths["rejected_orders"]))
    )

    print("\nDay 10 processing completed successfully!")

    print("\nOutput folders:")

    for name, path in output_paths.items():
        print(name, ":", path)

finally:
    spark.stop()