# Lakehouse MCP Server

A standalone [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server that allows AI coding agents (Claude, Cursor, etc.) to securely interface with Delta Lake and Apache Iceberg tables without requiring a heavyweight Spark cluster.

## Features

- **`inspect_delta_table`**: Instantly retrieve schema, partition specs, file counts, and transaction history using Rust-backed `deltalake`.
- **`inspect_iceberg_table`**: Connect to REST, AWS Glue, or Unity catalogs to extract Iceberg metadata.
- **`detect_small_files_delta`**: Programmatically analyze transaction logs to detect small-file bottlenecks and trigger `OPTIMIZE` commands.

## Installation

We recommend using [`uv`](https://github.com/astral-sh/uv) to run the server in an isolated environment.

### Using `uvx` (Recommended)

In your agent's configuration file (e.g., Cursor MCP Settings or `claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "lakehouse-mcp": {
      "command": "uvx",
      "args": [
        "--from", "git+https://github.com/lakehouse-agent/lakehouse-agent.git#subdirectory=mcp-server",
        "lakehouse-mcp"
      ],
      "env": {
        "AWS_PROFILE": "my-data-profile",
        "AWS_REGION": "us-east-1",
        "PYICEBERG_CATALOG__DEFAULT__TYPE": "glue"
      }
    }
  }
}
```

### Local Development

```bash
cd mcp-server
pip install -e .[test]
lakehouse-mcp
```
