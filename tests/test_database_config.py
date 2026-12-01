import pytest
from unittest.mock import patch, MagicMock
from app.database import (
    normalize_database_url,
    mask_database_url,
    get_db,
    engine,
)
import app.database as database_module
from scripts.init_db import run_init_db


def test_normalize_database_url_postgres_prefix():
    raw = "postgres://user:password@host:5432/dbname"
    normalized = normalize_database_url(raw)
    assert normalized == "postgresql://user:password@host:5432/dbname"


def test_normalize_database_url_postgresql_unchanged():
    raw = "postgresql://user:password@host:5432/dbname"
    normalized = normalize_database_url(raw)
    assert normalized == "postgresql://user:password@host:5432/dbname"


def test_normalize_database_url_sqlite_unchanged():
    raw = "sqlite:///local.db"
    normalized = normalize_database_url(raw)
    assert normalized == "sqlite:///local.db"


def test_normalize_database_url_none_and_empty():
    assert normalize_database_url(None) is None
    assert normalize_database_url("") == ""


def test_mask_database_url_representative_postgres_urls():
    url = (
        "postgresql://sensitive_admin:s3cr3t_p@ssw0rd@db.supabase.co:5432"
        "/placement_prod?sslmode=require&connect_timeout=15&apikey=xyz_secret_token"
    )
    masked = mask_database_url(url)
    assert "sensitive_admin" not in masked
    assert "s3cr3t_p@ssw0rd" not in masked
    assert "apikey" not in masked
    assert "xyz_secret_token" not in masked
    assert "sslmode" not in masked
    assert "connect_timeout" not in masked
    assert masked == "postgresql://***@db.supabase.co:5432/placement_prod"


def test_mask_database_url_none_and_empty():
    assert mask_database_url(None) == "<not set>"
    assert mask_database_url("") == "<not set>"


def test_engine_pool_pre_ping_enabled():
    if engine is not None:
        assert getattr(engine.pool, "_pre_ping", False) is True


def test_get_db_raises_runtime_error_when_database_unconfigured(monkeypatch):
    monkeypatch.setattr(database_module, "engine", None)
    monkeypatch.setattr(database_module, "SQLALCHEMY_DATABASE_URL", None)

    with pytest.raises(
        RuntimeError,
        match="Database is not configured. DATABASE_URL environment variable is missing or empty.",
    ):
        next(get_db())


def test_init_db_refuses_when_explicit_target_missing(monkeypatch, capsys):
    # Even if DATABASE_URL is present, init_db MUST refuse to use it as a silent fallback
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@host:5432/prod_db")
    monkeypatch.delenv("INIT_DB_DATABASE_URL", raising=False)

    exit_code = run_init_db([])
    assert exit_code == 1

    captured = capsys.readouterr()
    assert "ERROR: Explicit bootstrap target not provided" in captured.err
    assert "Fallback to DATABASE_URL or TEST_DATABASE_URL is strictly disallowed" in captured.err


def test_init_db_refuses_without_confirm(capsys):
    with patch("app.models.Base.metadata.create_all") as mock_create_all:
        exit_code = run_init_db(["--database-url", "sqlite:///:memory:"])
        assert exit_code == 1
        mock_create_all.assert_not_called()

    captured = capsys.readouterr()
    assert "SAFETY WARNING: Database initialization was NOT executed" in captured.err
    assert "--confirm" in captured.err


def test_init_db_with_explicit_env_and_confirm_executes_on_mock(monkeypatch, capsys):
    monkeypatch.setenv(
        "INIT_DB_DATABASE_URL",
        "postgres://bootstrap_admin:secret_pass123@db.cloud.internal:5432/fresh_db?ssl=true&token=topsecret",
    )
    # Ensure DATABASE_URL is different to verify INIT_DB_DATABASE_URL is used
    monkeypatch.setenv("DATABASE_URL", "postgresql://other_user:other_pass@other_host:5432/other_db")

    with patch("sqlalchemy.create_engine") as mock_engine_factory, \
         patch("sqlalchemy.inspect") as mock_inspect, \
         patch("app.models.Base.metadata.create_all") as mock_create_all:
        mock_engine = MagicMock()
        mock_engine_factory.return_value = mock_engine
        mock_inspector = MagicMock()
        mock_inspector.get_table_names.return_value = []
        mock_inspect.return_value = mock_inspector

        exit_code = run_init_db(["--confirm"])
        assert exit_code == 0
        mock_create_all.assert_called_once_with(bind=mock_engine)
        # Verify normalization happened on the target URL
        mock_engine_factory.assert_called_once_with(
            "postgresql://bootstrap_admin:secret_pass123@db.cloud.internal:5432/fresh_db?ssl=true&token=topsecret",
            pool_pre_ping=True,
        )

    captured = capsys.readouterr()
    assert "Checking target database: postgresql://***@db.cloud.internal:5432/fresh_db..." in captured.out
    assert "Target is clean of application tables" in captured.out
    assert "Schema tables successfully created" in captured.out
    # Guarantee no credentials or query parameters leaked in output
    assert "bootstrap_admin" not in captured.out
    assert "secret_pass123" not in captured.out
    assert "token" not in captured.out
    assert "topsecret" not in captured.out


def test_init_db_refuses_when_existing_tables_detected(monkeypatch, capsys):
    monkeypatch.setenv("INIT_DB_DATABASE_URL", "postgresql://user:pass@host:5432/existing_db")

    with patch("sqlalchemy.create_engine") as mock_engine_factory, \
         patch("sqlalchemy.inspect") as mock_inspect, \
         patch("app.models.Base.metadata.create_all") as mock_create_all:
        mock_engine = MagicMock()
        mock_engine_factory.return_value = mock_engine
        mock_inspector = MagicMock()
        mock_inspector.get_table_names.return_value = ["users", "student_profiles", "other_table"]
        mock_inspect.return_value = mock_inspector

        exit_code = run_init_db(["--confirm"])
        assert exit_code == 1
        mock_create_all.assert_not_called()

    captured = capsys.readouterr()
    assert "ERROR: Target database is NOT empty" in captured.err
    assert "Existing application tables detected: student_profiles, users" in captured.err
    assert "Initialization refused to prevent modifying an existing schema or live database" in captured.err

