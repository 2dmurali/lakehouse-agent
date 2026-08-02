import pytest
import json
from unittest.mock import patch, MagicMock
from lakehouse_mcp.server import (
    inspect_delta_table, 
    detect_small_files_delta, 
    inspect_iceberg_table, 
    generate_iceberg_wap_commands,
    validate_identifier,
    quote_ident
)

# Mock deltalake module
@pytest.fixture
def mock_deltalake():
    with patch("lakehouse_mcp.server.DeltaTable") as mock_dt:
        yield mock_dt

@pytest.fixture
def mock_load_catalog():
    with patch("lakehouse_mcp.server.load_catalog") as mock_lc:
        yield mock_lc

@pytest.fixture
def mock_snapshot_ref_type():
    with patch("lakehouse_mcp.server.SnapshotRefType") as mock_srt:
        yield mock_srt

def test_inspect_delta_table_success(mock_deltalake):
    # Setup mock
    instance = mock_deltalake.return_value
    instance.version.return_value = 10
    instance.schema.return_value.to_json.return_value = '{"type":"struct","fields":[]}'
    instance.file_uris.return_value = ["s3://b/t/1.parquet", "s3://b/t/2.parquet"]
    instance.history.return_value = [{"version": 10, "operation": "WRITE"}]

    # Call tool
    result_str = inspect_delta_table("s3://bucket/table")
    result = json.loads(result_str)

    # Assertions
    assert result["version"] == 10
    assert result["file_count"] == 2
    assert result["format"] == "Delta Lake"

def test_inspect_delta_table_error(mock_deltalake):
    mock_deltalake.side_effect = Exception("Storage error")
    
    result_str = inspect_delta_table("s3://bucket/table")
    result = json.loads(result_str)
    
    assert "error" in result
    assert "Storage error" in result["details"]

def test_generate_iceberg_wap_commands_success():
    result_str = generate_iceberg_wap_commands("spark-catalog", "prod.db", "sales-events", "audit-branch-123")
    result = json.loads(result_str)
    
    assert "wap_pattern_commands" in result
    assert "CREATE BRANCH `audit-branch-123`" in result["wap_pattern_commands"]
    assert "`spark-catalog`.`prod`.`db`.`sales-events`" in result["wap_pattern_commands"]
    assert "CALL `spark-catalog`.system.fast_forward('spark-catalog.prod.db.sales-events'" in result["wap_pattern_commands"]

def test_validate_identifier():
    assert validate_identifier("prod_db") == True
    assert validate_identifier("audit-branch-123") == True
    assert validate_identifier("my.namespace") == True
    assert validate_identifier("sales; DROP TABLE") == False
    assert validate_identifier("branch'--") == False

def test_quote_ident():
    assert quote_ident("prod.db") == "`prod`.`db`"
    assert quote_ident("sales-events") == "`sales-events`"

def test_detect_small_files_delta_success(mock_deltalake):
    instance = mock_deltalake.return_value
    
    mock_batch = MagicMock()
    mock_batch.__len__.return_value = 2
    
    with patch("pyarrow.compute.sum") as mock_pc_sum:
        mock_scalar = MagicMock()
        mock_scalar.as_py.return_value = 10 * 1024 * 1024  # 10 MB total
        mock_pc_sum.return_value = mock_scalar
        
        instance.get_add_actions.return_value = [mock_batch]
        
        result_str = detect_small_files_delta("s3://bucket/path")
        result = json.loads(result_str)
        
        assert result["total_files"] == 2
        assert result["average_file_size_mb"] == 5.0
        assert result["needs_compaction"] == True

def test_generate_iceberg_wap_commands_injection_fail():
    result_str = generate_iceberg_wap_commands("cat", "prod_db", "sales; DROP TABLE sales;", "branch")
    result = json.loads(result_str)
    
    assert "error" in result
    assert "Invalid identifier" in result["error"]

def test_detect_small_files_delta_error(mock_deltalake):
    mock_deltalake.side_effect = Exception("Storage error")
    
    result_str = detect_small_files_delta("s3://bucket/path")
    result = json.loads(result_str)
    
    assert "error" in result
    assert "Storage error" in result["details"]
    result_str = generate_iceberg_wap_commands("cat", "prod_db", "sales; DROP TABLE sales;", "branch")
    result = json.loads(result_str)
    
    assert "error" in result
    assert "Invalid identifier" in result["error"]

def test_inspect_iceberg_table_success(mock_load_catalog, mock_snapshot_ref_type):
    catalog_instance = mock_load_catalog.return_value
    table_instance = catalog_instance.load_table.return_value
    
    # Mock schema and spec
    mock_schema = MagicMock()
    mock_schema.model_dump_json.return_value = '{"type": "struct"}'
    table_instance.schema.return_value = mock_schema
    
    mock_spec = MagicMock()
    mock_spec.model_dump_json.return_value = '{"spec_id": 0}'
    table_instance.spec.return_value = mock_spec
    
    # Mock current snapshot
    mock_snapshot = MagicMock()
    mock_snapshot.snapshot_id = 999
    table_instance.current_snapshot.return_value = mock_snapshot
    
    # Mock refs
    mock_branch_ref = MagicMock()
    mock_branch_ref.snapshot_ref_type = mock_snapshot_ref_type.BRANCH
    mock_branch_ref.snapshot_id = 999
    
    table_instance.metadata.refs = {"main": mock_branch_ref}

    result_str = inspect_iceberg_table("default", "prod", "sales")
    result = json.loads(result_str)
    
    assert result["format"] == "Apache Iceberg"
    assert result["table_identifier"] == "prod.sales"
    assert result["schema"] == {"type": "struct"}
    assert result["current_snapshot_id"] == 999
    assert result["branches"]["main"] == "999"
