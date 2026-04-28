from fastapi.testclient import TestClient
from app.main import app


def test_user_question_gets_at_least_one_agent_even_without_keyword():
    client = TestClient(app)

    response = client.post('/api/channels/general/messages', json={'content': 'ini gimana ya?'})

    assert response.status_code == 200
    payload = response.json()
    assert len(payload['agent_messages']) >= 1
    assert payload['agent_messages'][0]['sender_type'] == 'agent'
