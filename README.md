# BuildGenie-RL: The AI Systems Architect Simulator
![License](https://img.shields.io/badge/license-MIT-blue.svg) ![Version](https://img.shields.io/badge/version-2.1.0-green.svg) ![CI](https://img.shields.io/badge/ci-passing-brightgreen.svg)

> **"Traditional AI can write functions. BuildGenie-RL trains AI to architect, survive, and globally scale entire systems."**

---

### 🔥 Problem
**AI can code, but cannot design systems.**
Current LLMs excel at localized code generation but fail at long-term systemic strategy. They struggle to manage technical debt vs. velocity, ignore financial runway constraints, and crumble under cascading infrastructure failures.

### 🔥 Solution
**BuildGenie-RL: A Reinforcement Learning Environment for High-Stakes CTO Strategy.**
Inspired by real-world engineering leadership, BuildGenie-RL is an OpenEnv-compliant simulator that forces agents to make high-level architectural decisions, defend them to a "Boardroom" of conflicting personas, and recover from stochastic, multi-region outages.

### 🔥 Features
- **Multi-Dimensional Modeling**: Agents are graded on **ESG Sustainability (Carbon Footprint)** and **System Performance (P99 Latency)**.
- **5-Tier Task Suite**: From MVP development to **Post-Quantum Security Migrations** and **Global Data Sovereignty**.
- **Boardroom Governance**: A 5-member committee with weighted voting and Lead Architect veto powers.
- **Dynamic Topology Evolution**: Live-rendering of architectural topology as the agent scales the system.
- **Senior Executive Dashboard**: High-fidelity mission control (100vh) with glassmorphism UI.

### 🔥 Demo Logs
The following exemplifies the strict inference format required for hackathon evaluation:

```text
[START] task=hard env=buildgenie model=llama-3-70b
[STEP] step=1 action=define_features reward=0.65 done=false error=null
[STEP] step=2 action=choose_stack reward=0.72 done=false error=null
[STEP] step=3 action=design_architecture reward=0.78 done=false error=null
[STEP] step=4 action=optimize_performance reward=0.85 done=false error=null
[STEP] step=5 action=handle_failure reward=0.92 done=true error=null
[END] success=true steps=5 rewards=0.65,0.72,0.78,0.85,0.92
```

---

## 🛠️ Execution Pipeline

### 1. Installation
```bash
pip install -r requirement.txt
export HF_TOKEN="your_token"
```

### 2. Validation & Baseline
```bash
# Run benchmark against complete 5-task ecosystem
python3 validate.py --tasks easy medium hard strategic sovereign

# Reproduce Golden Baseline traces
python3 baseline_heuristic.py
```

### 3. Launch the Executive Dashboard
```bash
python3 -m server.app
# Open http://127.0.0.1:8012
```

### 4. Portable Demo Suite
- **Chrome Extension**: Located in `extension/`. Load via `chrome://extensions`.
- **Web Widget**: Located in `widget/`. View `widget/demo.html`.

---

## 📚 Developer Resources
- **[Integration Guide](INTEGRATION.md)**: How to embed the architect in your own website.
- **[Contributing](CONTRIBUTING.md)**: Join the BuildGenie developer community.
- **[Technical Walkthrough](FINAL_WALKTHROUGH.md)**: Deep dive into the simulation logic.

---

## 🏗️ OpenEnv Compliance
- `reset()`: Returns initial `ProjectState` observation.
- `step(action)`: Returns `(observation, reward, done, info)`.
- `state()`: Returns current internal environment state.

*Built for the Meta AI Systems Hackathon 2024.*
