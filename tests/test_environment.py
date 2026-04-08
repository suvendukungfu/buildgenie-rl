import pytest
from environment import BuildGenieEnvironment
from models import ActionKind, BuildGenieAction

def test_environment_initialization():
    env = BuildGenieEnvironment(task_id="easy")
    assert env.state.current_stage == ActionKind.FEATURES
    assert env.state.budget_remaining == 15000.0

def test_reward_normalization():
    env = BuildGenieEnvironment(task_id="hard")
    # Simulate a high-quality action
    action = BuildGenieAction(
        action_type=ActionKind.FEATURES,
        summary="Scalable Event Bus",
        rationale="Microservices with Kafka for billion-event throughput.",
        decisions=["Kafka", "Microservices"]
    )
    obs, reward, done, info = env.step(action)
    assert 0 <= reward <= 1.0

def test_stage_sequence_penalty():
    env = BuildGenieEnvironment(task_id="easy")
    # Skip TO 'roadmap' (out of order)
    action = BuildGenieAction(
        action_type=ActionKind.ROADMAP,
        summary="Future Roadmap",
        rationale="Planning ahead.",
        decisions=["Q3 Launch"]
    )
    obs, reward, done, info = env.step(action)
    # Reward should be low due to sequence penalty
    assert reward < 0.5 

def test_boardroom_audit_logic():
    env = BuildGenieEnvironment(task_id="easy")
    action = BuildGenieAction(
        action_type=ActionKind.FEATURES,
        summary="Simple App",
        rationale="Low cost.",
        decisions=["Serverless"]
    )
    obs, reward, done, info = env.step(action)
    assert "boardroom" in info
    assert "vpe_verdict" in info["boardroom"]
    assert "product_verdict" in info["boardroom"]
    assert "architect_verdict" in info["boardroom"]
    assert "Healthy: Engineering pipeline clear." in info["boardroom"]["vpe_verdict"]
