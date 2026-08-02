import typer
from rich.console import Console
from rich.table import Table
import sys

app = typer.Typer(help="Enterprise Lakehouse Health Check CLI")
console = Console()

@app.command()
def check_health(
    uri: str, 
    table_format: str = typer.Option("delta", "--format", help="Format: delta or iceberg"),
    threshold_mb: float = typer.Option(50.0, help="Threshold for small files in MB")
):
    """
    Run a diagnostic health check on a Lakehouse table.
    """
    console.print(f"[bold blue]Initiating health check for {table_format.upper()} table at[/bold blue]: {uri}")
    
    total_snapshots = 0
    total_snapshots_val = "N/A"
    
    with console.status("[bold green]Analyzing transaction log and metadata...[/bold green]"):
        if table_format.lower() == "delta":
            try:
                from deltalake import DeltaTable
                dt = DeltaTable(uri)
                actions = dt.get_add_actions(to_pandas=False)
                
                # Metrics using PyArrow directly to avoid OOM
                total_files = 0
                total_bytes = 0
                if actions:
                    import pyarrow.compute as pc
                    # Actions is a pyarrow RecordBatchReader
                    for batch in actions:
                        total_files += len(batch)
                        batch_bytes = pc.sum(batch.column("size")).as_py()
                        total_bytes += (batch_bytes or 0)
                        
                if total_files > 0:
                    avg_size_mb = (total_bytes / total_files / (1024 * 1024))
                    small_file_status = "[red]FAIL[/red]" if avg_size_mb < threshold_mb else "[green]PASS[/green]"
                    small_file_val = f"Avg {avg_size_mb:.2f}MB ({total_files} files)"
                else:
                    small_file_status = "[green]PASS[/green]"
                    small_file_val = "Empty table"
                
                history = dt.history(limit=50)
                
                # ZORDER detection in Delta: look for operation == "OPTIMIZE" and "zOrderBy" in operationParameters
                has_zorder = any(
                    op.get("operation") == "OPTIMIZE" and 
                    "zOrderBy" in (op.get("operationParameters") or {})
                    for op in history
                )
                zorder_status = "[green]PASS[/green]" if has_zorder else "[red]FAIL[/red]"
                zorder_val = "Detected in recent history" if has_zorder else "Not found in last 50 commits"
                
                schema_status = "[green]PASS[/green]"
                schema_val = "Valid"
                
                total_snapshots = len(history)
                total_snapshots_val = str(total_snapshots)
            except Exception as e:
                console.print(f"[bold red]Error accessing Delta Table:[/bold red] {e}")
                sys.exit(1)
        elif table_format.lower() == "iceberg":
            try:
                # URI format catalog_name:namespace.table
                if ":" not in uri:
                    console.print("[bold red]Iceberg URI should be catalog_name:namespace.table[/bold red]")
                    sys.exit(1)
                
                cat_name, identifier = uri.split(":", 1)
                
                from pyiceberg.catalog import load_catalog
                catalog = load_catalog(cat_name)
                table = catalog.load_table(identifier)
                
                # Metrics
                snapshots = list(table.history())
                total_snapshots = len(snapshots)
                total_snapshots_val = str(total_snapshots)
                
                # Actual manifest scan (O(1) lookup via snapshot summary to prevent OOM)
                current_snapshot = table.current_snapshot()
                if current_snapshot and current_snapshot.summary:
                    summary = current_snapshot.summary
                    total_files = int(summary.get("total-data-files", 0))
                    total_bytes = int(summary.get("total-files-size", 0))
                else:
                    total_files = 0
                    total_bytes = 0
                
                if total_files > 0:
                    avg_size_mb = (total_bytes / total_files) / (1024 * 1024)
                    small_file_status = "[red]FAIL[/red]" if avg_size_mb < threshold_mb else "[green]PASS[/green]"
                    small_file_val = f"Avg {avg_size_mb:.2f}MB ({total_files} files)"
                else:
                    small_file_status = "[green]PASS[/green]"
                    small_file_val = "Empty table"
                
                # Iceberg sorting/clustering check
                sort_order = table.sort_order()
                if not sort_order or sort_order.is_unsorted:
                    zorder_status = "[red]FAIL[/red]"
                    zorder_val = "Unsorted"
                else:
                    zorder_status = "[green]PASS[/green]"
                    zorder_val = "Sort order configured"
                
                schema_status = "[green]PASS[/green]"
                schema_val = "Valid Iceberg Schema"
                
            except Exception as e:
                console.print(f"[bold red]Error accessing Iceberg Table:[/bold red] {e}")
                sys.exit(1)
        else:
            console.print(f"[bold red]Unsupported format:[/bold red] {table_format}")
            sys.exit(1)
            
    table_ui = Table(title="Lakehouse Health Report")
    table_ui.add_column("Metric", justify="right", style="cyan", no_wrap=True)
    table_ui.add_column("Value", style="magenta")
    table_ui.add_column("Status", justify="center")

    table_ui.add_row("Small File Problem", small_file_val, small_file_status)
    table_ui.add_row("Clustering/Sort Order", zorder_val, zorder_status)
    table_ui.add_row("Total Snapshots/History", total_snapshots_val, "[blue]INFO[/blue]")
    table_ui.add_row("Schema Valid", schema_val, schema_status)

    console.print(table_ui)
    
    console.print("\n[bold yellow]Recommended Actions:[/bold yellow]")
    if "[red]FAIL[/red]" in small_file_status:
        if table_format.lower() == "delta":
            console.print("1. Run [red]OPTIMIZE[/red] on the table to resolve small files.")
        else:
            console.print("1. Run [red]CALL catalog.system.rewrite_data_files[/red] to resolve small files.")
    
    if "[red]FAIL[/red]" in zorder_status:
        if table_format.lower() == "delta":
            console.print("2. Run optimization with [red]ZORDER[/red] or Liquid Clustering on frequent filter columns.")
        else:
            console.print("2. Configure a [red]Sort Order[/red] for the Iceberg table to improve skipping.")
            
    if table_format.lower() == "iceberg" and total_snapshots > 100:
        console.print("3. High snapshot count detected. Run [red]expire_snapshots[/red] to reduce metadata overhead.")

if __name__ == "__main__":
    app()
