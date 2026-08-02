from fastmcp import FastMCP
import json
import logging
import re
from typing import Dict, Any, Optional, List

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("lakehouse_mcp")

try:
    from deltalake import DeltaTable
except ImportError:
    DeltaTable = None
    logger.warning("deltalake package is not installed.")

try:
    from pyiceberg.catalog import load_catalog
    from pyiceberg.exceptions import NoSuchTableError, NoSuchNamespaceError
    from pyiceberg.table.refs import SnapshotRefType
except ImportError:
    load_catalog = None
    SnapshotRefType = None
    logger.warning("pyiceberg package is not installed.")


# Initialize FastMCP Server
mcp = FastMCP("lakehouse-enterprise")

def validate_identifier(identifier: str) -> bool:
    """Validates SQL identifiers to prevent injection."""
    return bool(re.match(r"^[a-zA-Z0-9_\-\.]+$", identifier))

def quote_ident(ident: str) -> str:
    """Safely quotes identifiers for Spark SQL."""
    return ".".join(f"`{p}`" for p in ident.split("."))

@mcp.tool()
def inspect_delta_table(uri: str) -> str:
    """
    Inspects a Delta Lake table at the given URI.
    Returns JSON containing version, schema, file count, and history.
    """
    if DeltaTable is None:
        return json.dumps({"error": "deltalake package is not installed."})

    try:
        dt = DeltaTable(uri)
        report = {
            "format": "Delta Lake",
            "uri": uri,
            "version": dt.version(),
            "schema": json.loads(dt.schema().to_json()),
            "file_count": len(dt.file_uris()),
            "recent_history": dt.history(limit=5)
        }
        return json.dumps(report, indent=2)
    except Exception as e:
        return json.dumps({"error": "Failed to inspect Delta table", "details": str(e)})


@mcp.tool()
def inspect_iceberg_table(catalog_name: str, namespace: str, table_name: str) -> str:
    """
    Inspects an Apache Iceberg table using the configured catalog (e.g., REST, Glue).
    Returns schema, partition spec, snapshot history, and branches.
    """
    if load_catalog is None or SnapshotRefType is None:
        return json.dumps({"error": "pyiceberg package is not installed."})

    try:
        catalog = load_catalog(catalog_name)
        table = catalog.load_table(f"{namespace}.{table_name}")
        
        refs = table.metadata.refs if hasattr(table.metadata, 'refs') else {}
        branches = {name: str(ref.snapshot_id) for name, ref in refs.items() if ref.snapshot_ref_type == SnapshotRefType.BRANCH}
        tags = {name: str(ref.snapshot_id) for name, ref in refs.items() if ref.snapshot_ref_type == SnapshotRefType.TAG}

        schema = table.schema()
        if hasattr(schema, "model_dump_json"):
            schema_dict = json.loads(schema.model_dump_json())
        elif hasattr(schema, "json"):
            schema_dict = json.loads(schema.json())
        else:
            schema_dict = str(schema)
            
        spec = table.spec()
        if hasattr(spec, "model_dump_json"):
            spec_dict = json.loads(spec.model_dump_json())
        elif hasattr(spec, "json"):
            spec_dict = json.loads(spec.json())
        else:
            spec_dict = str(spec)

        report = {
            "format": "Apache Iceberg",
            "catalog": catalog_name,
            "table_identifier": f"{namespace}.{table_name}",
            "schema": schema_dict,
            "partition_spec": spec_dict,
            "current_snapshot_id": table.current_snapshot().snapshot_id if table.current_snapshot() else None,
            "branches": branches,
            "tags": tags
        }
        return json.dumps(report, indent=2)
    except Exception as e:
        return json.dumps({"error": "Failed to inspect Iceberg table", "details": str(e)})


@mcp.tool()
def detect_small_files_delta(uri: str, threshold_mb: float = 50.0) -> str:
    """
    Analyzes a Delta table's log to detect the small-file problem.
    """
    if DeltaTable is None:
        return json.dumps({"error": "deltalake package is not installed."})

    try:
        dt = DeltaTable(uri)
        actions = dt.get_add_actions(to_pandas=False)
        if not actions:
            return json.dumps({"message": "Table is empty."})

        import pyarrow.compute as pc
        total_files = 0
        total_bytes = 0
        for batch in actions:
            total_files += len(batch)
            batch_bytes = pc.sum(batch.column("size")).as_py()
            total_bytes += (batch_bytes or 0)
            
        if total_files == 0:
            return json.dumps({"message": "Table is empty."})

        avg_size_bytes = total_bytes / total_files
        avg_size_mb = avg_size_bytes / (1024 * 1024)

        needs_compaction = avg_size_mb < threshold_mb

        report = {
            "uri": uri,
            "total_files": total_files,
            "average_file_size_mb": round(avg_size_mb, 2),
            "needs_compaction": needs_compaction,
            "recommendation": f"Run OPTIMIZE table; avg size {round(avg_size_mb,2)}MB < {threshold_mb}MB" if needs_compaction else "File sizes are healthy."
        }
        return json.dumps(report, indent=2)
    except Exception as e:
        return json.dumps({"error": "Failed to analyze Delta table", "details": str(e)})


@mcp.tool()
def generate_iceberg_wap_commands(catalog_name: str, namespace: str, table_name: str, branch_name: str) -> str:
    """
    Generates PySpark SQL commands to execute a Write-Audit-Publish (WAP) pattern 
    on an Iceberg table. Creates a branch, audits it, and publishes it.
    """
    if not all(validate_identifier(i) for i in [catalog_name, namespace, table_name, branch_name]):
        return json.dumps({"error": "Invalid identifier detected. Only alphanumeric, dashes, dots, and underscores are allowed."})

    try:
        cat_q = quote_ident(catalog_name)
        ns_q = quote_ident(namespace)
        tbl_q = quote_ident(table_name)
        br_q = quote_ident(branch_name)

        table_full_q = f"{cat_q}.{ns_q}.{tbl_q}"

        commands = f\"\"\"
-- 1. Create a WAP branch
ALTER TABLE {table_full_q} CREATE BRANCH {br_q};

-- 2. Write to the branch (Spark Config required: spark.wap.branch={branch_name})
-- INSERT INTO {table_full_q} VALUES (...);

-- 3. Audit (Read from the branch to verify data quality)
SELECT COUNT(*), SUM(col) FROM {table_full_q} VERSION AS OF '{branch_name}';

-- 4. Publish (Fast-forward main to the audited branch)
CALL {cat_q}.system.fast_forward('{catalog_name}.{namespace}.{table_name}', 'main', '{branch_name}');

-- 5. Cleanup branch
ALTER TABLE {table_full_q} DROP BRANCH {br_q};
\"\"\"
        return json.dumps({"wap_pattern_commands": commands.strip()})
    except Exception as e:
        return json.dumps({"error": "Failed to generate WAP commands", "details": str(e)})


def main():
    """Entry point for the MCP server."""
    logger.info("Starting Lakehouse Enterprise MCP Server...")
    mcp.run()

if __name__ == "__main__":
    main()
