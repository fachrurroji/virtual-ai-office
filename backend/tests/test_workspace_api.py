from fastapi.testclient import TestClient
from app.main import app


def test_create_channel_and_task_then_update_task():
    client = TestClient(app)

    channel = client.post('/api/channels', json={'name': 'sales', 'description': 'Sales discussions'}).json()
    assert channel['id'] == 'sales'

    task = client.post('/api/tasks', json={'title': 'Follow up leads', 'agent_id': 'marketing'}).json()
    assert task['status'] == 'To Do'

    updated = client.put(f"/api/tasks/{task['id']}", json={**task, 'status': 'In Progress', 'progress': 45}).json()
    assert updated['status'] == 'In Progress'
    assert updated['progress'] == 45

    tasks = client.get('/api/tasks').json()
    assert any(item['title'] == 'Follow up leads' for item in tasks)
