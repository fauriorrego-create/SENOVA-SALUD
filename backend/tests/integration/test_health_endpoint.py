from fastapi.testclient import TestClient

from app.infrastructure.config.settings import Settings, get_settings
from app.main import create_app


def _build_client(app_env: str = "development") -> TestClient:
    test_settings = Settings(
        app_env=app_env,
        database_url="",
        model_path="",
    )
    app = create_app(settings=test_settings)
    app.dependency_overrides[get_settings] = lambda: test_settings
    return TestClient(app)


def test_health_endpoint_reports_real_unconfigured_state() -> None:
    client = _build_client("development")

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    body = response.json()
    assert body["service"] == "Sanova API"
    assert body["status"] == "degraded"
    assert body["api"]["status"] == "operational"
    assert body["database"]["status"] == "not_configured"
    assert body["labRules"]["status"] == "unavailable"
    assert body["models"]["xray"]["status"] == "unavailable"
    assert body["models"]["lab"]["status"] == "unavailable"
    assert "timestamp" in body


def test_swagger_ui_and_openapi_are_available_in_development() -> None:
    client = _build_client("development")

    docs_response = client.get("/docs")
    openapi_response = client.get("/openapi.json")

    assert docs_response.status_code == 200
    assert "Swagger UI" in docs_response.text
    assert openapi_response.status_code == 200
    openapi_spec = openapi_response.json()
    assert openapi_spec["info"]["title"] == "Sanova API"
    assert "/api/v1/health" in openapi_spec["paths"]


def test_swagger_ui_and_openapi_are_disabled_in_production() -> None:
    client = _build_client("production")

    assert client.get("/docs").status_code == 404
    assert client.get("/openapi.json").status_code == 404


def test_unknown_route_returns_controlled_error_schema() -> None:
    client = _build_client("development")

    response = client.get("/api/v1/nonexistent")

    assert response.status_code == 404
    body = response.json()
    assert body["code"] == "HTTP_404"
    assert "message" in body
    assert "details" in body


def test_root_probe_and_normalized_cors_preflight_work_for_cloud_deploys() -> None:
    test_settings = Settings(
        _env_file=None,
        app_env="production",
        database_url="",
        model_path="",
        cors_origins="https://sanova-demo.vercel.app/",
    )
    app = create_app(settings=test_settings)
    app.dependency_overrides[get_settings] = lambda: test_settings
    client = TestClient(app)

    root_res = client.get("/")
    assert root_res.status_code == 200
    assert root_res.json()["health"] == "/api/v1/health"

    preflight = client.options(
        "/api/v1/health",
        headers={
            "Origin": "https://sanova-demo.vercel.app",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Accept, Content-Type",
        },
    )
    assert preflight.status_code == 200
    assert preflight.headers.get("access-control-allow-origin") == "https://sanova-demo.vercel.app"
