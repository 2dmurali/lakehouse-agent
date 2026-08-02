# Lakehouse Agent Prompt Templates

Use these templates to quickly instruct your AI coding agent to perform specific lakehouse tasks.

## 1. Table Inspection & Profile
```text
Please inspect the Delta table located at `s3://my-data-lake/bronze/events`. 
Use the `deltalake` Python library to extract the schema, file count, average file size, and the last 5 commit history events. 
Output the findings using the RAG-Ready Metadata Summary format.
```

## 2. Performance Optimization Audit
```text
Analyze the partitioning strategy and file distribution for the Iceberg table `catalog.sales.transactions`. 
Identify if there is a small-file problem or if the table is over-partitioned. 
Provide a Performance Report with specific `CALL catalog.system` commands to resolve any issues.
```

## 3. CI/CD Pipeline Review
```text
Review this dbt pull request modifying the `fct_orders` model. 
1. Extract the lineage (sources and targets).
2. Check for potential schema drift or destructive changes.
3. Detect any newly introduced columns that might contain PII.
Format the output as a Governance & Security Audit.
```

## 4. Least Privilege IAM Generation
```text
I am creating a new Spark structured streaming job that reads from `s3://lake/bronze/clicks` and writes an Apache Hudi table to `s3://lake/silver/clicks`. 
Generate a strict, least-privilege AWS IAM policy in JSON format that this Spark cluster's instance profile should assume. Do not use wildcards on the bucket level.
```
