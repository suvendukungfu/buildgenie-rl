from __future__ import annotations

from fastapi.testclient import TestClient

from server.app import app

client = TestClient(app)


def test_reset_endpoint_accepts_payload_fields() -> None:
    response = client.post(
        "/reset",
        json={
            "seed": 3,
            "episode_id": "episode-2",
            "task_id": "medium",
            "project_description": "Marketplace replatform",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["observation"]["project_state"]["task_id"] == "medium"
    assert payload["reward"] == 0.0
    assert payload["done"] is False


def test_metadata_endpoint_exposes_environment_details() -> None:
    response = client.get("/metadata")
    assert response.status_code == 200
    body = response.json()
    assert body["name"] == "BuildGenie-RL"
    assert "system design" in body["description"].lower()


def test_schema_endpoint_returns_action_observation_and_state() -> None:
    response = client.get("/schema")
    assert response.status_code == 200
    payload = response.json()
    assert "action" in payload
    assert "observation" in payload
    assert "state" in payload


def test_step_endpoint_returns_typed_observation() -> None:
    client.post("/reset", json={"task_id": "hard", "seed": 1})
    response = client.post(
        "/step",
        json={
            "action": {
                "action_type": "features",
                "summary": "Scope ingestion MVP",
                "rationale": "Use stream ingestion, partitioned event log, and multi-region failover.",
                "decisions": ["stream ingestion", "partitioned event log", "multi-region failover"],
                "quality_score": 0.95,
            }
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["observation"]["project_state"]["task_id"] == "hard"
    assert 0.0 <= payload["reward"] <= 1.0


def test_runtime_health_and_state_endpoints_are_available() -> None:
    assert client.get("/health").status_code == 200
    assert client.get("/state").status_code == 200
