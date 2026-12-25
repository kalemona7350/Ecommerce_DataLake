
# E-commerce Data Lake Portfolio Project

## 1. Project Objective

Build a data pipeline to process customer,
order and product information for analytics.

The project uses local CSV files, Python,
PySpark and SQLite to simulate an AWS
Data Engineering architecture.

## 2. Original AWS Architecture

Oracle OMS
    |
    v
AWS DMS
    |
    v
Amazon S3 - Raw Layer
    |
    v
AWS Glue - Cleaning and Transformation
    |
    v
Amazon S3 - Processed Layer
    |
    v
Amazon Redshift
    |
    v
Analytics and Reporting

AWS Step Functions coordinates the workflow.

Amazon CloudWatch monitors job execution.

## 3. Local Project Architecture

CSV Source Files
    |
    v
Python Ingestion
    |
    v
Local Raw Data Folder
    |
    v
Python Validation and Cleaning
    |
    v
PySpark Transformations
    |
    v
Parquet Output
    |
    v
SQLite Data Warehouse
    |
    v
Fact and Dimension Tables

## 4. AWS Service Mapping

| Local Component | AWS Service |
|---|---|
| CSV source | Oracle OMS |
| Python ingestion | AWS DMS simulation |
| Local raw folders | Amazon S3 Raw |
| PySpark scripts | AWS Glue |
| Parquet folders | Amazon S3 Processed |
| SQLite database | Amazon Redshift |
| Python orchestrator | AWS Step Functions |
| Local logs | Amazon CloudWatch |

## 5. Data Transformations

- Data validation
- Duplicate removal
- Data cleaning
- Email masking demonstration
- Customer and order joins
- Incremental loading
- Parquet conversion
- Customer sales aggregation
- SCD Type 1
- SCD Type 2

## 6. Data Warehouse Tables

Dimension tables:
- dim_customer
- dim_product

Fact table:
- fact_orders

## 7. Project Limitations

This is a local learning and portfolio project.

It does not use a live Oracle OMS database,
AWS DMS, Amazon S3, AWS Glue or Redshift.

AWS service behaviour is simulated locally.

## 8. Future Improvements

- Deploy raw and processed data to S3.
- Configure AWS DMS for database ingestion.
- Run PySpark transformations in AWS Glue.
- Load warehouse tables into Redshift.
- Orchestrate jobs with Step Functions.
- Monitor pipeline execution with CloudWatch.
