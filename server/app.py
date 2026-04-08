from __future__ import annotations

import os
from typing import Any

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from models import ProjectState

from environment import (
    BuildGenieAction,
    BuildGenieEnvironment,
)

from inference import BuildGenieAgent

app = FastAPI(title="BuildGenie-RL", version="2.0.0")

# Add CORS middleware to allow the frontend to talk to the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

env = BuildGenieEnvironment()
agent = BuildGenieAgent()


class ResetPayload(BaseModel):
    task_id: str = "hard"
    seed: int | None = None
    episode_id: str | None = None
    project_description: str | None = None


class StepPayload(BaseModel):
    action: BuildGenieAction


def _format_reset_response() -> dict[str, Any]:
    return {
        "state": env.state.model_dump(mode="json"),
    }


def _reset_environment(
    *,
    task_id: str = "hard",
    seed: int | None = None,
    episode_id: str | None = None,
    project_description: str | None = None,
) -> dict[str, Any]:
    try:
        state = env.reset(
            task_id=task_id,
            seed=seed,
            episode_id=episode_id,
            project_description=project_description,
        )
        # Reset agent history too
        agent.action_history = []
        agent.reward_history = []
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return {
        "observation": state.model_dump(mode="json"),
        "reward": 0.0,
        "done": False,
        **_format_reset_response(),
    }

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.get("/metadata")
def metadata() -> dict[str, Any]:
    return env.get_metadata().model_dump(mode="json")


@app.get("/reset")
def reset_get(
    task_id: str = "hard",
    seed: int | None = None,
    episode_id: str | None = None,
    project_description: str | None = None,
) -> dict[str, Any]:
    """Helper GET endpoint for easy resetting."""
    return _reset_environment(
        task_id=task_id,
        seed=seed,
        episode_id=episode_id,
        project_description=project_description,
    )


@app.post("/reset")
def reset_post(payload: ResetPayload) -> dict[str, Any]:
    return _reset_environment(
        task_id=payload.task_id,
        seed=payload.seed,
        episode_id=payload.episode_id,
        project_description=payload.project_description,
    )

@app.get("/recommend")
def recommend() -> dict[str, Any]:
    """Uses the RL agent to find the next best action."""
    from types import SimpleNamespace

    # The agent only reads obs.project_state and self.reward_history,
    # so a lightweight wrapper is sufficient (avoids StepObservation
    # validation requiring a full BoardroomFeedback object).
    obs = SimpleNamespace(project_state=env.state)

    action = agent.get_action(obs)
    return {
        "recommendation": action.model_dump(mode="json"),
        "rationale": "Agent analyzed current context, risk, and ROI history."
    }

def _generate_dynamic_explainability(action_id: str, state: ProjectState) -> dict[str, str]:
    """Generates dynamic rationale depending on the actual environment variables."""
    # Base dictionary
    exp = {
        'features': {
            "why": "Foundation requirement to align product scope with business goals.",
            "improves": "Clear MVP, reduces scope creep.",
            "risks": "Initial time investment without technical progress."
        },
        'stack': {
            "why": "Need underlying technologies capable of serving future scale.",
            "improves": "Developer velocity and long-term viability.",
            "risks": "Vendor lock-in and potential licensing costs."
        },
        'architecture': {
            "why": "Designing scale-out strategy before heavy traffic hits.",
            "improves": "Scalability score and structural integrity.",
            "risks": "Complex architecture increases maintenance overhead."
        },
        'roadmap': {
            "why": "Setting engineering timelines and delivery milestones.",
            "improves": "Investor Confidence (RAIR score).",
            "risks": "Aggressive timelines introduce technical debt."
        },
        'optimization': {
            "why": "Hardening system against stocastic failure modelers for Billion-Scale load.",
            "improves": "Massive drop in latency, high reliability.",
            "risks": "Heavy budget burn and time consumption."
        },
        'complete': {
            "why": "Mission objectives reached. System handed over to production ops.",
            "improves": "Final ROI and system stability.",
            "risks": "Post-handover maintenance overhead."
        }
    }.get(action_id, {
        "why": f"Action {action_id} executed.",
        "improves": "Environmental parameters.",
        "risks": "Uncalculated execution."
    })
    
    # Overwrite based on state dynamics (The "Pro" Intelligence)
    if state.budget_remaining < 300000:
        exp["risks"] += " WARNING: Budget is bleeding critically. Insolvency is near!"
    if state.technical_debt > 0.4:
        exp["why"] = f"[DEBT AVOIDANCE] {exp['why']}"
    if state.system_reliability < 0.6:
        exp["improves"] = f"CRITICAL RECOVERY: {exp['improves']}"
        
    return exp


@app.post("/step")
def step(payload: StepPayload) -> dict[str, Any]:
    state, reward, done, info = env.step(payload.action)
    explainability = _generate_dynamic_explainability(payload.action.action_type.value, state)
    
    # Track history for agent
    agent.action_history.append(payload.action.action_type.value)
    agent.reward_history.append(reward)
    
    return {
        "observation": state.model_dump(mode="json"),
        "reward": reward,
        "done": done,
        "state": state.model_dump(mode="json"),
        "explainability": explainability,
        "info": info
    }


@app.get("/state")
def get_state() -> dict[str, Any]:
    return {
        "state": env.state.model_dump(mode="json"),
    }

@app.get("/", response_class=HTMLResponse)
def serve_frontend() -> str:
    """Natively serve the React/HTML interface without needing a separate server."""
    file_path = Path(__file__).parent.parent / "frontend.html"
    try:
        return file_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="frontend.html not found in project root")


def main() -> None:
    import uvicorn

    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8012"))
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    main()
