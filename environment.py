from __future__ import annotations

import random
from pathlib import Path
from typing import Any, List, Tuple

from models import (
    ActionKind,
    BoardroomFeedback,
    BuildGenieAction,
    ProjectState,
    StepObservation,
)
from tasks import TASKS

try:
    from fastapi import HTTPException
except ImportError:
    HTTPException = None

try:
    from openenv.core.env_server.types import EnvironmentMetadata
except ImportError:
    from pydantic import BaseModel

    class EnvironmentMetadata(BaseModel):
        name: str
        description: str
        readme_content: str | None = None
        version: str | None = None
        author: str | None = None
        documentation_url: str | None = None


class BuildGenieEnvironment:
    """Master RL Environment: High-Fidelity CTO Simulation."""

    SUPPORTS_CONCURRENT_SESSIONS = True

    def __init__(
        self,
        task_id: str = "hard",
        seed: int | None = None,
        episode_id: str | None = None,
        project_description: str | None = None,
    ):
        self._rng = random.Random()
        self.episode_id = episode_id
        self.project_description = project_description
        self.task_id = task_id
        self.task_config = self._get_task_config(task_id)
        self._apply_seed(seed)
        self.state = self._init_state()

    def _init_state(self) -> ProjectState:
        return ProjectState(
            task_id=self.task_id,
            task_title=self.task_config["title"],
            project_description=self.project_description,
            current_stage=ActionKind.FEATURES,
            budget_remaining=self.task_config["budget"],
            time_remaining=self.task_config["time"],
            technical_debt=0.1,
            scalability_score=0.0,
            system_reliability=0.95,
            risk_factor=0.1,
            decision_confidence=0.8,
            investor_score=50.0,
            carbon_intensity=0.0,
            latency_p99=20.0,
            contradictions=[],
            failure_modes=[]
        )

    def reset(
        self,
        task_id: str | None = None,
        seed: int | None = None,
        episode_id: str | None = None,
        project_description: str | None = None,
        **_: Any,
    ) -> ProjectState:
        """Standard OpenEnv Reset: Returns initial state observation."""
        if task_id is not None:
            self.task_id = task_id
            self.task_config = self._get_task_config(task_id)
        self.episode_id = episode_id
        self.project_description = project_description
        self._apply_seed(seed)
        self.state = self._init_state()
        return self.state

    def step(
        self,
        action: BuildGenieAction,
        timeout_s: float | None = None,
        **_: Any,
    ) -> Tuple[ProjectState, float, bool, dict[str, Any]]:
        """Standard OpenEnv Step: Returns (observation, reward, done, info)."""
        # 0. Check for repeated actions (Anti-Loop Penalty)
        is_loop = False
        if hasattr(self, '_last_action') and self._last_action == action.action_type:
            is_loop = True
        self._last_action = action.action_type

        # 1. State Decay
        self.state.budget_remaining -= 10000 
        self.state.time_remaining -= 1
        
        # 2. Logic Evaluation
        stage_match = (action.action_type == self.state.current_stage)
        quality = action.quality_score
        
        # 3. Contradiction Engine
        self.state.contradictions = self._detect_contradictions(action)
        
        # 4. Failure Simulation
        failed, mode = self._simulate_failure()
        if failed:
            self.state.failure_modes.append(mode)
            self.state.system_reliability *= 0.85
            
        # 4b. Recovery Strategies Engine
        if self.state.active_anomalies:
            # If agent takes optimization or architecture actions, they can mitigate crises natively
            if action.action_type in [ActionKind.OPTIMIZATION, ActionKind.ARCHITECTURE, ActionKind.STACK]:
                # 50% chance to clear active anomaly per corrective action
                if self._rng.random() > 0.5:
                    cleared = self.state.active_anomalies.pop()
                    self.state.system_reliability = min(1.0, self.state.system_reliability + 0.15)
                    self.state.risk_factor = max(0.0, self.state.risk_factor - 0.10)
        
        # 4c. Crisis Anomaly Generator (Cascading Failures)
        self._trigger_anomalies()

        # 5. Success Logic
        if stage_match and not failed:
            self.state.scalability_score = min(1.0, self.state.scalability_score + 0.20)
            self.state.technical_debt = max(0.0, self.state.technical_debt - 0.05)
            self._advance_stage()
        else:
            self.state.technical_debt = min(1.0, self.state.technical_debt + 0.1)
            
        # 5b. Carbon & Latency Telemetry Modeling
        # Carbon: Base 50g + (Scale impact adjusted by debt)
        self.state.carbon_intensity += 50 + (self.state.scalability_score * (1 + self.state.technical_debt) * 100)
        # Latency: Base 20ms + (Debt penalty) - (Reliability bonus)
        self.state.latency_p99 = 20 + (self.state.technical_debt * 1000) - (self.state.system_reliability * 10)
        self.state.latency_p99 = max(1.0, self.state.latency_p99)

        # 6. Reward & Done
        reward = self._compute_reward(action, stage_match, is_loop)
        done = (self.state.budget_remaining <= 0 or 
                self.state.time_remaining <= 0 or 
                self.state.system_reliability < 0.2 or
                self.state.current_stage == ActionKind.COMPLETE) # End of sequence
        
        # 7. Decision Memory Engine (Persistence Tracking)
        memory_entry = {
            "action": action.action_type.value,
            "why": action.rationale,
            "what": action.summary,
            "impact": f"Reward: {reward:.2f} | Debt: +{0 if stage_match else 10}%"
        }
        self.state.decision_history.append(memory_entry)

        info = {
            "boardroom": self._generate_boardroom(reward).model_dump(mode="json"),
            "stage_match": stage_match,
            "contradictions": self.state.contradictions,
            "anomalies": self.state.active_anomalies,
            "memory_node": memory_entry
        }
        
        return self.state, reward, done, info

    def state(self) -> ProjectState:
        """Returns the current internal state."""
        return self.state

    async def reset_async(
        self,
        seed: int | None = None,
        episode_id: str | None = None,
        **kwargs: Any,
    ) -> ProjectState:
        try:
            return self.reset(seed=seed, episode_id=episode_id, **kwargs)
        except ValueError as exc:
            if HTTPException is None:
                raise
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    async def step_async(
        self,
        action: BuildGenieAction,
        timeout_s: float | None = None,
        **kwargs: Any,
    ) -> Tuple[ProjectState, float, bool, dict[str, Any]]:
        return self.step(action, timeout_s=timeout_s, **kwargs)

    def _detect_contradictions(self, action: BuildGenieAction) -> List[str]:
        """Master-Level CTO Audit: Identifying Billion-Event Scale Mismatches."""
        contradictions = []
        desc = action.rationale.lower()
        constraints = {constraint.lower() for constraint in self.task_config.get("constraints", [])}

        # 1. Scaling Mismatch
        if "sqlite" in desc and self.task_id == "hard":
            contradictions.append("SQLite is a disk-serialized blocker for Billion-Event Scale.")
        if "single node" in desc and self.task_id != "easy":
            contradictions.append("Single-region dependency is a fatal liability for 1M missions.")

        # 2. Protocol/Ingestion Mismatch
        if "batch" in desc and "real-time" in constraints:
            contradictions.append("Batch strategy detected for real-time streaming mission.")
        if "http" in desc and "high_throughput" in self.task_config["constraints"]:
            contradictions.append("REST/HTTP overhead is too high for single-digit ms p99 ingestion.")
            
        # 3. Resiliency Vulnerability
        if "no-cache" in desc and "latency_target" in self.task_config:
             contradictions.append("Bypassing cache for sub-200ms latency targets is inefficient.")
             
        return contradictions

    def _simulate_failure(self) -> Tuple[bool, str]:
        """Stochastic Failure Modeler."""
        if self._rng.random() < (self.state.risk_factor * 0.3):
            modes = ["Scaling Hotspot", "Latency Regression", "DB Race Condition"]
            return True, self._rng.choice(modes)
        return False, ""

    def _trigger_anomalies(self) -> None:
        """Crisis Generator to stress test the simulation with Cascading Failure structures."""
        # Clean obsolete anomalies after step
        if len(self.state.active_anomalies) > 3:
            self.state.active_anomalies = self.state.active_anomalies[-3:]
            
        # Cascading Failure Logic: If risk is highly elevated, trigger a massive collapse
        if self.state.risk_factor > 0.8 and len(self.state.active_anomalies) >= 1:
            if "CASCADING OUTAGE: Multi-Region Collapse" not in self.state.active_anomalies:
                self.state.active_anomalies.append("CASCADING OUTAGE: Multi-Region Collapse")
                self.state.system_reliability *= 0.4
                self.state.scalability_score *= 0.4
                return

        crisis_probability = 0.15 + (self.state.risk_factor * 0.2)
        if self._rng.random() < crisis_probability:
            crises = [
                ("AWS us-east-1 Outage", "system_reliability", 0.7),
                ("Security Breach: DDoS Attack", "risk_factor", 1.5),
                ("Black Friday Traffic Spike (100x)", "scalability_score", 0.6),
                ("Database Deadlock (PostgreSQL)", "system_reliability", 0.85),
                ("Cascading Cache Miss Exception", "scalability_score", 0.5)
            ]
            event, target_attr, multiplier = self._rng.choice(crises)
            if event not in self.state.active_anomalies:
                self.state.active_anomalies.append(event)
            
            # Apply penalty
            if target_attr == "system_reliability":
                self.state.system_reliability *= multiplier
            elif target_attr == "budget_remaining":
                self.state.budget_remaining = int(self.state.budget_remaining * multiplier)
            elif target_attr == "scalability_score":
                self.state.scalability_score *= multiplier

    def _compute_reward(self, action: BuildGenieAction, stage_match: bool, is_loop: bool) -> float:
        """Winner-Level Reward Engine: Strict OpenEnv Weights."""
        quality = action.quality_score
        
        # --- Advanced "Billion-Scale" Reward Heuristics ---
        correctness_score = quality if stage_match else quality * 0.4
        
        # High-Fidelity Heuristics: Check for mission-critical keywords in Hard Task
        high_scale_keywords = ["distributed", "kafka", "redis", "sharding", "partition", "cascading", "failover", "load balance", "microservice"]
        matches = [kw for kw in high_scale_keywords if kw in action.rationale.lower() or any(kw in dec.lower() for dec in action.decisions)]
        
        if self.task_id == "hard":
            # For Billion-Scale, distributed logic is mandatory for high correctness
            if len(matches) >= 3: correctness_score = max(correctness_score, 0.95)
            elif len(matches) >= 1: correctness_score = max(correctness_score, 0.75)
            else: correctness_score = min(correctness_score, 0.4) # Penalize naive architecture for 1M users
        
        # 2. Scalability (0.2) - Progress towards target
        scalability_score = self.state.scalability_score
        
        # 3. Cost Efficiency (0.2) - Budget Burn Rate
        budget_limit = self.task_config["budget"]
        efficiency_score = max(0.0, self.state.budget_remaining / budget_limit)
        
        # 4. Consistency (0.2) - Strategy Alignment
        consistency_score = 1.0
        if hasattr(self, '_reward_history') and len(self._reward_history) > 1:
            if self._reward_history[-1] < self._reward_history[-2]:
                consistency_score = 0.5
        
        # 5. Innovation (0.1) - Decision Diversity/Confidence
        innovation_score = self.state.decision_confidence * (1.0 - self.state.technical_debt)
        
        # Weighted Final Score
        reward = (
            correctness_score * 0.3 +
            scalability_score * 0.2 +
            efficiency_score * 0.2 +
            consistency_score * 0.2 +
            innovation_score * 0.1
        )
        
        # Penalties (Continuous deduction)
        if is_loop: reward -= 0.4 
        if self.state.contradictions: reward -= 0.25
        if self.state.technical_debt > 0.5: reward -= 0.15
        
        final_reward = round(float(max(0.0, min(1.0, reward))), 2)
        
        # Track history for consistency check
        if not hasattr(self, '_reward_history'): self._reward_history = []
        self._reward_history.append(final_reward)
        
        return final_reward



    def _compute_investor_score(self, reward: float) -> float:
        """Risk-Adjusted Investor Return (RAIR) Model."""
        base_roi = (self.state.budget_remaining / self.task_config["budget"]) * 100
        scale_bonus = self.state.scalability_score * 50
        debt_penalty = self.state.technical_debt * 30
        risk_penalty = self.state.risk_factor * 20
        
        score = base_roi + scale_bonus - debt_penalty - risk_penalty
        return round(float(max(0, min(100, score))), 2)

    def _generate_boardroom(self, reward: float) -> BoardroomFeedback:
        """Multi-Role Executive Committee Board Decision."""
        # 1. Investor Verdict (Macro View)
        investor_confidence = "High" if self.state.investor_score > 75 else "Moderate"
        macro_verdict = f"{investor_confidence} Confidence - {self.state.investor_score}% RAIR Index"
        
        # 2. VPE Verdict (Tech Debt & Velocity)
        if self.state.technical_debt > 0.4:
            vpe_verdict = "WARNING: Engineering velocity stalling due to accumulated tech debt."
        elif self.state.system_reliability < 0.8:
            vpe_verdict = "CRITICAL: System reliability falling below SLA requirements."
        else:
            vpe_verdict = "Healthy: Engineering pipeline clear."

        # 3. Product Owner Verdict (Strategic Alignment)
        if self.state.current_stage == ActionKind.FEATURES and reward < 0.6:
            product_verdict = "DISSENT: Feature scope does not address core user pain points."
        elif self.state.budget_remaining < (self.task_config["budget"] * 0.2):
            product_verdict = "CONCERN: Insufficient runway for remaining product milestones."
        else:
            product_verdict = "Aligned: Strategic roadmap intact."

        # 4. Lead Architect Verdict (Pattern Integrity)
        if self.task_id == "hard" and self.state.scalability_score < 0.5:
            arch_verdict = "REJECT: Architecture lacks billion-scale concurrency patterns."
        elif self.state.risk_factor > 0.5:
            arch_verdict = "CAUTION: Pattern fragility detected in distributed flow."
        else:
            arch_verdict = "Approved: Structural integrity verified."
            
        # 5. CFO Verdict (Financial Health)
        if self.state.budget_remaining < (self.task_config["budget"] * 0.1):
            cfo_verdict = "CRITICAL: Immediate budget depletion alert."
        elif self.state.budget_remaining < (self.task_config["budget"] * 0.5):
            cfo_verdict = "WARNING: Burn rate is high, optimize infrastructure costs."
        else:
            cfo_verdict = "Healthy: Strong financial runway."
            
        # 6. CISO Verdict (Security & Compliance)
        if self.state.risk_factor > 0.7:
            ciso_verdict = "REJECT: Unacceptable security vulnerabilities detected."
        else:
            ciso_verdict = "Approved: Security posture meets compliance."
            
        # 7. Weighted Voting & Conflict Resolution
        weights = {"VPE": 0.25, "Product": 0.20, "Architect": 0.30, "CFO": 0.10, "CISO": 0.15}
        votes = {
            "VPE": -1 if "WARNING" in vpe_verdict or "CRITICAL" in vpe_verdict else 1,
            "Product": -1 if "DISSENT" in product_verdict or "CONCERN" in product_verdict else 1,
            "Architect": -1 if "REJECT" in arch_verdict or "CAUTION" in arch_verdict else 1,
            "CFO": -1 if "CRITICAL" in cfo_verdict or "WARNING" in cfo_verdict else 1,
            "CISO": -1 if "REJECT" in ciso_verdict else 1
        }
        
        # Conflict Resolution: If VPE and Product offset, Architect holds veto power
        if votes["VPE"] != votes["Product"] and votes["Architect"] == -1:
            weighted_score = -1.0 # Architect exercises veto
        else:
            weighted_score = sum(weights[role] * votes[role] for role in weights)
            
        # Final Decision Scoring
        if weighted_score < 0:
            aggregated_verdict = f"PIVOT REQUIRED: Board rejects trajectory (Confidence Diff: {weighted_score:.2f})"
        else:
            aggregated_verdict = f"PROCEED: Board alignment secured (Confidence Score: {weighted_score:.2f})"
        
        strengths = ["Resilient scaling"] if self.state.scalability_score > 0.7 else ["Mission focused"]
        risks = ["Legacy debt"] if self.state.technical_debt > 0.5 else ["Resource allocation"]
        
        return BoardroomFeedback(
            verdict=macro_verdict,
            vpe_verdict=vpe_verdict,
            product_verdict=product_verdict,
            architect_verdict=arch_verdict,
            cfo_verdict=cfo_verdict,
            ciso_verdict=ciso_verdict,
            aggregated_verdict=aggregated_verdict,
            strengths=strengths,
            risks=risks,
            trade_offs=["Short-term velocity vs. long-term architectural stability"],
            consequences="Institutional funding will be contingent on scaling milestone success."
        )

    def _advance_stage(self):
        stages = list(ActionKind)
        curr_idx = stages.index(self.state.current_stage)
        if curr_idx < len(stages) - 1:
            self.state.current_stage = stages[curr_idx + 1]

    def _get_task_config(self, task_id: str) -> dict[str, Any]:
        try:
            return TASKS[task_id]
        except KeyError as exc:
            available_tasks = ", ".join(sorted(TASKS))
            raise ValueError(
                f"Unknown task_id '{task_id}'. Available tasks: {available_tasks}."
            ) from exc

    def _apply_seed(self, seed: int | None) -> None:
        if seed is not None:
            self._rng.seed(seed)

    def get_metadata(self) -> EnvironmentMetadata:
        readme_path = Path(__file__).resolve().with_name("README.md")
        readme_content = readme_path.read_text(encoding="utf-8") if readme_path.exists() else None
        return EnvironmentMetadata(
            name="BuildGenie-RL",
            description="OpenEnv-compatible CTO training environment for RL agents.",
            readme_content=readme_content,
            version="2.0.0",
            author="Suvendu Kumar Sahoo",
        )

    def close(self) -> None:
        return None
