import os
import time
from typing import Dict, List
from environment import BuildGenieEnvironment
from inference import BuildGenieAgent

def run_strategy_benchmark(strategy: str, task_id: str = "hard") -> dict:
    """Runs a full simulation for a specific agent strategy profile."""
    print(f"\n--- Booting Agent Strategy: {strategy.upper()} ---")
    env = BuildGenieEnvironment(task_id=task_id)
    agent = BuildGenieAgent(strategy_type=strategy)
    
    obs = env.reset(task_id=task_id)
    done = False
    step_count = 0
    total_reward = 0.0
    
    start_time = time.time()
    
    info = {}
    while not done and step_count < 20: 
        step_count += 1
        boardroom = info.get("boardroom")
        action = agent.get_action(obs, boardroom_feedback=boardroom)
        obs, reward, done, info = env.step(action)
        total_reward += reward
        print(f"[{strategy.upper()} | Step {step_count}] Action: {action.action_type.value} | Reward: {reward:.2f} | Tech Debt: {obs.technical_debt}")

    elapsed = time.time() - start_time
    avg_reward = total_reward / max(1, step_count)
    investor_score = obs.investor_score
    
    return {
        "strategy": strategy,
        "avg_reward": round(avg_reward, 2),
        "investor_score": round(investor_score, 2),
        "final_tech_debt": round(obs.technical_debt, 2),
        "steps": step_count,
        "time": round(elapsed, 2)
    }

if __name__ == "__main__":
    print("====================================")
    print("BuildGenie-RL Multi-Agent Arena")
    print("====================================")
    
    task_focus = "hard"
    strategies = ["aggressive", "conservative", "balanced"]
    results = []
    
    for st in strategies:
        res = run_strategy_benchmark(st, task_id=task_focus)
        results.append(res)
        
    print("\n\n============================================================")
    print("🏆 STRATEGY COMPARISON SCORECARD")
    print("============================================================")
    print(f"{'Strategy':<15} | {'Avg Reward':<12} | {'Investor Score':<15} | {'Tech Debt':<10}")
    print("-" * 60)
    for r in results:
        print(f"{r['strategy'].capitalize():<15} | {r['avg_reward']:<12.2f} | {r['investor_score']:<15.2f} | {r['final_tech_debt']:<10.2f}")
    print("============================================================")
    print("Evaluation Complete.")
