# Lakehouse Agent Toolkit

[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

Help AI coding agents understand, optimize, and manage modern data lakehouses (Delta Lake, Apache Iceberg, Apache Hudi).

The Lakehouse Agent Toolkit provides AI coding agents with the skills, patterns, and templates needed to manage large-scale data infrastructure across AWS, Azure, and GCP. It empowers agents to inspect table formats, detect data quality issues, suggest optimizations, and enforce governance.

## Key Capabilities

- 🔍 **Discovery & Inspection:** S3/ADLS/GCS lake discovery and Delta/Iceberg/Hudi table inspection.
- 🚀 **Performance Optimization:** Small-file detection, compaction suggestions, partition health analysis, and query optimization hints.
- 🛡️ **Data Quality & Governance:** Schema profiling, drift detection, PII/sensitive-column detection, and lineage extraction from Spark/SQL/dbt.
- 📊 **Metadata & Reporting:** RAG-ready metadata summaries and example reports in Markdown/JSON.
- 🔒 **Security & CI/CD:** CI/CD checks for lake changes, security scanning, and least-privilege IAM guidance.

## Quick Start

### Cursor
Add this repository as a team marketplace or copy the `.cursor/rules` into your project. 
To install specific skills locally for your agent:

```bash
npx skills add lakehouse-agent/skills
```

## Available Skills

Agent skills are curated packages of instructions and reference materials that help agents complete specific data engineering tasks.

| Skill | Description |
|-------|-------------|
| [Table Inspection](skills/table-inspection/) | Read, inspect, and extract metadata from Delta, Iceberg, and Hudi tables. |
| [Performance Optimization](skills/performance-optimization/) | Identify small files, suggest compaction, analyze partition health, and reduce costs. |
| [Data Quality](skills/data-quality/) | Detect schema drift, nulls, duplicates, and assess data freshness. |
| [Governance](skills/governance/) | Extract lineage, detect PII, and generate least-privilege IAM policies. |

## Examples & Templates

Browse the [`examples/`](examples/) directory for example agent prompt templates and markdown/JSON report structures.

## License

This project is licensed under the Apache-2.0 License. See [LICENSE](LICENSE) for details.
