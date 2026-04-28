from fastapi.testclient import TestClient
from app.main import app


def test_continue_discussion_returns_one_agent_message():
    client = TestClient(app)
    client.post('/api/channels/general/messages', json={'content': 'Mulai diskusi aktif'})

    response = client.post('/api/channels/general/continue', json={})

    assert response.status_code == 200
    payload = response.json()
    assert payload['sender_type'] == 'agent'
    assert payload['agent_id']
    assert isinstance(payload['content'], str)
