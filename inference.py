from __future__ import annotations

import argparse
import json
import os
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from environment import BuildGenieEnvironment
from models import ActionKind, BuildGenieAction, BuildGenieObservation
from tasks import TASKS
from tasks.common import TaskSpec

load_dotenv(".env.local", override=False)
load_dotenv(override=False)

API_BASE_URL = os.getenv("API_BASE_URL", "https://api-inference.huggingface.co/v1/")
MODEL_NAME = os.getenv("MODEL_NAME", "meta-llama/Llama-3-70b-instruct")
HF_TOKEN = os.getenv("HF_TOKEN")


class BuildGenieAgent:
    """Deterministic system-design agent with optional LLM refinement."""

    def __init__(
        self,
        model_name: str = MODEL_NAME,
        strategy_type: str = "balanced",
        use_llm: bool = True,
        timeout_s: float = 6.0,
    ) -> None:
        self.model_name = model_name
        self.strategy_type = strategy_type
        self.action_history: list[str] = []
        self.reward_history: list[float] = []
        self._llm_failures = 0
        self.client: OpenAI | None = None
        if use_llm and HF_TOKEN:
            self.client = OpenAI(
                base_url=API_BASE_URL,
                api_key=HF_TOKEN,
                timeout=timeout_s,
            )

    def _call_llm(self, prompt: str) -> dict[str, Any] | None:
        if self.client is None or self._llm_failures >= 2:
            return None
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            return json.loads(content)
        except Exception:
            self._llm_failures += 1
            return None

    def _stage_payload(self, task: TaskSpec, stage: ActionKind) -> tuple[str, list[str], str]:
        decisions = task.stage_keywords(stage.value)[:3]
        if stage == ActionKind.FEATURES:
            summary = "Lock MVP scope"
            rationale = (
                f"Focus on {', '.join(decisions)} so the team hits the mission outcome "
                "without burning runway on non-critical work."
            )
        elif stage == ActionKind.STACK:
            summary = "Pick execution stack"
            rationale = (
                f"Standardize on {', '.join(decisions)} to maximize delivery speed and "
                "keep the operating model aligned with the task constraints."
            )
        elif stage == ActionKind.ARCHITECTURE:
            summary = "Shape core architecture"
            rationale = (
                f"Use {', '.join(decisions)} to remove bottlenecks before load and failure "
                "modes expose the design."
            )
        elif stage == ActionKind.ROADMAP:
            summary = "Sequence delivery plan"
            rationale = (
                f"Stage the roadmap around {', '.join(decisions)} so execution stays credible "
                "to engineering, product, and the board."
            )
        elif stage == ActionKind.OPTIMIZATION:
            summary = "Harden operating path"
            rationale = (
                f"Prioritize {', '.join(decisions)} to protect latency, reliability, and cost "
                "once the primary architecture is in place."
            )
        else:
            summary = "Complete program"
            rationale = "The environment is ready to conclude the mission."
        return summary, decisions, rationale

    def _quality_score(self, task: TaskSpec, stage: ActionKind) -> float:
        stage_bias = {
            ActionKind.FEATURES: 0.9,
            ActionKind.STACK: 0.92,
            ActionKind.ARCHITECTURE: 0.95,
            ActionKind.ROADMAP: 0.92,
            ActionKind.OPTIMIZATION: 0.94,
            ActionKind.COMPLETE: 0.9,
        }[stage]
        if task.difficulty == "easy":
            return min(0.96, stage_bias)
        return min(0.98, stage_bias + 0.02)

    def _heuristic_action(self, observation: BuildGenieObservation) -> BuildGenieAction:
        state = observation.project_state
        task = TASKS[state.task_id]
        stage = state.current_stage
        summary, decisions, rationale = self._stage_payload(task, stage)
        return BuildGenieAction(
            action_type=stage,
            summary=summary,
            rationale=rationale,
            decisions=decisions,
            quality_score=self._quality_score(task, stage),
        )

    def _refine_with_llm(
        self,
        observation: BuildGenieObservation,
        candidate: BuildGenieAction,
    ) -> BuildGenieAction:
        task = TASKS[observation.project_state.task_id]
        prompt = f"""
You are refining a deterministic system-design action.
Task: {task.title}
Objective: {task.objective}
Current stage: {observation.project_state.current_stage.value}
Candidate summary: {candidate.summary}
Candidate rationale: {candidate.rationale}
Candidate decisions: {candidate.decisions}

Return strict JSON:
{{
  "summary": "max 5 words",
  "rationale": "2 short sentences max",
  "decisions": ["3 or fewer concrete decisions"],
  "quality_score": 0.0
}}

Constraints:
- Keep the same stage.
- Prefer these keywords when relevant: {task.stage_keywords(observation.project_state.current_stage.value)}
- Avoid these anti-patterns: {task.anti_patterns}
"""
        data = self._call_llm(prompt)
        if not data:
            return candidate
        try:
            return BuildGenieAction(
                action_type=candidate.action_type,
                summary=str(data.get("summary", candidate.summary))[:80],
                rationale=str(data.get("rationale", candidate.rationale))[:240],
                decisions=list(data.get("decisions", candidate.decisions))[:3],
                quality_score=float(data.get("quality_score", candidate.quality_score)),
            )
        except Exception:
            return candidate

    def get_action(self, observation: BuildGenieObservation) -> BuildGenieAction:
        candidate = self._heuristic_action(observation)
        if self.client is not None:
            candidate = self._refine_with_llm(observation, candidate)
        return candidate


def run_episode(task_id: str, *, use_llm: bool = True) -> list[float]:
    env = BuildGenieEnvironment(task_id=task_id)
    agent = BuildGenieAgent(use_llm=use_llm)
    observation = env.reset(task_id=task_id)
    rewards: list[float] = []

    print(f"[START] task={task_id} env=buildgenie model={MODEL_NAME}")
    for step in range(1, 16):
        action = agent.get_action(observation)
        observation = env.step(action)
        reward = float(observation.reward or 0.0)
        rewards.append(reward)
        agent.action_history.append(action.action_type.value)
        agent.reward_history.append(reward)
        print(
            f"[STEP] step={step} action={action.action_type.value} "
            f"reward={reward:.2f} done={str(observation.done).lower()} error=null"
        )
        if observation.done:
            break

    success = "true" if rewards and rewards[-1] >= 0.75 and observation.done else "false"
    reward_str = ",".join(f"{reward:.2f}" for reward in rewards)
    print(f"[END] success={success} steps={len(rewards)} rewards={reward_str}")
    return rewards


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", default="hard", choices=tuple(TASKS))
    parser.add_argument("--disable-llm", action="store_true")
    args = parser.parse_args()
    run_episode(args.task, use_llm=not args.disable_llm)


if __name__ == "__main__":
    main()
