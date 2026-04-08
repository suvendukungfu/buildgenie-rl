from __future__ import annotations

import argparse
from typing import Any

from environment import BuildGenieEnvironment
from inference import BuildGenieAgent
from tasks import TASKS


def run_benchmark(task_id: str) -> dict[str, Any]:
    env = BuildGenieEnvironment(task_id=task_id, seed=7)
    agent = BuildGenieAgent(use_llm=False)
    observation = env.reset(task_id=task_id, seed=7)

    rewards: list[float] = []
    print(f"[START] task={task_id} env=buildgenie model=heuristic-validator")

    for step in range(1, 16):
        action = agent.get_action(observation)
        observation = env.step(action)
        reward = float(observation.reward or 0.0)
        rewards.append(reward)
        print(
            f"[STEP] step={step} action={action.action_type.value} "
            f"reward={reward:.2f} done={str(observation.done).lower()} error=null"
        )
        if observation.done:
            break

    avg_reward = sum(rewards) / len(rewards) if rewards else 0.0
    success = rewards and rewards[-1] >= 0.75 and observation.done
    reward_str = ",".join(f"{reward:.2f}" for reward in rewards)
    print(f"[END] success={'true' if success else 'false'} steps={len(rewards)} rewards={reward_str}")

    state = observation.project_state
    return {
        "task_id": task_id,
        "avg_reward": avg_reward,
        "final_reward": rewards[-1] if rewards else 0.0,
        "final_investor_score": state.investor_score,
        "steps": len(rewards),
        "success": bool(success),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="BuildGenie-RL submission validator")
    parser.add_argument("--tasks", nargs="+", default=list(TASKS), help="Tasks to benchmark")
    args = parser.parse_args()

    results = [run_benchmark(task_id) for task_id in args.tasks]

    print("\nFINAL SCORECARD")
    print(f"{'Task':<10} | {'Avg Reward':<10} | {'Final Reward':<12} | {'ROI %':<10} | {'Outcome':<10}")
    print("-" * 68)
    for result in results:
        outcome = "WINNER" if result["success"] else "FAIL"
        print(
            f"{result['task_id']:<10} | {result['avg_reward']:<10.2f} | "
            f"{result['final_reward']:<12.2f} | {result['final_investor_score']:<10.2f} | {outcome:<10}"
        )


if __name__ == "__main__":
    main()
