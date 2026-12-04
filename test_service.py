import time
import pytest
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_send_task_due_reminder_success(client):
    payload = {
        "user_id": "u-101",
        "recipient": "ethan@example.com",
        "message": "Submit Sprint 3 microservice code",
        "due_date": "2026-12-10",
    }
    res = client.post("/notifications", json=payload)
    assert res.status_code == 201
    body = res.get_json()
    assert body["status"] == "delivered"
    assert body["user_id"] == "u-101"
    assert body["recipient"] == "ethan@example.com"
    assert "Submit Sprint 3 microservice code" in body["formatted_message"]


def test_send_reminder_validation_errors(client):
    # Missing recipient and empty message
    res = client.post("/notifications", json={
        "user_id": "u-101",
        "recipient": "",
        "message": "   ",
        "due_date": "2026-12-10",
    })
    assert res.status_code == 400
    body = res.get_json()
    assert body["error"] == "Validation failed"
    assert len(body["details"]) >= 2


def test_get_notification_history_chronological(client):
    for i in range(1, 4):
        client.post("/notifications", json={
            "user_id": "u-101",
            "recipient": "ethan@example.com",
            "message": f"Task {i}",
            "due_date": f"2026-12-0{i}",
        })

    res = client.get("/notifications/u-101")
    assert res.status_code == 200
    body = res.get_json()
    assert body["count"] == 3
    assert [n["message"] for n in body["notifications"]] == ["Task 1", "Task 2", "Task 3"]


def test_get_notification_history_empty_user(client):
    res = client.get("/notifications/u-999")
    assert res.status_code == 200
    body = res.get_json()
    assert body["count"] == 0
    assert body["notifications"] == []


def test_non_functional_performance_and_reliability(client):
    # 100 sequential POST requests: 100% succeed without crash, >= 95% under 1 second
    latencies = []
    for i in range(100):
        start = time.perf_counter()
        res = client.post("/notifications", json={
            "user_id": f"u-{i % 50}",
            "recipient": f"user{i}@example.com",
            "message": f"Reminder #{i}",
            "due_date": "2026-12-15",
        })
        elapsed = time.perf_counter() - start
        latencies.append(elapsed)
        assert res.status_code == 201

    under_one_sec = sum(1 for t in latencies if t < 1.0)
    assert under_one_sec >= 95

    # 50 history queries verify exact user isolation & accuracy
    for uid_num in range(50):
        uid = f"u-{uid_num}"
        res = client.get(f"/notifications/{uid}")
        assert res.status_code == 200
        body = res.get_json()
        assert body["count"] == 2
        assert all(n["user_id"] == uid for n in body["notifications"])