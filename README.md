# BuildGenie-RL

BuildGenie-RL is an OpenEnv-compatible simulation for evaluating agents on system design, delivery planning, and CTO-style tradeoffs. The environment models budget, reliability, latency, technical debt, investor confidence, and boardroom feedback across five tasks that range from lean MVP execution to sovereign cloud expansion.

## Task Suite

- `easy`: collaborative todo MVP with strict cost discipline
- `medium`: rapid response alerting with real-time operational constraints
- `hard`: billion-scale event ingestion with distributed systems requirements
- `strategic`: post-quantum migration of a financial ledger
- `sovereign`: regulated global expansion with data residency constraints

## Inference Logging Format

`inference.py` emits the required structured stdout format:

```text
[START] task=hard env=buildgenie model=meta-llama/Llama-3-70b-instruct
[STEP] step=1 action=features reward=0.82 done=false error=null
[STEP] step=2 action=stack reward=0.86 done=false error=null
[STEP] step=3 action=architecture reward=0.91 done=false error=null
[STEP] step=4 action=roadmap reward=0.90 done=false error=null
[STEP] step=5 action=optimization reward=0.94 done=true error=null
[END] success=true steps=5 rewards=0.82,0.86,0.91,0.90,0.94
```

## Required Environment Variables

- `API_BASE_URL`: base URL for the OpenAI-compatible inference endpoint
- `MODEL_NAME`: model identifier used by `inference.py`
- `HF_TOKEN`: API token used by the OpenAI client

Use `.env.example` as a template for local development. Local secrets should live in `.env.local` or real environment variables, not in tracked files.

## Local Setup

```bash
uv sync --extra dev
cp .env.example .env.local
```

## Validation

```bash
openenv validate
python validate.py --tasks easy medium hard strategic sovereign
python baseline_heuristic.py
pytest -q
```

## Running the Server

```bash
uv run server
```

The HTTP server exposes the standard OpenEnv simulation endpoints:

- `POST /reset`
- `POST /step`
- `GET /state`
- `GET /schema`
- `GET /metadata`
- `GET /health`
- `POST /mcp`

## Docker

```bash
docker build -t buildgenie-rl .
docker run -e HF_TOKEN=... -e API_BASE_URL=... -e MODEL_NAME=... -p 8013:8013 buildgenie-rl
```

## Project Notes

- The environment uses typed Pydantic models for actions, observations, and state.
- `inference.py` supports all declared tasks and falls back to deterministic heuristics if LLM calls fail.
- The benchmark scripts are reproducible and run comfortably within the hackathon resource limits.
