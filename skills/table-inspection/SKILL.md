# Skill: Lakehouse Table Inspection & Discovery

## Description
Provides the agent with methodologies to discover data lake assets across S3, ADLS, and GCS, and inspect Delta Lake, Apache Iceberg, and Apache Hudi tables.

## Context
Data Engineers often need to inspect table metadata, view commit histories, check partition structures, and understand file distributions without running heavy compute jobs. This skill guides the agent to use lightweight libraries or efficient Spark queries to extract this information.

## Instructions

### 1. Lake Discovery
When asked to discover data in a lake (S3, ADLS, GCS):
- Use the respective CLI (`aws s3 ls`, `az storage fs file list`, `gsutil ls`) to list top-level directories.
- Look for common table format signatures:
  - `_delta_log/` for Delta Lake.
  - `metadata/` and `data/` for Apache Iceberg.
  - `.hoodie/` for Apache Hudi.

### 2. Table Inspection
When asked to inspect a table, prefer lightweight Python libraries before resorting to PySpark.

**Delta Lake (using `deltalake` python package):**
```python
from deltalake import DeltaTable

dt = DeltaTable("s3://bucket/path/to/table")
print("Version:", dt.version())
print("Schema:", dt.schema().to_json())
print("Files:", len(dt.files()))
print("History:", dt.history(limit=5))
```

**Apache Iceberg (using `pyiceberg`):**
```python
from pyiceberg.catalog import load_catalog

catalog = load_catalog("default")
table = catalog.load_table("namespace.table_name")
print("Schema:", table.schema())
print("Snapshots:", table.history())
print("Partitions:", table.spec())
```

**Apache Hudi (using PySpark as fallback):**
```python
df = spark.read.format("hudi").load("s3://bucket/path/to/table")
df.printSchema()
# Query metadata
spark.sql("call show_commits(table => 'hudi_table', limit => 5)").show()
```

### 3. RAG-Ready Metadata Summary
Always output your findings in a structured Markdown format that is easily parsable by other tools or humans.

**Example Format:**
```markdown
### Table Profile: `[Table Name]`

- **Format:** [Delta/Iceberg/Hudi]
- **Path:** `[s3/adls/gcs path]`
- **Latest Version/Snapshot:** [Version]
- **File Count:** [Number of Data Files]
- **Total Size:** [Size in GB/MB]
- **Partitioning:** [Partition Columns]

#### Schema
| Column | Type | Nullable |
|--------|------|----------|
| id     | long | False    |
| ...    | ...  | ...      |
```

## Best Practices
- **Do not** load massive amounts of data into memory (`df.collect()`) just to inspect schemas. Use `.show(5)` or metadata APIs.
- When dealing with cloud storage, ensure the environment has the correct credentials configured (e.g., `AWS_PROFILE`, `GOOGLE_APPLICATION_CREDENTIALS`).
