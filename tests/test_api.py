from fastapi.testclient import TestClient
from unittest.mock import MagicMock
from types import SimpleNamespace
import api

client = TestClient(api.app)


def test_missing_thread_id():
    response = client.post("/chat", json={
        "message": "Hello"
    })

    assert response.status_code == 422


def test_missing_message():
    response = client.post("/chat", json={
        "thread_id": "customer-1"
    })

    assert response.status_code == 422


def test_invalid_message_type():
    response = client.post("/chat", json={
        "thread_id": "customer-1",
        "message": 123
    })

    assert response.status_code == 422


def test_normal_chat(monkeypatch):
    mock_graph = MagicMock()

    mock_graph.get_state.return_value = SimpleNamespace(tasks=[])

    mock_graph.invoke.return_value = {
        "messages": [
            SimpleNamespace(content="What is your order number?")
        ]
    }

    monkeypatch.setattr(api, "graph", mock_graph)

    response = client.post("/chat", json={
        "thread_id": "customer-1",
        "message": "I want to return an item"
    })

    assert response.status_code == 200
    assert response.json()["reply"] == "What is your order number?"
    assert response.json()["status"] == "completed"