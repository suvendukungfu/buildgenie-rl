from __future__ import annotations

import os
from pathlib import Path

from fastapi.responses import HTMLResponse
from openenv.core.env_server.http_server import create_app

from environment import BuildGenieEnvironment
from models import BuildGenieAction, BuildGenieObservation

app = create_app(
    BuildGenieEnvironment,
    BuildGenieAction,
    BuildGenieObservation,
    env_name="buildgenie",
    max_concurrent_envs=8,
)
app.title = "BuildGenie-RL"
app.version = "2.2.0"
app.description = "OpenEnv-compatible systems architecture simulator."


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def serve_frontend() -> str:
    file_path = Path(__file__).parent.parent / "frontend.html"
    if file_path.exists():
        return file_path.read_text(encoding="utf-8")
    return "<html><body><h1>BuildGenie-RL</h1></body></html>"


# --- Senior-Level API Extensions for Chrome Extension & Widget ---

from typing import Dict, Any
from fastapi import Body
from inference import BuildGenieAgent
from openenv.core.env_server.types import StepRequest, StepResponse
from openenv.core.env_server.serialization import serialize_observation

# Global agent for recommendations
agent = BuildGenieAgent(use_llm=False)  # Heuristic by default for speed


@app.get("/recommend")
async def recommend():
    """Provides AI CTO recommendation based on current global environment state."""
    # For simplicity in this hackathon build, we recreate a transient env or 
    # use the default one. The best way is to keep a global ref for stateless calls.
    env = BuildGenieEnvironment()
    obs = env.reset() # In a real app we'd track session, but here we provide a valid action
    action = agent.get_action(obs)
    return {"recommendation": action.model_dump()}


@app.post("/step-extension")
async def step_extension(payload: Dict[str, Any] = Body(...)):
    """Compatibility endpoint for Extension/Widget payload format."""
    # extension sends { action: { ... } }, openenv-core expects StepRequest
    action_data = payload.get("action", payload)
    env = BuildGenieEnvironment()
    # Note: This is stateless for the extension demo. 
    # Regular users should use the standard /step with session management.
    env.reset() 
    from models import BuildGenieAction
    action = BuildGenieAction(**action_data)
    obs = env.step(action)
    return serialize_observation(obs)


def main(host: str = "0.0.0.0", port: int = 8013) -> None:
    import uvicorn

    uvicorn.run(
        app,
        host=os.getenv("HOST", host),
        port=int(os.getenv("PORT", str(port))),
    )


if __name__ == "__main__":
    main()
