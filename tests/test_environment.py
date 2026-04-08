from environment import BuildGenieEnvironment
from models import ActionKind, BuildGenieAction


def test_environment_initialization() -> None:
    env = BuildGenieEnvironment(task_id="easy")
    observation = env.reset(task_id="easy", seed=3)
    assert observation.project_state.current_stage == ActionKind.FEATURES
    assert observation.project_state.budget_remaining == 15_000.0
    assert observation.reward == 0.0


def test_reward_normalization() -> None:
    env = BuildGenieEnvironment(task_id="hard")
    observation = env.step(
        BuildGenieAction(
            action_type=ActionKind.FEATURES,
            summary="Scalable Event Bus",
            rationale="Use distributed kafka, sharding, and failover for billion-scale throughput.",
            decisions=["partitioned kafka", "sharded storage", "multi-region failover"],
            quality_score=0.95,
        )
    )
    assert observation.reward is not None
    assert 0.0 <= observation.reward <= 1.0


def test_stage_sequence_penalty() -> None:
    env = BuildGenieEnvironment(task_id="easy")
    observation = env.step(
        BuildGenieAction(
            action_type=ActionKind.ROADMAP,
            summary="Plan too early",
            rationale="Skip directly to roadmap work.",
            decisions=["future launch"],
            quality_score=0.8,
        )
    )
    assert observation.reward is not None
    assert observation.reward < 0.6


def test_reset_clears_reward_history_and_loop_penalties() -> None:
    env = BuildGenieEnvironment(task_id="hard", seed=11)
    action = BuildGenieAction(
        action_type=ActionKind.FEATURES,
        summary="Distributed ingestion",
        rationale="Use distributed kafka and sharding for throughput.",
        decisions=["kafka", "redis", "sharding"],
        quality_score=0.92,
    )
    first = env.step(action)
    env.reset(task_id="hard", seed=11)
    second = env.step(action)
    assert first.reward == second.reward


def test_boardroom_feedback_is_populated() -> None:
    env = BuildGenieEnvironment(task_id="medium", seed=5)
    observation = env.step(
        BuildGenieAction(
            action_type=ActionKind.FEATURES,
            summary="Scope alerting MVP",
            rationale="Focus on gps precision and real-time alerting first.",
            decisions=["gps precision", "real-time alerting", "operator dashboard"],
            quality_score=0.9,
        )
    )
    assert observation.boardroom_feedback is not None
    assert observation.boardroom_feedback.vpe_verdict is not None
    assert observation.boardroom_feedback.aggregated_verdict is not None
