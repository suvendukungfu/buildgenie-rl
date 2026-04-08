from __future__ import annotations

import random
from pathlib import Path
from uuid import uuid4
from typing import Any

from pydantic import BaseModel

from models import (
    ActionKind,
    BoardroomFeedback,
    BuildGenieAction,
    BuildGenieObservation,
    BuildGenieState,
    ProjectState,
)
from tasks import TASKS
from tasks.common import TaskSpec

try:
    from openenv.core.env_server.interfaces import Environment
    from openenv.core.env_server.types import EnvironmentMetadata
except ImportError:  # pragma: no cover
    class Environment:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            pass

    class EnvironmentMetadata(BaseModel):
        name: str
        description: str
        readme_content: str | None = None
        version: str | None = None
        author: str | None = None
        documentation_url: str | None = None


class BuildGenieEnvironment(Environment):
    """Typed OpenEnv simulation for system design and CTO decision making."""

    SUPPORTS_CONCURRENT_SESSIONS = True
    ACTION_SEQUENCE = (
        ActionKind.FEATURES,
        ActionKind.STACK,
        ActionKind.ARCHITECTURE,
        ActionKind.ROADMAP,
        ActionKind.OPTIMIZATION,
        ActionKind.COMPLETE,
    )

    def __init__(
        self,
        task_id: str = "hard",
        seed: int | None = None,
        episode_id: str | None = None,
        project_description: str | None = None,
        transform: Any | None = None,
        rubric: Any | None = None,
    ) -> None:
        super().__init__(transform=transform, rubric=rubric)
        self._rng = random.Random()
        self._reward_history: list[float] = []
        self._seen_action_fingerprints: set[str] = set()
        self._last_action: ActionKind | None = None
        self._task = self._get_task_config(task_id)
        self.task_id = task_id
        self.episode_id = episode_id
        self.project_description = project_description
        self._apply_seed(seed)
        self._state = self._fresh_state(
            episode_id=episode_id,
            project_description=project_description,
        )

    def _fresh_state(
        self,
        *,
        episode_id: str | None,
        project_description: str | None,
    ) -> BuildGenieState:
        description = project_description or self._task.project_description
        project_state = ProjectState(
            task_id=self._task.task_id,
            task_title=self._task.title,
            project_description=description,
            current_stage=ActionKind.FEATURES,
            budget_remaining=self._task.budget_limit,
            time_remaining=self._task.time_limit_days,
            technical_debt=0.08 if self._task.difficulty == "easy" else 0.12,
            scalability_score=0.05 if self._task.difficulty == "easy" else 0.12,
            system_reliability=0.95,
            risk_factor=0.12,
            decision_confidence=0.7,
            investor_score=55.0,
            carbon_intensity=42.0,
            latency_p99=max(8.0, self._task.latency_target_seconds * 1000 * 1.5),
        )
        return BuildGenieState(
            episode_id=episode_id or str(uuid4()),
            step_count=0,
            task_id=self._task.task_id,
            project_state=project_state,
            last_reward=0.0,
        )

    def reset(
        self,
        task_id: str | None = None,
        seed: int | None = None,
        episode_id: str | None = None,
        project_description: str | None = None,
        **_: Any,
    ) -> BuildGenieObservation:
        if task_id is not None:
            self.task_id = task_id
            self._task = self._get_task_config(task_id)
        self.episode_id = episode_id
        self.project_description = project_description
        self._apply_seed(seed)
        self._reward_history = []
        self._seen_action_fingerprints = set()
        self._last_action = None
        self._state = self._fresh_state(
            episode_id=episode_id,
            project_description=project_description,
        )
        return self._build_observation(
            reward=0.0,
            done=False,
            boardroom_feedback=None,
            explainability={
                "why": "Episode reset and ready for a new systems strategy.",
                "improves": "Fresh state, reproducible seed handling, and clean reward history.",
                "risks": "None yet. Use the early steps to establish the right architecture.",
            },
            info={"event": "reset"},
        )

    async def reset_async(
        self,
        seed: int | None = None,
        episode_id: str | None = None,
        **kwargs: Any,
    ) -> BuildGenieObservation:
        return self.reset(seed=seed, episode_id=episode_id, **kwargs)

    def step(
        self,
        action: BuildGenieAction,
        timeout_s: float | None = None,
        **_: Any,
    ) -> BuildGenieObservation:
        del timeout_s

        project = self._state.project_state
        self._state.step_count += 1

        stage = project.current_stage
        stage_match = action.action_type == stage
        text_blob = self._action_text(action)
        expected_keywords = self._task.stage_keywords(stage.value)
        coverage_score = self._keyword_score(text_blob, expected_keywords)
        innovation_score = self._keyword_score(text_blob, self._task.innovation_keywords)
        anti_pattern_hits = [
            keyword for keyword in self._task.anti_patterns if keyword in text_blob
        ]
        contradictions = self._detect_contradictions(text_blob, anti_pattern_hits)
        complexity_hits = self._complexity_hits(text_blob)
        if self._task.simplicity_bias >= 0.75 and complexity_hits:
            contradictions.append(
                "Over-engineering this task burns runway faster than it creates user value."
            )

        is_loop = self._last_action == action.action_type
        fingerprint = self._action_fingerprint(action)
        repeated_strategy = fingerprint in self._seen_action_fingerprints
        self._seen_action_fingerprints.add(fingerprint)
        self._last_action = action.action_type

        execution_quality = self._execution_quality(
            quality_score=action.quality_score,
            coverage_score=coverage_score,
            innovation_score=innovation_score,
            stage_match=stage_match,
            contradiction_count=len(contradictions),
            repeated_strategy=repeated_strategy,
        )

        self._apply_resource_burn(project, action.action_type, execution_quality)

        resolved_anomaly = None
        if project.active_anomalies and action.action_type in {
            ActionKind.STACK,
            ActionKind.ARCHITECTURE,
            ActionKind.OPTIMIZATION,
        }:
            recovery_chance = 0.35 + (execution_quality * 0.45)
            if self._rng.random() < recovery_chance:
                resolved_anomaly = project.active_anomalies.pop(0)
                project.system_reliability = min(1.0, project.system_reliability + 0.08)
                project.risk_factor = max(0.0, project.risk_factor - 0.05)

        triggered_anomaly = self._trigger_anomaly(
            project=project,
            stage_match=stage_match,
            contradiction_count=len(contradictions),
        )

        if stage_match:
            self._apply_stage_progress(
                project=project,
                action=action,
                execution_quality=execution_quality,
                coverage_score=coverage_score,
            )
        else:
            self._apply_stage_mismatch_penalty(project, execution_quality)

        project.contradictions = contradictions
        self._update_operating_metrics(project, execution_quality)
        project.investor_score = self._compute_investor_score(project)

        reward = self._compute_reward(
            project=project,
            stage_match=stage_match,
            coverage_score=coverage_score,
            innovation_score=innovation_score,
            contradiction_count=len(contradictions),
            is_loop=is_loop,
            repeated_strategy=repeated_strategy,
            complexity_hits=len(complexity_hits),
        )
        self._reward_history.append(reward)

        boardroom_feedback = self._generate_boardroom(project)
        done = (
            project.current_stage == ActionKind.COMPLETE
            or project.budget_remaining <= 0
            or project.time_remaining <= 0
            or project.system_reliability < 0.35
        )

        project.decision_history.append(
            {
                "action": action.action_type.value,
                "why": action.rationale,
                "what": action.summary,
                "impact": f"reward={reward:.2f} stage_match={stage_match}",
            }
        )
        project.strategy_evolution.append(
            f"{self._state.step_count}:{action.action_type.value}:{reward:.2f}"
        )

        self._state.last_reward = reward
        self._state.last_boardroom_feedback = boardroom_feedback
        self._state.last_action_type = action.action_type

        info = {
            "stage_match": stage_match,
            "coverage_score": round(coverage_score, 2),
            "innovation_score": round(innovation_score, 2),
            "contradictions": contradictions,
            "resolved_anomaly": resolved_anomaly,
            "triggered_anomaly": triggered_anomaly,
            "anti_patterns": anti_pattern_hits,
        }
        explainability = self._generate_dynamic_explainability(
            action=action,
            project=project,
            contradictions=contradictions,
            triggered_anomaly=triggered_anomaly,
            resolved_anomaly=resolved_anomaly,
        )
        return self._build_observation(
            reward=reward,
            done=done,
            boardroom_feedback=boardroom_feedback,
            explainability=explainability,
            info=info,
        )

    async def step_async(
        self,
        action: BuildGenieAction,
        timeout_s: float | None = None,
        **kwargs: Any,
    ) -> BuildGenieObservation:
        return self.step(action, timeout_s=timeout_s, **kwargs)

    @property
    def state(self) -> BuildGenieState:
        return self._state

    def _build_observation(
        self,
        *,
        reward: float,
        done: bool,
        boardroom_feedback: BoardroomFeedback | None,
        explainability: dict[str, str],
        info: dict[str, Any],
    ) -> BuildGenieObservation:
        return BuildGenieObservation(
            project_state=self._state.project_state.model_copy(deep=True),
            boardroom_feedback=(
                boardroom_feedback.model_copy(deep=True) if boardroom_feedback else None
            ),
            explainability=explainability,
            info=info,
            reward=reward,
            done=done,
            metadata={
                "episode_id": self._state.episode_id,
                "step_count": self._state.step_count,
            },
        )

    def _action_text(self, action: BuildGenieAction) -> str:
        return " ".join(
            [
                action.summary.strip().lower(),
                action.rationale.strip().lower(),
                " ".join(decision.strip().lower() for decision in action.decisions),
            ]
        )

    def _action_fingerprint(self, action: BuildGenieAction) -> str:
        normalized_decisions = ",".join(sorted(decision.lower() for decision in action.decisions))
        return f"{action.action_type.value}|{normalized_decisions}"

    def _keyword_score(self, text_blob: str, keywords: list[str]) -> float:
        if not keywords:
            return 1.0
        hits = sum(1 for keyword in keywords if keyword.lower() in text_blob)
        return min(1.0, hits / len(keywords))

    def _complexity_hits(self, text_blob: str) -> list[str]:
        return [
            keyword
            for keyword in ("kafka", "microservices", "kubernetes", "multi-region")
            if keyword in text_blob
        ]

    def _detect_contradictions(
        self,
        text_blob: str,
        anti_pattern_hits: list[str],
    ) -> list[str]:
        contradictions = []
        for anti_pattern in anti_pattern_hits:
            contradictions.append(f"Detected anti-pattern: {anti_pattern}.")
        if self._task.task_id == "hard" and "http" in text_blob and "kafka" not in text_blob:
            contradictions.append(
                "REST-only ingestion is unlikely to meet the hard task throughput envelope."
            )
        if self._task.task_id in {"strategic", "sovereign"} and "single region" in text_blob:
            contradictions.append("Single-region control planes are too fragile for this mission.")
        return contradictions

    def _execution_quality(
        self,
        *,
        quality_score: float,
        coverage_score: float,
        innovation_score: float,
        stage_match: bool,
        contradiction_count: int,
        repeated_strategy: bool,
    ) -> float:
        value = (
            quality_score * 0.45
            + coverage_score * 0.35
            + innovation_score * 0.20
        )
        if not stage_match:
            value *= 0.7
        value -= contradiction_count * 0.06
        if repeated_strategy:
            value -= 0.05
        return max(0.0, min(1.0, value))

    def _apply_resource_burn(
        self,
        project: ProjectState,
        action_type: ActionKind,
        execution_quality: float,
    ) -> None:
        burn_factors = {
            ActionKind.FEATURES: 0.05,
            ActionKind.STACK: 0.06,
            ActionKind.ARCHITECTURE: 0.14,
            ActionKind.ROADMAP: 0.07,
            ActionKind.OPTIMIZATION: 0.12,
            ActionKind.COMPLETE: 0.02,
        }
        time_factors = {
            ActionKind.FEATURES: 1,
            ActionKind.STACK: 1,
            ActionKind.ARCHITECTURE: 2,
            ActionKind.ROADMAP: 1,
            ActionKind.OPTIMIZATION: 2,
            ActionKind.COMPLETE: 1,
        }
        burn_multiplier = 0.8 + ((1.0 - execution_quality) * 0.5)
        project.budget_remaining = max(
            0.0,
            project.budget_remaining
            - (self._task.budget_limit * burn_factors[action_type] * burn_multiplier),
        )
        project.time_remaining = max(0, project.time_remaining - time_factors[action_type])

    def _trigger_anomaly(
        self,
        *,
        project: ProjectState,
        stage_match: bool,
        contradiction_count: int,
    ) -> str | None:
        anomaly_probability = min(
            0.65,
            0.08 + (project.risk_factor * 0.28) + (contradiction_count * 0.07),
        )
        if not stage_match:
            anomaly_probability += 0.06
        if self._rng.random() >= anomaly_probability:
            return None

        events = [
            ("Regional outage", "reliability", 0.12),
            ("Capacity hotspot", "scalability", 0.10),
            ("Budget overrun", "budget", 0.08),
            ("Security incident", "risk", 0.14),
            ("Audit finding", "risk", 0.10),
        ]
        event, effect, magnitude = self._rng.choice(events)
        if event not in project.active_anomalies:
            project.active_anomalies.append(event)
        project.failure_modes.append(event)
        if effect == "reliability":
            project.system_reliability = max(0.0, project.system_reliability - magnitude)
        elif effect == "scalability":
            project.scalability_score = max(0.0, project.scalability_score - magnitude)
        elif effect == "budget":
            project.budget_remaining = max(
                0.0, project.budget_remaining - (self._task.budget_limit * magnitude)
            )
        elif effect == "risk":
            project.risk_factor = min(1.0, project.risk_factor + magnitude)
        return event

    def _apply_stage_progress(
        self,
        *,
        project: ProjectState,
        action: BuildGenieAction,
        execution_quality: float,
        coverage_score: float,
    ) -> None:
        project.scalability_score = min(
            1.0,
            project.scalability_score + 0.08 + (execution_quality * 0.18),
        )
        reliability_bonus = 0.03 + (execution_quality * 0.08)
        if action.action_type == ActionKind.OPTIMIZATION:
            reliability_bonus += 0.04
        project.system_reliability = min(1.0, project.system_reliability + reliability_bonus)
        project.technical_debt = max(0.0, project.technical_debt - (0.03 + execution_quality * 0.08))
        project.risk_factor = max(0.0, project.risk_factor - (0.03 + execution_quality * 0.06))
        project.decision_confidence = min(1.0, 0.55 + (execution_quality * 0.4))
        if coverage_score >= 0.45 or not self._task.stage_keywords(action.action_type.value):
            self._advance_stage(project)
        else:
            project.technical_debt = min(1.0, project.technical_debt + 0.04)

    def _apply_stage_mismatch_penalty(
        self,
        project: ProjectState,
        execution_quality: float,
    ) -> None:
        penalty = 0.08 + ((1.0 - execution_quality) * 0.05)
        project.technical_debt = min(1.0, project.technical_debt + penalty)
        project.risk_factor = min(1.0, project.risk_factor + (penalty * 0.8))
        project.system_reliability = max(0.0, project.system_reliability - (penalty * 0.6))
        project.decision_confidence = max(0.2, project.decision_confidence - 0.08)

    def _update_operating_metrics(
        self,
        project: ProjectState,
        execution_quality: float,
    ) -> None:
        target_ms = self._task.latency_target_seconds * 1000
        project.latency_p99 = max(
            5.0,
            round(
                target_ms
                * (
                    1.15
                    + (project.technical_debt * 0.8)
                    + (len(project.active_anomalies) * 0.08)
                    - (project.scalability_score * 0.25)
                    - (execution_quality * 0.15)
                ),
                2,
            ),
        )
        project.carbon_intensity = round(
            max(
                15.0,
                35.0
                + (project.scalability_score * 75.0)
                + (project.technical_debt * 40.0)
                + (len(project.active_anomalies) * 8.0),
            ),
            2,
        )

    def _compute_reward(
        self,
        *,
        project: ProjectState,
        stage_match: bool,
        coverage_score: float,
        innovation_score: float,
        contradiction_count: int,
        is_loop: bool,
        repeated_strategy: bool,
        complexity_hits: int,
    ) -> float:
        stage_score = 1.0 if stage_match else 0.25
        correctness = min(1.0, (stage_score * 0.5) + (coverage_score * 0.35) + (innovation_score * 0.15))
        stability = max(
            0.0,
            min(
                1.0,
                (project.system_reliability * 0.5)
                + ((1.0 - project.risk_factor) * 0.3)
                + ((1.0 - project.technical_debt) * 0.2),
            ),
        )
        efficiency = max(
            0.0,
            min(
                1.0,
                ((project.budget_remaining / self._task.budget_limit) * 0.6)
                + ((project.time_remaining / self._task.time_limit_days) * 0.4),
            ),
        )
        simplicity = 1.0
        if self._task.simplicity_bias >= 0.75:
            simplicity = max(0.4, 1.0 - (complexity_hits * 0.18))

        reward = (
            correctness * 0.35
            + stability * 0.2
            + efficiency * 0.15
            + project.scalability_score * 0.2
            + simplicity * 0.1
        )
        reward -= contradiction_count * 0.08
        if is_loop:
            reward -= 0.18
        if repeated_strategy:
            reward -= 0.08
        if project.current_stage == ActionKind.COMPLETE:
            reward += 0.08
        return round(max(0.0, min(1.0, reward)), 2)

    def _compute_investor_score(self, project: ProjectState) -> float:
        target_ms = self._task.latency_target_seconds * 1000
        latency_penalty = max(0.0, (project.latency_p99 - target_ms) / max(target_ms, 1.0))
        score = (
            (project.budget_remaining / self._task.budget_limit) * 35
            + project.scalability_score * 25
            + project.system_reliability * 20
            + (1.0 - project.technical_debt) * 10
            + (1.0 - project.risk_factor) * 10
            - (latency_penalty * 8)
        )
        if project.current_stage == ActionKind.COMPLETE:
            score += 5
        return round(max(0.0, min(100.0, score)), 2)

    def _generate_boardroom(self, project: ProjectState) -> BoardroomFeedback:
        investor_confidence = "High" if project.investor_score >= 75 else "Moderate"
        verdict = f"{investor_confidence} confidence - {project.investor_score:.1f} RAIR"

        if project.technical_debt > 0.45:
            vpe_verdict = "WARNING: Delivery speed is slowing under rising technical debt."
        elif project.system_reliability < self._task.availability_target:
            vpe_verdict = "CAUTION: Reliability is below target and needs hardening."
        else:
            vpe_verdict = "Healthy: Execution discipline and delivery velocity look good."

        if project.budget_remaining < (self._task.budget_limit * 0.2):
            cfo_verdict = "WARNING: Runway is tight. Infrastructure choices must stay capital efficient."
        else:
            cfo_verdict = "Healthy: Burn rate is still within acceptable bounds."

        if project.risk_factor > 0.55:
            ciso_verdict = "REJECT: Current plan leaves material risk exposure unresolved."
        else:
            ciso_verdict = "Approved: Risk posture is acceptable for the current stage."

        if project.current_stage in {ActionKind.FEATURES, ActionKind.STACK} and project.decision_confidence < 0.55:
            product_verdict = "CONCERN: Strategy lacks enough clarity to protect delivery scope."
        else:
            product_verdict = "Aligned: Roadmap still supports the mission outcome."

        if project.scalability_score < 0.45 and self._task.difficulty == "hard":
            architect_verdict = "REJECT: Architecture is not yet credible for the task scale."
        elif project.contradictions:
            architect_verdict = "CAUTION: Architectural contradictions need to be resolved."
        else:
            architect_verdict = "Approved: Architecture direction is internally coherent."

        weighted_score = 0.0
        weighted_score += 0.25 if "Healthy" in vpe_verdict or "Approved" in vpe_verdict else -0.25
        weighted_score += 0.2 if "Aligned" in product_verdict else -0.2
        weighted_score += 0.3 if "Approved" in architect_verdict else -0.3
        weighted_score += 0.1 if "Healthy" in cfo_verdict else -0.1
        weighted_score += 0.15 if "Approved" in ciso_verdict else -0.15
        aggregated_verdict = (
            f"PROCEED: Board alignment secured ({weighted_score:.2f})"
            if weighted_score >= 0
            else f"PIVOT REQUIRED: Board rejects the current trajectory ({weighted_score:.2f})"
        )

        strengths = []
        if project.scalability_score >= 0.7:
            strengths.append("Scalability plan is credible.")
        if project.system_reliability >= self._task.availability_target:
            strengths.append("Reliability target is being protected.")
        if not strengths:
            strengths.append("Stage discipline is intact.")

        risks = []
        if project.active_anomalies:
            risks.append(f"Active anomalies: {', '.join(project.active_anomalies)}")
        if project.contradictions:
            risks.append("Decision quality is being dragged down by contradictions.")
        if not risks:
            risks.append("No critical blockers surfaced this step.")

        return BoardroomFeedback(
            verdict=verdict,
            vpe_verdict=vpe_verdict,
            product_verdict=product_verdict,
            architect_verdict=architect_verdict,
            cfo_verdict=cfo_verdict,
            ciso_verdict=ciso_verdict,
            aggregated_verdict=aggregated_verdict,
            strengths=strengths,
            risks=risks,
            trade_offs=["Short-term velocity vs. long-term system integrity."],
            consequences=(
                "Future funding and launch readiness depend on preserving reliability, budget, and risk discipline."
            ),
        )

    def _generate_dynamic_explainability(
        self,
        *,
        action: BuildGenieAction,
        project: ProjectState,
        contradictions: list[str],
        triggered_anomaly: str | None,
        resolved_anomaly: str | None,
    ) -> dict[str, str]:
        risks = []
        if contradictions:
            risks.append(contradictions[0])
        if triggered_anomaly:
            risks.append(f"Triggered anomaly: {triggered_anomaly}.")
        if project.budget_remaining < (self._task.budget_limit * 0.2):
            risks.append("Budget headroom is thin.")
        if not risks:
            risks.append("No new critical execution risk surfaced.")

        improvements = []
        if action.action_type in {ActionKind.ARCHITECTURE, ActionKind.OPTIMIZATION}:
            improvements.append("Improves resilience and scale readiness.")
        if resolved_anomaly:
            improvements.append(f"Resolved anomaly: {resolved_anomaly}.")
        if not improvements:
            improvements.append("Moves the program forward on its current critical path.")

        return {
            "why": f"Executed {action.action_type.value} to advance the {self._task.title} program.",
            "improves": " ".join(improvements),
            "risks": " ".join(risks),
        }

    def _advance_stage(self, project: ProjectState) -> None:
        current_index = self.ACTION_SEQUENCE.index(project.current_stage)
        if current_index < len(self.ACTION_SEQUENCE) - 1:
            project.current_stage = self.ACTION_SEQUENCE[current_index + 1]

    def _get_task_config(self, task_id: str) -> TaskSpec:
        try:
            return TASKS[task_id]
        except KeyError as exc:
            available = ", ".join(sorted(TASKS))
            raise ValueError(f"Unknown task_id '{task_id}'. Available tasks: {available}.") from exc

    def _apply_seed(self, seed: int | None) -> None:
        if seed is not None:
            self._rng.seed(seed)

    def get_metadata(self) -> EnvironmentMetadata:
        readme_path = Path(__file__).resolve().with_name("README.md")
        readme_content = readme_path.read_text(encoding="utf-8") if readme_path.exists() else None
        return EnvironmentMetadata(
            name="BuildGenie-RL",
            description="OpenEnv simulation for high-stakes system design, tradeoff analysis, and CTO decision making.",
            readme_content=readme_content,
            version="2.2.0",
            author="Suvendu Kumar Sahoo",
        )

    def close(self) -> None:
        return None
