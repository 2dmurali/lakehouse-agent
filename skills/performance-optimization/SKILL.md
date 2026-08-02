# Skill: Lakehouse Performance Optimization

## Description
Equips the agent with the ability to detect performance bottlenecks in data lakehouses, such as the small-file problem, poor partitioning, and missed query optimization opportunities, and provide actionable recommendations.

## Context
Lakehouse performance degrades significantly when there are too many small files or when data is improperly partitioned. Routine maintenance like compaction (e.g., `OPTIMIZE`), vacuuming, and z-ordering are required to maintain query performance and reduce cloud storage costs.

## Instructions

### 1. Small-File Detection
Analyze table metadata to determine average file sizes.
- **Goal:** Ideal file sizes in a lakehouse usually range from 128 MB to 1 GB.
- **Action:** If the average file size is < 50 MB, trigger a "Small File Warning".

**Example using Delta Lake Python:**
```python
from deltalake import DeltaTable
import os

dt = DeltaTable("s3://bucket/table")
files = dt.file_uris()
# Note: In practice, use dt.get_add_actions() to get exact file sizes directly from the log without listing cloud storage.
add_actions = dt.get_add_actions(to_pandas=True)
avg_size_mb = add_actions['size'].mean() / (1024 * 1024)
print(f"Average File Size: {avg_size_mb:.2f} MB")
```

### 2. Compaction & Maintenance Recommendations
When small files are detected or a table hasn't been maintained, suggest the appropriate maintenance commands.

- **Delta Lake:**
  - Compaction: `OPTIMIZE table_name;`
  - Data Clustering: `OPTIMIZE table_name ZORDER BY (col1, col2);`
  - Cleanup: `VACUUM table_name RETAIN 168 HOURS;`
- **Apache Iceberg:**
  - Compaction: `CALL catalog.system.rewrite_data_files('table_name');`
  - Cleanup: `CALL catalog.system.expire_snapshots('table_name', timestamp_ms);`
- **Apache Hudi:**
  - Uses asynchronous or synchronous compaction depending on the table type (MOR vs COW). Suggest configuring inline compaction or running the Hudi CLI compaction tool.

### 3. Partition Health Analysis
- Check the number of distinct partitions.
- Detect **over-partitioning**: If partitions contain very few files or tiny files, suggest dropping the partition or using a coarser granularity (e.g., partitioning by `month` instead of `hour`).
- Detect **data skew**: If a few partitions contain 90% of the data, suggest changing the partition key or using bucket hashing/z-ordering instead.

### 4. Query Optimization Hints
If the user provides a slow Spark SQL or Trino/Presto query against the lakehouse:
- Check if filters align with partition columns.
- Suggest using `MERGE INTO` instead of overwriting full partitions for incremental updates.
- Recommend enabling statistics collection and Data Skipping.

## Output Format: Performance Report
Generate a clear, prioritized checklist for the user.

```markdown
### 🚀 Performance Optimization Report: `[Table Name]`

**Health Score:** [e.g., 65/100]

#### ⚠️ Issues Detected
1. **Small File Problem:** Average file size is 12 MB (Target: 128 MB - 1 GB).
2. **Stale Snapshots:** 45 snapshots retained; taking up 500 GB of unused storage.

#### 🛠️ Recommended Actions
- [ ] **Run Compaction:** Execute `OPTIMIZE [table]` to combine small files.
- [ ] **Run Vacuum:** Execute `VACUUM [table] RETAIN 168 HOURS` to reclaim storage costs.
- [ ] **Adjust Partitioning:** Column `event_minute` is causing over-partitioning. Consider using `event_date` and Z-Ordering by `event_minute`.
```
