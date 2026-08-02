from fastmcp import FastMCP
import os
import json
from typing import Dict, Any, Optional

try:
    from deltalake import DeltaTable
except ImportError:
    DeltaTable = None

try:
    from pyiceberg.catalog import load_catalog
except ImportError:
    load_catalog = None

# Initialize FastMCP Server
mcp = FastMCP("lakehouse-agent")

@mcp.tool()
def inspect_delta_table(uri: str) -> str:
    """
    Inspects a Delta Lake table at the given URI (S3, ADLS, GCS, or Local).
    Returns a JSON string containing version, schema, file count, and history.
    """
    if DeltaTable is None:
        return json.dumps({"error": "deltalake package is not installed."})
        
    try:
        dt = DeltaTable(uri)
        schema = dt.schema().to_json()
        version = dt.version()
        files_count = len(dt.file_uris())
        
        # Get last 5 operations
        history = dt.history(limit=5)
        
        report = {
            "format": "Delta Lake",
            "uri": uri,
            "version": version,
            "schema": json.loads(schema),
            "file_count": files_count,
            "recent_history": history
        }
        return json.dumps(report, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})

@mcp.tool()
def inspect_iceberg_table(catalog_name: str, namespace: str, table_name: str) -> str:
    """
    Inspects an Apache Iceberg table using the configured REST, Glue, or Hive catalog.
    Returns schema, partition spec, and snapshot history.
    """
    if load_catalog is None:
        return json.dumps({"error": "pyiceberg package is not installed."})
        
    try:
        catalog = load_catalog(catalog_name)
        table = catalog.load_table(f"{namespace}.{table_name}")
        
        report = {
            "format": "Apache Iceberg",
            "catalog": catalog_name,
            "table_identifier": f"{namespace}.{table_name}",
            "schema": str(table.schema()),
            "partition_spec": str(table.spec()),
            "current_snapshot_id": table.current_snapshot().snapshot_id if table.current_snapshot() else None
        }
        return json.dumps(report, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})

@mcp.tool()
def detect_small_files_delta(uri: str) -> str:
    """
    Analyzes a Delta table's transaction log to detect the small-file problem.
    Returns average file size and a boolean indicating if OPTIMIZE is recommended.
    """
    if DeltaTable is None:
        return json.dumps({"error": "deltalake package is not installed."})
        
    try:
        dt = DeltaTable(uri)
        actions = dt.get_add_actions(to_pandas=True)
        if actions.empty:
            return json.dumps({"message": "Table is empty."})
            
        avg_size_bytes = actions['size'].mean()
        avg_size_mb = avg_size_bytes / (1024 * 1024)
        
        needs_compaction = avg_size_mb < 50.0  # Threshold: 50MB
        
        report = {
            "uri": uri,
            "total_files": len(actions),
            "average_file_size_mb": round(avg_size_mb, 2),
            "needs_compaction": needs_compaction,
            "recommendation": "Run OPTIMIZE table" if needs_compaction else "File sizes are healthy."
        }
        return json.dumps(report, indent=2)
    except Exception as e:
        return json.dumps({"error": str(e)})

def main():
    """Entry point for the MCP server."""
    mcp.run()

if __name__ == "__main__":
    main()
