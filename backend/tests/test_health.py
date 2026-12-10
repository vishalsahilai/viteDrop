def test_health_and_openapi(client):
    for path in ("/health", "/health/live", "/health/ready", "/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 200
    specification = client.get("/openapi.json").json()
    assert "/api/v1/requests/{request_id}/confirm-donation" in specification["paths"]
    assert specification["components"]["securitySchemes"]["HTTPBearer"]["scheme"] == "bearer"
    assert client.get("/missing").json()["success"] is False


def test_cors_for_nextjs_origin(client):
    headers = {
        "Origin": "http://localhost:3000",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "authorization,content-type",
    }
    response = client.options("/api/v1/requests", headers=headers)
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"
    assert response.headers["access-control-allow-credentials"] == "true"
    response = client.options("/api/v1/requests", headers={**headers, "Origin": "https://untrusted.example"})
    assert "access-control-allow-origin" not in response.headers
