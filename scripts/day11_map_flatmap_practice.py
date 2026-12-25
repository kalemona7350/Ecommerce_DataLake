from pyspark.sql import SparkSession

spark = (
    SparkSession.builder
    .appName("Day11_Map_FlatMap")
    .master("local[2]")
    .getOrCreate()
)

try:
    numbers = spark.sparkContext.parallelize([1, 2, 3])

    # map example
    mapped = numbers.map(lambda x: x * 2)

    print("Map result:")
    print(mapped.collect())

    # flatMap example
    words = spark.sparkContext.parallelize([
        "data engineering",
        "python spark"
    ])

    flattened = words.flatMap(
        lambda text: text.split(" ")
    )

    print("FlatMap result:")
    print(flattened.collect())

finally:
    spark.stop()