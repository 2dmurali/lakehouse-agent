# 🌊 Lakehouse Agent Skills & Toolkit (Enterprise Edition)

[![CI/CD](https://github.com/2dmurali/lakehouse-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/2dmurali/lakehouse-agent/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)
[![MCP Ready](https://img.shields.io/badge/MCP-Ready-success)](https://modelcontextprotocol.io/)

A professional-grade **Agent Skills** repository and toolkit for AI coding agents to manage, optimize, and secure massive data lakehouses (Delta Lake, Apache Iceberg, Apache Hudi). 

This repository is **majorly focused on Agent Skills**. Agent skills are curated sets of markdown instructions, prompt templates, and best practices that can be dynamically loaded into AI contexts (like Cursor, Claude Code, or Kiro) to teach the AI exactly how to write high-quality, enterprise-grade data pipelines.

---

## 🧠 Enterprise Agent Skills Catalog

The core of this repository is the `/skills` directory. When imported, these give your AI agent deep domain expertise.

| Domain | Skill | Description |
|--------|-------|-------------|
| 🔍 **Discovery** | [Table Inspection](skills/table-inspection/) | Time-travel, metadata extraction via `pyiceberg`/`deltalake`, catalog synchronization. |
| ⚡ **Performance**| [Performance Opt.](skills/performance-optimization/) | Liquid clustering, Z-Ordering, Bloom filters, small-file detection, query hints. |
| 🛡️ **Quality** | [Data Quality](skills/data-quality/) | Soda Core & Great Expectations templates, schema drift detection, anomaly alerting. |
| 🔒 **Security** | [Governance](skills/governance/) | PII masking, Unity Catalog / AWS Lake Formation tags, column-level security. |
| 💰 **FinOps** | [Cost Management](skills/finops/) | Storage lifecycle policies, unreferenced file cleanup, idle compute detection. |
| 🧊 **Iceberg** | [Iceberg Advanced](skills/iceberg-advanced/) | Advanced Write-Audit-Publish (WAP) patterns, branch management, and hidden partitioning. |

---

## 🚀 Installing Skills (via `skills.sh`)

You can reference and install these skills directly into your local agent environment using the `skills.sh` script or standard npm skills tools.

### Option A: Using `skills.sh` (Recommended)

If you use a custom `skills.sh` installation script for your agent environments, you can point it directly to this repository's `skills/` directory:

```bash
# Add the core Lakehouse skills to your agent's local workspace
./skills.sh add 2dmurali/lakehouse-agent/skills
```

### Option B: Using `npx skills` (Cursor / Kiro)

If you are using Cursor or Kiro's official package runners:

```bash
npx skills add 2dmurali/lakehouse-agent/skills
```

Once installed, simply type a prompt like:
> *"Use your Lakehouse Performance Optimization skill to analyze this PySpark job."*

---

## 🛡️ Contextual Domain Guardrails (`/rules`)

To enforce coding standards automatically, this repo provides Cursor `.mdc` rules that trigger based on file extensions.
- **`pyspark-optimizations.mdc`**: Automatically applied when editing `*.py`. Enforces AQE, broadcast joins, and safe write modes.
- **`dbt-lakehouse.mdc`**: Automatically applied when editing `*.sql` or `*.yml`. Enforces incremental materializations and primary key testing.

*You can copy these directly into your project's `.cursor/rules/` folder.*

---

## ⚙️ The Lakehouse MCP Server (`/mcp-server`)

To give your skills **real-time access to your data**, we have built a standalone Python FastMCP server. It grants agents direct, sandboxed access to read table metadata without requiring heavy Spark clusters.

### Adding MCP to your Agent

In your agent's configuration file (e.g., Claude Desktop, Cursor MCP Settings):

```json
{
  "mcpServers": {
    "lakehouse-mcp": {
      "command": "uvx",
      "args": [
        "--from", "git+https://github.com/2dmurali/lakehouse-agent.git#subdirectory=mcp-server",
        "lakehouse-mcp"
      ]
    }
  }
}
```

*(See [mcp-server/README.md](mcp-server/README.md) for full deployment options, available tools, and tests).*

---

## 🛠️ CLI Tooling (`/cli`)

Included is `lakehouse-cli`, an Enterprise Python CLI for humans and agents to run standalone health checks across hundreds of tables. It natively detects Small File Problems, Missing Sort Orders, and Stale Snapshots for both Iceberg and Delta Lake.

## 🤝 Contributing

We welcome PRs for new catalog integrations (Polaris, Tabular, Databricks Unity), new performance patterns, and additional MCP tools. See `CONTRIBUTING.md` for guidelines.

## 📄 License

Apache 2.0. Built for the modern data stack.
