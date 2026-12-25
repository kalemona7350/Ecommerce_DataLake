
# E-commerce Data Lake Portfolio Project

## Project Overview

This is a personal Data Engineering portfolio project
that simulates an E-commerce data pipeline.

The project processes customer, order and product
data using Python, SQL, PySpark and SQLite.

The design is inspired by an AWS Data Lake architecture.

## Business Objective

The objective is to organise E-commerce source data,
validate and clean records, perform transformations,
and prepare analytical fact and dimension tables.

## Technologies Used

- Python
- SQL
- SQLite
- PySpark
- Apache Spark
- CSV
- Parquet
- Git
- Visual Studio Code

## Data Sources

The project uses sample CSV files:

- customers.csv
- orders.csv
- products.csv

These files simulate Oracle OMS source data.

## Project Workflow

1. Read source CSV files.
2. Validate incoming records.
3. Separate valid and rejected records.
4. Clean and standardise data.
5. Perform customer and order joins.
6. Create transformed datasets.
7. Practise incremental loading.
8. Convert data into Parquet format.
9. Create fact and dimension tables.
10. Practise SCD Type 1 and Type 2.
11. Orchestrate local scripts using Python.
12. Verify final database outputs.

## Data Warehouse Design

Dimension tables:

- dim_customer
- dim_product

Fact table:

- fact_orders

## AWS Architecture Mapping

| Local Implementation | AWS Equivalent |
|---|---|
| CSV source data | Oracle OMS |
| Python ingestion simulation | AWS DMS |
| Local raw folders | Amazon S3 |
| Python and PySpark | AWS Glue |
| Local Parquet files | S3 processed layer |
| SQLite | Amazon Redshift |
| Python orchestrator | AWS Step Functions |
| Local execution logs | Amazon CloudWatch |

## Project Limitations

This is a local portfolio project.

It does not connect to a live Oracle OMS database
or deploy resources to AWS.

AWS services are represented through local
implementations and architecture mapping.

## Future Improvements

- Configure actual AWS DMS replication.
- Store source and processed data in S3.
- Deploy PySpark transformations using AWS Glue.
- Load warehouse tables into Redshift.
- Orchestrate the pipeline using Step Functions.
- Monitor execution using CloudWatch.
