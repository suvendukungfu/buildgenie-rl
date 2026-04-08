from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TaskSpec(BaseModel):
    model_config = ConfigDict(extra="forbid")

    task_id: str
    difficulty: Literal["easy", "medium", "hard"]
    title: str
    prompt: str
    project_description: str
    success_criteria: list[str] = Field(default_factory=list)
    mandatory_features: list[str] = Field(default_factory=list)
    recommended_stack: list[str] = Field(default_factory=list)
    required_architecture: list[str] = Field(default_factory=list)
    required_roadmap: list[str] = Field(default_factory=list)
    innovation_keywords: list[str] = Field(default_factory=list)
    anti_patterns: list[str] = Field(default_factory=list)
    boardroom_priority: list[str] = Field(default_factory=list)
    risk_hotspots: list[str] = Field(default_factory=list)
    budget_limit: float = Field(ge=0.0)
    time_limit_days: float = Field(ge=0.0)
    target_users: int = Field(ge=1)
    latency_target_seconds: float = Field(gt=0.0)
    availability_target: float = Field(ge=0.0, le=1.0)
    simplicity_bias: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="How strongly the task prefers lean execution over ambitious architecture.",
    )

