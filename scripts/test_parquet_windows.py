from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("WindowsParquetTest")
    .master("local[2]")
    .config(
        "spark.hadoop.fs.file.impl",
        "org.apache.hadoop.fs.RawLocalFileSystem"
    )
    .getOrCreate()
)

try:
    df = spark.createDataFrame(
        [(1, "Amit"), (2, "Rahul")],
        ["id", "name"]
    )

    output_path = "D:/DataEngineering/Ecommerce_DataLake/data/processed/test_parquet"

    df.write.mode("overwrite").parquet(output_path)

    print("SUCCESS: Parquet file created!")

finally:
    spark.stop()