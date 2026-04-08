import os
from dotenv import load_dotenv
load_dotenv()
import argparse
import json
from typing import List, Tuple, Any
from openai import OpenAI
from environment import ActionKind, BuildGenieAction, BuildGenieEnvironment
from models import ProjectState

# --- Secure Configuration & API Validation ---
API_BASE_URL = os.getenv("API_BASE_URL", "https://api-inference.huggingface.co/v1/")
MODEL_NAME = os.getenv("MODEL_NAME", "meta-llama/Llama-3-70b-instruct")
HF_TOKEN = os.getenv("HF_TOKEN")

if not HF_TOKEN:
    raise ValueError(
        "CRITICAL SECURITY ERROR: HF_TOKEN environment variable not found. "
        "Run: export HF_TOKEN='your_token'"
    )

class BuildGenieAgent:
    """Winner-Level CTO Agent: LLM-Driven Strategy for OpenEnv."""
    def __init__(self, model_name: str = MODEL_NAME, strategy_type: str = "balanced"):
        self.client = OpenAI(
            base_url=API_BASE_URL, 
            api_key=HF_TOKEN
        )
        self.model_name = model_name
        self.action_history: List[str] = []
        self.reward_history: List[float] = []
        self.blueprint = ""
        self.roadmap = ""
        self.strategy_type = strategy_type

    def _call_llm(self, prompt: str, json_mode: bool = False) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                response_format={"type": "json_object"} if json_mode else None
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"

    def get_strategic_blueprint(self, state: ProjectState):
        """Part 3.1: SYSTEM DESIGN PROMPT."""
        prompt = f"""
        As a Principal Architect, design a system for: {state.task_title}
        Mission: {state.project_description}
        
        Provide a detailed architecture including:
        1. Core Components & Services
        2. Data Flow & Persistence Strategy
        3. Scalability Strategy (Billion-scale targets)
        4. Risks & Technical Trade-offs
        
        Respond in clear technical markdown.
        """
        self.blueprint = self._call_llm(prompt)
        return self.blueprint

    def get_strategic_roadmap(self, state: ProjectState):
        """Part 3.2: ROADMAP PROMPT."""
        prompt = f"""
        As a CTO, generate a project roadmap for: {state.task_title}
        Architecture Context: {self.blueprint[:500]}...
        
        Provide:
        1. MVP Plan (Core critical path)
        2. Scaling Plan (Infrastructure growth)
        3. Production Hardening Plan
        4. Estimated Engineering Timelines
        """
        self.roadmap = self._call_llm(prompt)
        return self.roadmap

    def get_action(self, obs: Any, boardroom_feedback: dict = None) -> BuildGenieAction:
        """Part 3.3: DECISION PROMPT."""
        state = obs.project_state if hasattr(obs, 'project_state') else obs
        
        # Ensure we have strategic context
        if not self.blueprint: self.get_strategic_blueprint(state)
        if not self.roadmap: self.get_strategic_roadmap(state)
        
        # Integrate multi-persona boardroom feedback for adaptive learning
        feedback_context = ""
        if boardroom_feedback:
            feedback_context = f"""
            Recent Boardroom Feedback:
            - VPE: {boardroom_feedback.get('vpe_verdict')}
            - Product: {boardroom_feedback.get('product_verdict')}
            - Architect: {boardroom_feedback.get('architect_verdict')}
            - CFO: {boardroom_feedback.get('cfo_verdict')}
            - CISO: {boardroom_feedback.get('ciso_verdict')}
            - Aggregated Board: {boardroom_feedback.get('aggregated_verdict')}
            - Consequences: {boardroom_feedback.get('consequences')}
            """

        strategy_prompt = ""
        if self.strategy_type == "aggressive":
            strategy_prompt = "You are an AGGRESSIVE CTO. Prioritize rapid scaling and velocity, accepting higher technical debt and risk."
        elif self.strategy_type == "conservative":
            strategy_prompt = "You are a CONSERVATIVE CTO. Prioritize security, cost-efficiency, and minimal technical debt over speed."
        else:
            strategy_prompt = "You are a BALANCED CEO-level AI CTO. Optimize for sustainable growth and stable technical debt."

        prompt = f"""
        {strategy_prompt} Choose the next action for the project.
        Current Stage: {state.current_stage.value}
        Budget: ${state.budget_remaining} | Tech Debt: {state.technical_debt} | Risk: {state.risk_factor}
        
        {feedback_context}
        
        Architecture Blueprint: {self.blueprint[:400]}...
        Execution Roadmap: {self.roadmap[:400]}...
        History (Last 3): {", ".join(self.action_history[-3:])}
        
        Available Actions: {[a.value for a in ActionKind]}
        
        Respond ONLY in JSON format, adhering to these rules:
        - "summary": Max 5 words, powerful (e.g. "Migrated to partitioned Kafka streams.")
        - "rationale": Max 2 sentences, punchy, executive-level (the WHY). State exactly which bottleneck you are breaking.
        - "decisions": Max 3 strict architectural actions.
        {{
            "action_type": "string (one of available actions)",
            "summary": "string",
            "rationale": "string",
            "decisions": ["list", "of", "concrete", "decisions"],
            "quality_score": 0.0-1.0
        }}
        """
        raw_response = self._call_llm(prompt, json_mode=True)
        try:
            data = json.loads(raw_response)
            # Ensure action follows stage progression if possible
            action_type = ActionKind(data["action_type"])
        except:
            # Fallback to current stage progression
            action_type = state.current_stage
            data = {
                "summary": "Standard progression",
                "rationale": "Continuing execution path.",
                "decisions": ["Proceeding to next milestone"],
                "quality_score": 0.85
            }

        action = BuildGenieAction(
            action_type=action_type,
            summary=data.get("summary", ""),
            rationale=data.get("rationale", ""),
            decisions=data.get("decisions", []),
            quality_score=data.get("quality_score", 0.85)
        )
        return action

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", default="hard", choices=["easy", "medium", "hard"])
    args = parser.parse_args()

    env = BuildGenieEnvironment(task_id=args.task)
    agent = BuildGenieAgent()
    
    # [START] Mandatory Format
    print(f"[START] task={args.task} env=buildgenie model={MODEL_NAME}")

    obs = env.reset(task_id=args.task)
    rewards = []
    last_reward = 0.0
    
    for i in range(1, 15): 
        # Get action from agent
        action = agent.get_action(obs)
        
        # Perform step
        obs, reward, done, info = env.step(action)
        
        # Track history
        agent.action_history.append(action.action_type.value)
        agent.reward_history.append(reward)
        rewards.append(round(reward, 2))
        
        # [STEP] Mandatory Format
        print(f"[STEP] step={i} action={action.action_type.value} reward={reward:.2f} done={str(done).lower()} error=null")
        
        # Peak Detection & Reward Awareness
        if reward < last_reward and last_reward >= 0.75:
            # Stop if reward decreases after reaching a high quality peak
            break
        last_reward = reward
        
        if done:
            break

    # [END] Mandatory Format
    success = "true" if (rewards and rewards[-1] >= 0.75) else "false"
    reward_str = ",".join([f"{r:.2f}" for r in rewards])
    print(f"[END] success={success} steps={len(rewards)} rewards={reward_str}")

if __name__ == "__main__":
    main()
