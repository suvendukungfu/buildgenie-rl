from enum import Enum
from typing import Dict, List
from pydantic import BaseModel, Field

class ActionKind(str, Enum):
    FEATURES = "features"
    STACK = "stack"
    ARCHITECTURE = "architecture"
    ROADMAP = "roadmap"
    OPTIMIZATION = "optimization"
    COMPLETE = "complete"

class ProjectStage(str, Enum):
    INITIAL = "initial"
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    COMPLETE = "complete"

class BuildGenieAction(BaseModel):
    action_type: ActionKind
    summary: str
    rationale: str
    decisions: List[str]
    quality_score: float = Field(0.8, ge=0, le=1)

class BoardroomFeedback(BaseModel):
    verdict: str
    vpe_verdict: str | None = None
    product_verdict: str | None = None
    architect_verdict: str | None = None
    cfo_verdict: str | None = None
    ciso_verdict: str | None = None
    aggregated_verdict: str | None = None
    strengths: List[str]
    risks: List[str]
    trade_offs: List[str]
    consequences: str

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
    carbon_intensity: float = 0.0  # gCO2eq
    latency_p99: float = 20.0      # ms
    contradictions: List[str] = Field(default_factory=list)
    failure_modes: List[str] = Field(default_factory=list)
    active_anomalies: List[str] = Field(default_factory=list)
    decision_history: List[Dict[str, str]] = Field(default_factory=list)
    strategy_evolution: List[str] = Field(default_factory=list)

class StepObservation(BaseModel):
    project_state: ProjectState
    reward: float
    done: bool
    boardroom_feedback: BoardroomFeedback
