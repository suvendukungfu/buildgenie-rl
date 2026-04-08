import argparse
import json
import os
import sys
from typing import Dict, Any

from environment import BuildGenieEnvironment
from inference import BuildGenieAgent

def run_benchmark(task_id: str) -> Dict[str, Any]:
    env = BuildGenieEnvironment(task_id=task_id)
    agent = BuildGenieAgent()
    
    # [START] Mandatory Format
    print(f"[START] task={task_id} env=buildgenie model=llama-3")
    
    obs = env.reset(task_id=task_id)
    steps = 0
    done = False
    last_feedback = None
    rewards = []
    
    while not done and steps < 15:
        steps += 1
        action = agent.get_action(obs, boardroom_feedback=last_feedback)
        obs, reward, done, info = env.step(action)
        last_feedback = info.get("boardroom")
        rewards.append(reward)
        
        # [STEP] Mandatory Format
        print(f"[STEP] step={steps} action={action.action_type.value} reward={reward:.2f} done={str(done).lower()} error=null")

    # [END] Mandatory Format
    avg_reward = sum(rewards) / len(rewards) if rewards else 0.0
    success = "true" if avg_reward >= 0.7 else "false"
    reward_str = ",".join([f"{r:.2f}" for r in rewards])
    print(f"[END] success={success} steps={len(rewards)} rewards={reward_str}")
    
    return {
        "task_id": task_id,
        "avg_reward": avg_reward,
        "final_investor_score": obs.investor_score,
        "steps": steps,
        "success": success == "true"
    }

def main():
    parser = argparse.ArgumentParser(description="BuildGenie-RL Benchmarking Tool")
    parser.add_argument("--tasks", nargs="+", default=["easy", "medium", "hard", "strategic", "sovereign"], help="Tasks to benchmark")
    args = parser.parse_args()
    
    results = []
    for task in args.tasks:
        try:
            results.append(run_benchmark(task))
        except Exception as e:
            print(f"Error benchmarking {task}: {e}")
            
    print("\nFINAL SCORECARD")
    print(f"{'Task':<10} | {'Avg Reward':<10} | {'ROI %':<10} | {'Outcome':<10}")
    print("-" * 50)
    for res in results:
        outcome = "WINNER" if res["success"] else "FAIL"
        print(f"{res['task_id']:<10} | {res['avg_reward']:<10.2f} | {res['final_investor_score']:<10.2f} | {outcome:<10}")

if __name__ == "__main__":
    main()
