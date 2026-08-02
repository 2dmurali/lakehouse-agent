# Example: Comprehensive Lakehouse Health Report

### 🚀 Performance Optimization Report: `silver.user_sessions`
**Health Score:** 72/100

#### ⚠️ Issues Detected
1. **Small File Problem:** Average file size is 18 MB (Target: 128 MB - 1 GB). The table has 4,500 files for only 80 GB of data.
2. **Missing Statistics:** Z-Ordering is not applied, causing queries filtering by `tenant_id` to scan 100% of files.

#### 🛠️ Recommended Actions
- [ ] **Run Compaction:** `OPTIMIZE silver.user_sessions ZORDER BY (tenant_id);`
- [ ] **Run Vacuum:** `VACUUM silver.user_sessions RETAIN 168 HOURS;`

---

### 📉 Data Quality & Schema Profile: `silver.user_sessions`

#### 🔄 Schema Evolution
- **Initial Version:** 12 columns (v0)
- **Current Version:** 14 columns (v12)
- **Changes:**
  - `+` `device_type` (STRING)
  - `+` `session_duration_seconds` (INT)

#### ✅ Quality Metrics (Sampled)
| Metric | Result | Status |
|--------|--------|--------|
| **Freshness** | 15 mins ago | 🟢 Healthy |
| **Null Rate (device_type)** | 45% | 🟡 Warning |
| **Orphaned Sessions** | 0.01% | 🟢 Healthy |

---

### 🔒 Governance & Security Audit

#### 🕵️ PII Detection
- 🚨 **High Risk:** Column `user_email` is stored in plain text.
  - *Recommendation:* Move PII to a restricted `pii.user_lookup` table and store only a hashed ID in the fact table.

#### 🔑 IAM Posture
- Current execution role has `s3:GetObject` on `arn:aws:s3:::company-datalake/*`.
  - *Recommendation:* Restrict to `arn:aws:s3:::company-datalake/silver/user_sessions/*`.
