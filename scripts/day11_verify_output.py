from pathlib import Path

from pyspark.sql import SparkSession

BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "data" / "processed" / "transformed"

spark = (
    SparkSession.builder
    .appName("Day11_Verify")
    .master("local[2]")
    .config("spark.driver.memory", "1g")
    .getOrCreate()
)

spark.sparkContext.setLogLevel("WARN")

try:
    paths = [
        "customer_orders",
        "customer_summary",
        "all_orders"
    ]

    for folder in paths:

        print("\nChecking:", folder)

        df = spark.read.parquet(str(OUTPUT_DIR / folder))

        df.show(truncate=False)

        print("Records:", df.count())

finally:
    spark.stop()