from fastapi.testclient import TestClient
from app.main import app


def test_default_agents_do_not_expose_api_keys():
    client = TestClient(app)

    response = client.get("/api/agents")

    assert response.status_code == 200
    agents = response.json()
    assert {agent["id"] for agent in agents} >= {"ceo", "finance", "marketing", "admin"}
    assert all("api_key" not in agent for agent in agents)


def test_post_message_persists_user_and_agent_messages():
    client = TestClient(app)

    response = client.post("/api/channels/general/messages", json={"content": "Kita buat aplikasi kantor virtual AI"})

    assert response.status_code == 200
    payload = response.json()
    assert payload["user_message"]["sender_type"] == "user"
    assert "agent_messages" in payload

    history = client.get("/api/channels/general/messages").json()
    assert any(message["content"] == "Kita buat aplikasi kantor virtual AI" for message in history)


