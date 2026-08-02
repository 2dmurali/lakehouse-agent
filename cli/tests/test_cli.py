from typer.testing import CliRunner
from lakehouse_cli.main import app
from unittest.mock import patch, MagicMock

runner = CliRunner()

@patch("lakehouse_cli.main.DeltaTable")
def test_check_health_delta(mock_delta_table):
    # Setup mock
    instance = mock_delta_table.return_value
    
    mock_batch = MagicMock()
    mock_batch.__len__.return_value = 2
    
    mock_size_col = MagicMock()
    mock_batch.column.return_value = mock_size_col
    
    with patch("pyarrow.compute.sum") as mock_pc_sum:
        mock_scalar = MagicMock()
        mock_scalar.as_py.return_value = 10 * 1024 * 1024  # 10 MB total
        mock_pc_sum.return_value = mock_scalar
        
        instance.get_add_actions.return_value = [mock_batch]
        instance.history.return_value = [{"operation": "OPTIMIZE", "operationParameters": {"zOrderBy": '["col"]'}}]
        
        result = runner.invoke(app, ["s3://bucket/path", "--format", "delta"])
        
        assert result.exit_code == 0
        assert "Small File Problem" in result.stdout
        assert "5.00MB" in result.stdout # 10MB total / 2 files = 5MB avg
        assert "FAIL" in result.stdout # 5MB is less than 50MB
        assert "Detected in recent history" in result.stdout
        assert "OPTIMIZE" in result.stdout

@patch("lakehouse_cli.main.load_catalog")
def test_check_health_iceberg(mock_load_catalog):
    # Setup mock
    catalog_instance = mock_load_catalog.return_value
    table_instance = catalog_instance.load_table.return_value
    
    table_instance.history.return_value = [{"snapshot_id": 1}, {"snapshot_id": 2}]
    
    mock_scan = MagicMock()
    mock_file_task = MagicMock()
    mock_file_task.file.file_size_in_bytes = 100 * 1024 * 1024 # 100 MB
    
    def mock_plan_files():
        yield mock_file_task
        
    mock_scan.plan_files = mock_plan_files
    table_instance.scan.return_value = mock_scan
    
    # Mock missing sort order (None)
    table_instance.sort_order.return_value = None
    
    result = runner.invoke(app, ["default:db.table", "--format", "iceberg"])
    
    assert result.exit_code == 0
    assert "100.00MB" in result.stdout
    assert "PASS" in result.stdout # 100MB > 50MB
    assert "Unsorted" in result.stdout
    assert "Sort Order" in result.stdout
