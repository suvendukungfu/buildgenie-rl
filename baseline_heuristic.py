import os
import json
import logging
from environment import BuildGenieEnvironment
from models import BuildGenieAction, ActionKind

# Configure logging for reproducibility
logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("baseline")

def run_baseline(task_id="hard"):
    env = BuildGenieEnvironment(task_id=task_id, seed=42)
    state = env.reset()
    
    total_reward = 0
    steps = 0
    
    logger.info(f"[START] task={task_id} env=buildgenie model=heuristic-baseline-v1")
    
    done = False
    while not done:
        # Heuristic Strategy: Select High-Quality Architectural Actions
        action = BuildGenieAction(
            action_type=state.current_stage,
            summary=f"Baseline step for {state.current_stage}",
            rationale="Implementing distributed, high-availability architecture with Kafka and Redis for global scale.",
            decisions=["Multi-region replication", "Automated failover", "Carbon-optimized compute"],
            quality_score=0.9
        )
        
        state, reward, done, info = env.step(action)
        total_reward += reward
        steps += 1
        
        logger.info(f"[STEP] step={steps} action={action.action_type} reward={reward} done={done} error=null")
        
        if steps >= 15:
            break
            
    success = 1 if total_reward > 10.0 else 0
    logger.info(f"[END] success={success} steps={steps} rewards={total_reward:.2f}")
    
    return {
        "task_id": task_id,
        "total_reward": total_reward,
        "steps": steps,
        "success": success
    }

if __name__ == "__main__":
    tasks = ["easy", "medium", "hard", "strategic", "sovereign"]
    overall_results = []
    
    print("\n--- RUNNING REPRODUCIBILITY BASELINE ---")
    for t in tasks:
        res = run_baseline(t)
        overall_results.append(res)
        
    with open("baseline_results.json", "w") as f:
        json.dump(overall_results, f, indent=2)
        
    print("\n[SUCCESS] Baseline traces generated and saved to baseline_results.json")
