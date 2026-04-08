from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field

try:
    from openenv.core.env_server.types import Action, Observation, State
except ImportError:  # pragma: no cover
    class Action(BaseModel):
        metadata: dict[str, Any] = Field(default_factory=dict)

    class Observation(BaseModel):
        done: bool = False
        reward: float | None = None
        metadata: dict[str, Any] = Field(default_factory=dict)

    class State(BaseModel):
        episode_id: str | None = None
        step_count: int = 0


class ActionKind(str, Enum):
    FEATURES = "features"
    STACK = "stack"
    ARCHITECTURE = "architecture"
    ROADMAP = "roadmap"
    OPTIMIZATION = "optimization"
    COMPLETE = "complete"


class BuildGenieAction(Action):
    action_type: ActionKind
    summary: str
    rationale: str
    decisions: list[str] = Field(default_factory=list)
    quality_score: float = Field(default=0.8, ge=0.0, le=1.0)


class BoardroomFeedback(BaseModel):
    verdict: str
    vpe_verdict: str | None = None
    product_verdict: str | None = None
    architect_verdict: str | None = None
    cfo_verdict: str | None = None
    ciso_verdict: str | None = None
    aggregated_verdict: str | None = None
    strengths: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    trade_offs: list[str] = Field(default_factory=list)
    consequences: str = ""


class ProjectState(BaseModel):
    task_id: str
    task_title: str
    project_description: str | None = None
    current_stage: ActionKind
    budget_remaining: float
    time_remaining: int
    technical_debt: float = 0.1
    scalability_score: float = 0.0
    system_reliability: float = 0.95
    risk_factor: float = 0.1
    decision_confidence: float = 0.8
    investor_score: float = 50.0
    carbon_intensity: float = 0.0
    latency_p99: float = 20.0
    contradictions: list[str] = Field(default_factory=list)
    failure_modes: list[str] = Field(default_factory=list)
    active_anomalies: list[str] = Field(default_factory=list)
    decision_history: list[dict[str, str]] = Field(default_factory=list)
    strategy_evolution: list[str] = Field(default_factory=list)


class BuildGenieObservation(Observation):
    project_state: ProjectState
    boardroom_feedback: BoardroomFeedback | None = None
    explainability: dict[str, str] = Field(default_factory=dict)
    info: dict[str, Any] = Field(default_factory=dict)


class BuildGenieState(State):
    task_id: str
    project_state: ProjectState
    last_reward: float = 0.0
    last_boardroom_feedback: BoardroomFeedback | None = None
    last_action_type: ActionKind | None = None
