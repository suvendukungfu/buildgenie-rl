from __future__ import annotations

import json
import logging

from environment import BuildGenieEnvironment
from inference import BuildGenieAgent
from tasks import TASKS

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("baseline")


def run_baseline(task_id: str = "hard") -> dict[str, object]:
    env = BuildGenieEnvironment(task_id=task_id, seed=42)
    agent = BuildGenieAgent(use_llm=False)
    observation = env.reset(task_id=task_id, seed=42)

    rewards: list[float] = []
    logger.info(f"[START] task={task_id} env=buildgenie model=heuristic-baseline-v2")

    for step in range(1, 16):
        action = agent.get_action(observation)
        observation = env.step(action)
        reward = float(observation.reward or 0.0)
        rewards.append(reward)
        logger.info(
            f"[STEP] step={step} action={action.action_type.value} "
            f"reward={reward:.2f} done={str(observation.done).lower()} error=null"
        )
        if observation.done:
            break

    success = int(bool(rewards and rewards[-1] >= 0.75 and observation.done))
    reward_str = ",".join(f"{reward:.2f}" for reward in rewards)
    logger.info(f"[END] success={'true' if success else 'false'} steps={len(rewards)} rewards={reward_str}")

    return {
        "task_id": task_id,
        "avg_reward": round(sum(rewards) / len(rewards), 3) if rewards else 0.0,
        "final_reward": round(rewards[-1], 3) if rewards else 0.0,
        "steps": len(rewards),
        "success": success,
    }


if __name__ == "__main__":
    overall_results = [run_baseline(task_id) for task_id in TASKS]
    with open("baseline_results.json", "w", encoding="utf-8") as handle:
        json.dump(overall_results, handle, indent=2)
    print("\n[SUCCESS] Baseline traces generated and saved to baseline_results.json")
