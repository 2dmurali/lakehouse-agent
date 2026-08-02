# Skill: Data Quality & Schema Drift

## Description
Enables the agent to profile data, detect schema evolution/drift over time, and evaluate basic data quality metrics like freshness, null rates, and uniqueness.

## Context
Lakehouse architectures enforce schema on write. However, schemas evolve over time (columns added, types changed). Data quality issues like sudden drops in row counts, increased nulls, or delayed data arrivals (freshness) can silently break downstream analytics.

## Instructions

### 1. Schema Drift Detection
Compare the schema of the earliest available snapshot/commit with the latest snapshot.
- List **Added Columns**.
- List **Removed Columns**.
- List **Type Changes** (e.g., `INT` to `LONG`).

*For Delta Lake:* Use `.history()` to find schema changes or parse the transaction log.
*For Iceberg:* Use the catalog to compare schemas across `table.history()`.

### 2. Data Quality Checks (Using PySpark/SQL)
If asked to profile data quality, generate and run (if environment permits) a targeted SQL or PySpark profiling query.

**Core Metrics to Calculate:**
- **Freshness:** `MAX(timestamp_column)` compared to `CURRENT_TIMESTAMP`.
- **Completeness (Nulls):** `COUNT(*)` vs `COUNT(column_name)`.
- **Uniqueness (Duplicates):** `COUNT(DISTINCT pk_column)` vs `COUNT(pk_column)`.

**Example Spark SQL Data Quality Query:**
```sql
SELECT 
  COUNT(*) as total_rows,
  MAX(updated_at) as latest_record,
  SUM(CASE WHEN id IS NULL THEN 1 ELSE 0 END) as null_ids,
  COUNT(DISTINCT id) as unique_ids
FROM lakehouse_catalog.db.table_name;
```

### 3. Anomaly Detection Suggestions
If the agent detects anomalies in the metadata (e.g., a massive spike in `num_added_files` or a sudden drop to 0 in daily partitioned data):
- Flag the anomaly to the user.
- Suggest implementing constraints (e.g., Delta Lake `ADD CONSTRAINT`) to prevent bad writes.

**Example Constraint Suggestion:**
```sql
ALTER TABLE my_table ADD CONSTRAINT valid_id CHECK (id IS NOT NULL AND id > 0);
```

## Output Format: Quality Profiling Report
```markdown
### 📉 Data Quality & Schema Profile: `[Table Name]`

#### 🔄 Schema Evolution
- **Initial Version:** 34 columns
- **Current Version:** 36 columns
- **Changes:**
  - `+` `user_segment` (STRING)
  - `~` `transaction_id` (INT -> BIGINT)

#### ✅ Quality Metrics (Sampled)
| Metric | Result | Status |
|--------|--------|--------|
| **Freshness** | 2 mins ago | 🟢 Healthy |
| **Duplicates on PK** | 0.05% | 🟡 Warning |
| **Null Rate (user_id)** | 0% | 🟢 Healthy |

#### 🛡️ Recommendations
- Add a `NOT NULL` constraint to `user_id` at the table level.
```
