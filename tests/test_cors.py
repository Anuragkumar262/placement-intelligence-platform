import pytest
from fastapi.testclient import TestClient
from app.main import app, create_app, get_allowed_origins, DEFAULT_ORIGINS


def test_default_allowed_origins_when_unset(monkeypatch):
    monkeypatch.delenv("ALLOWED_ORIGINS", raising=False)
    origins = get_allowed_origins()
    assert origins == DEFAULT_ORIGINS
    assert "http://localhost:5173" in origins
    assert "http://127.0.0.1:5173" in origins


def test_configured_origin_from_env(monkeypatch):
    monkeypatch.setenv("ALLOWED_ORIGINS", "https://placement.example.com")
    origins = get_allowed_origins()
    assert origins == ["https://placement.example.com"]


def test_multiple_origins_parsing():
    raw = "https://app.example.com,https://admin.example.com"
    origins = get_allowed_origins(raw)
    assert origins == ["https://app.example.com", "https://admin.example.com"]


def test_whitespace_and_empty_entries():
    raw = "  https://app.example.com  ,  ,  https://admin.example.com  , "
    origins = get_allowed_origins(raw)
    assert origins == ["https://app.example.com", "https://admin.example.com"]


def test_wildcard_filtered_for_credential_safety():
    assert get_allowed_origins("*") == []
    assert get_allowed_origins("*, https://app.example.com") == ["https://app.example.com"]


def test_http_allowed_origin_on_default_app():
    client = TestClient(app)
    res = client.get("/", headers={"Origin": "http://localhost:5173"})
    assert res.status_code == 200
    assert res.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert res.headers.get("access-control-allow-credentials") == "true"


def test_http_unapproved_origin_rejected_on_default_app():
    client = TestClient(app)
    res = client.get("/", headers={"Origin": "https://malicious-site.com"})
    assert res.status_code == 200
    assert "access-control-allow-origin" not in res.headers


def test_http_multiple_configured_origins():
    custom_origins = ["https://site-a.com", "https://site-b.com"]
    custom_app = create_app(allowed_origins=custom_origins)
    client = TestClient(custom_app)

    # Site A allowed
    res_a = client.get("/", headers={"Origin": "https://site-a.com"})
    assert res_a.headers.get("access-control-allow-origin") == "https://site-a.com"
    assert res_a.headers.get("access-control-allow-credentials") == "true"

    # Site B allowed
    res_b = client.get("/", headers={"Origin": "https://site-b.com"})
    assert res_b.headers.get("access-control-allow-origin") == "https://site-b.com"
    assert res_b.headers.get("access-control-allow-credentials") == "true"

    # Unapproved site rejected
    res_c = client.get("/", headers={"Origin": "https://site-c.com"})
    assert "access-control-allow-origin" not in res_c.headers


def test_http_preflight_options_approved_origin():
    client = TestClient(app)
    res = client.options(
        "/",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization, Content-Type",
        },
    )
    assert res.status_code == 200
    assert res.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert res.headers.get("access-control-allow-credentials") == "true"
    allow_methods = res.headers.get("access-control-allow-methods", "")
    assert "POST" in allow_methods
    allow_headers = res.headers.get("access-control-allow-headers", "").lower()
    assert "authorization" in allow_headers
    assert "content-type" in allow_headers


def test_http_preflight_options_unapproved_origin():
    client = TestClient(app)
    res = client.options(
        "/",
        headers={
            "Origin": "https://unapproved-origin.com",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert res.status_code == 400 or "access-control-allow-origin" not in res.headers


def test_production_mode_missing_origins_fails_fast(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.delenv("ALLOWED_ORIGINS", raising=False)
    with pytest.raises(RuntimeError, match="ALLOWED_ORIGINS must be set in production mode"):
        get_allowed_origins()

    with pytest.raises(RuntimeError, match="ALLOWED_ORIGINS must be set in production mode"):
        create_app()


def test_production_mode_empty_origins_fails_fast():
    with pytest.raises(RuntimeError, match="ALLOWED_ORIGINS must contain at least one valid"):
        get_allowed_origins(raw_origins="", app_env="production")

    with pytest.raises(RuntimeError, match="ALLOWED_ORIGINS must contain at least one valid"):
        get_allowed_origins(raw_origins="   ", app_env="production")


def test_production_mode_wildcard_only_origins_fails_fast():
    with pytest.raises(RuntimeError, match="ALLOWED_ORIGINS must contain at least one valid"):
        get_allowed_origins(raw_origins="*", app_env="production")

    with pytest.raises(RuntimeError, match="ALLOWED_ORIGINS must contain at least one valid"):
        get_allowed_origins(raw_origins=" * , * ", app_env="production")


def test_production_mode_valid_origins_succeeds(monkeypatch):
    monkeypatch.setenv("APP_ENV", "production")
    monkeypatch.setenv("ALLOWED_ORIGINS", "https://prod.myplatform.edu, https://admin.myplatform.edu")
    origins = get_allowed_origins()
    assert origins == ["https://prod.myplatform.edu", "https://admin.myplatform.edu"]

    prod_app = create_app()
    prod_client = TestClient(prod_app)
    res = prod_client.get("/", headers={"Origin": "https://prod.myplatform.edu"})
    assert res.headers.get("access-control-allow-origin") == "https://prod.myplatform.edu"
    assert res.headers.get("access-control-allow-credentials") == "true"

    res_blocked = prod_client.get("/", headers={"Origin": "http://localhost:5173"})
    assert "access-control-allow-origin" not in res_blocked.headers


def test_development_fallback_explicit_and_default(monkeypatch):
    monkeypatch.delenv("ALLOWED_ORIGINS", raising=False)

    # Explicit development mode
    dev_origins = get_allowed_origins(app_env="development")
    assert dev_origins == DEFAULT_ORIGINS

    # Default when APP_ENV is unset
    monkeypatch.delenv("APP_ENV", raising=False)
    default_origins = get_allowed_origins()
    assert default_origins == DEFAULT_ORIGINS


def test_create_app_explicit_wildcard_in_production_fails_fast():
    with pytest.raises(RuntimeError, match="ALLOWED_ORIGINS must contain at least one valid"):
        create_app(allowed_origins=["*"], app_env="production")


def test_create_app_explicit_empty_in_production_fails_fast():
    with pytest.raises(RuntimeError, match="ALLOWED_ORIGINS must contain at least one valid"):
        create_app(allowed_origins=[], app_env="production")


def test_create_app_explicit_whitespace_in_production_fails_fast():
    with pytest.raises(RuntimeError, match="ALLOWED_ORIGINS must contain at least one valid"):
        create_app(allowed_origins=["   "], app_env="production")


def test_create_app_explicit_valid_origins_in_production():
    custom_app = create_app(allowed_origins=["https://secure.example.com"], app_env="production")
    client = TestClient(custom_app)
    res = client.get("/", headers={"Origin": "https://secure.example.com"})
    assert res.status_code == 200
    assert res.headers.get("access-control-allow-origin") == "https://secure.example.com"
    assert res.headers.get("access-control-allow-credentials") == "true"


