from fastapi.testclient import TestClient
from app.main import app


def test_update_agent_accepts_api_key_but_response_hides_it():
    client = TestClient(app)

    response = client.put("/api/agents/finance", json={
        "id": "finance",
        "name": "Finance Agent",
        "department": "Finance",
        "role": "FIN",
        "endpoint": "https://openrouter.ai/api/v1",
        "api_key": "new-secret",
        "model": "openai/gpt-4o-mini",
        "temperature": 0.2,
        "max_tokens": 700,
    })

    assert response.status_code == 200
    payload = response.json()
    assert payload["endpoint"] == "https://openrouter.ai/api/v1"
    assert payload["model"] == "openai/gpt-4o-mini"
    assert "api_key" not in payload


def test_update_agent_preserves_existing_api_key_when_blank():
    client = TestClient(app)
    client.put("/api/agents/admin", json={
        "id": "admin",
        "name": "Admin Agent",
        "department": "Operations",
        "role": "ADM",
        "endpoint": "https://provider.example/v1",
        "api_key": "stored-secret",
        "model": "first-model",
        "temperature": 0.4,
        "max_tokens": 900,
    })

    response = client.put("/api/agents/admin", json={
        "id": "admin",
        "name": "Admin Agent",
        "department": "Operations",
        "role": "ADM",
        "endpoint": "https://provider.example/v1",
        "api_key": "",
        "model": "second-model",
        "temperature": 0.4,
        "max_tokens": 900,
    })

    assert response.status_code == 200
    assert response.json()["status"] == "online"
