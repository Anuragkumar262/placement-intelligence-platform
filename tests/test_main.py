import subprocess
import sys

def test_import_main_no_db_connection():
    """
    Verifies that simply importing app.main does not trigger any database
    connection attempts or schema creation calls.
    """
    code = """
import sys
from unittest.mock import patch
import traceback

with patch('app.models.Base.metadata.create_all') as mock_create_all, \\
     patch('sqlalchemy.engine.Engine.connect') as mock_connect:

    # Configure mock_connect to fail loudly if invoked
    mock_connect.side_effect = Exception("Database connection explicitly forbidden during import")

    try:
        import app.main
    except Exception as e:
        print("FAIL: Exception raised during import:")
        traceback.print_exc()
        sys.exit(1)

    try:
        mock_create_all.assert_not_called()
        mock_connect.assert_not_called()
    except AssertionError as e:
        print("FAIL: A mocked database operation was called:")
        print(e)
        sys.exit(1)

    print("PASS: No database operations were called during import.")
    sys.exit(0)
"""
    result = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    assert result.returncode == 0, f"Importing app.main triggered database side effects or failed:\\n{result.stdout}\\n{result.stderr}"
