from __future__ import annotations

from fastapi.testclient import TestClient

from environment import BuildGenieAction, BuildGenieEnvironment
from models import ActionKind
from server.app import app


client = TestClient(app)


def test_environment_reset_accepts_api_payload_fields():
    env = BuildGenieEnvironment(task_id="easy")

    state = env.reset(
        task_id="medium",
        seed=7,
        episode_id="episode-1",
        project_description="Regional commerce platform",
    )

    assert state.task_id == "medium"
    assert state.current_stage == ActionKind.FEATURES
    assert env.episode_id == "episode-1"
    assert env.project_description == "Regional commerce platform"


def test_environment_seed_makes_failures_reproducible():
    action = BuildGenieAction(
        action_type=ActionKind.FEATURES,
        summary="Resilient ingestion",
        rationale="Low-risk resilient architecture",
        decisions=["queue"],
    )

    env_one = BuildGenieEnvironment(task_id="hard", seed=13)
    env_two = BuildGenieEnvironment(task_id="hard", seed=13)

    observations_one = [env_one.step(action) for _ in range(4)]
    observations_two = [env_two.step(action) for _ in range(4)]

    assert [obs[1] for obs in observations_one] == [obs[1] for obs in observations_two]
    assert [obs[0].failure_modes for obs in observations_one] == [
        obs[0].failure_modes for obs in observations_two
    ]


def test_reset_endpoint_works_with_openenv_shape():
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
    assert payload["observation"]["task_id"] == "medium"
    assert payload["reward"] == 0.0
    assert payload["done"] is False


def test_metadata_endpoint_exposes_environment_details():
    response = client.get("/metadata")

    assert response.status_code == 200
    assert response.json()["name"] == "BuildGenie-RL"


def test_reset_endpoint_rejects_unknown_task():
    response = client.post("/reset", json={"task_id": "unknown"})

    assert response.status_code == 422
    assert "Unknown task_id" in response.json()["detail"]
