# 🌊 Lakehouse Agent Toolkit (Enterprise Edition)

[![CI/CD](https://github.com/lakehouse-agent/lakehouse-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/lakehouse-agent/lakehouse-agent/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/downloads/)
[![MCP Ready](https://img.shields.io/badge/MCP-Ready-success)](https://modelcontextprotocol.io/)

A professional-grade toolkit for AI coding agents to manage, optimize, and secure massive data lakehouses (Delta Lake, Apache Iceberg, Apache Hudi) across AWS, Azure, and GCP. 

No shortcuts. No black boxes. Just production-ready patterns, deep performance diagnostics, and an integrated Model Context Protocol (MCP) server.

---

## 🏗️ Architecture & Components

The toolkit is divided into three core pillars:

1. **The Lakehouse MCP Server (`/mcp-server`)**
   A standalone Python FastAPI/FastMCP server that grants agents direct, sandboxed access to read table metadata, query REST catalogs, and execute maintenance commands without requiring heavy Spark clusters.
2. **Enterprise Agent Skills (`/skills`)**
   Curated markdown instructions injected into the agent's context window. They provide the "how-to" for complex workflows like Z-Ordering, Unity Catalog governance, and Soda Core data quality.
3. **Domain Guardrails (`/rules`)**
   Contextual `.mdc` rules that trigger automatically when agents edit `*.py` (PySpark) or `*.sql` (dbt) files, enforcing cost-awareness and optimization best practices.

---

## 🚀 Quick Start

### 1. Configure the MCP Server

Provide your agent direct access to Lakehouse metadata (Delta/Iceberg) by adding the MCP server to your Claude Desktop, Cursor, or Kiro config:

```json
{
  "mcpServers": {
    "lakehouse-mcp": {
      "command": "uvx",
      "args": ["lakehouse-mcp-server", "--catalog", "glue"]
    }
  }
}
```
*(See [mcp-server/README.md](mcp-server/README.md) for detailed deployment options).*

### 2. Install Skills (Cursor / Kiro)

Install the entire skill suite to your local `.cursor/rules` or `.kiro/skills` directory:

```bash
npx skills add lakehouse-agent/skills
```

---

## 🧠 Available Enterprise Skills

| Domain | Skill | Description |
|--------|-------|-------------|
| 🔍 **Discovery** | [Table Inspection](skills/table-inspection/) | Time-travel, metadata extraction via `pyiceberg`/`deltalake`, catalog synchronization. |
| ⚡ **Performance**| [Performance Opt.](skills/performance-optimization/) | Liquid clustering, Z-Ordering, Bloom filters, small-file detection, query hints. |
| 🛡️ **Quality** | [Data Quality](skills/data-quality/) | Soda Core & Great Expectations templates, schema drift detection, anomaly alerting. |
| 🔒 **Security** | [Governance](skills/governance/) | PII masking, Unity Catalog / AWS Lake Formation tags, column-level security. |
| 💰 **FinOps** | [Cost Management](skills/finops/) | Storage lifecycle policies, unreferenced file cleanup, idle compute detection. |

---

## 🛠️ CLI Tooling (Coming Soon)

A dedicated Python CLI `lakehouse-cli` for humans and agents to run standalone health checks across hundreds of tables asynchronously.

## 🤝 Contributing

We welcome PRs for new catalog integrations (Polaris, Tabular, Databricks Unity), new performance patterns, and additional MCP tools. See `CONTRIBUTING.md` for guidelines.

## 📄 License

Apache 2.0. Built for the modern data stack.
