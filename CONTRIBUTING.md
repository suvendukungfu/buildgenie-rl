# Contributing to BuildGenie-RL

First off, thank you for considering contributing to BuildGenie-RL! It's people like you that make it a world-class environment for AI Systems Architecture.

## 📜 Code of Conduct
By participating in this project, you agree to abide by our standards of professional conduct and excellence.

## 🚀 Getting Started
1. Fork the repository.
2. Install development dependencies:
   ```bash
   pip install -r requirement.txt
   pip install pytest pytest-asyncio
   ```
3. Run the verification suite to ensure baseline stability:
   ```bash
   python3 validate.py --tasks easy
   ```

## 🛠️ Development Standards

### Conventional Commits
We follow the [Conventional Commits](https://www.conventionalcommits.org/) specification for all messages:
- `feat:` for new environment features or tasks.
- `fix:` for bug fixes in logic or UI.
- `docs:` for documentation updates.
- `perf:` for simulation or frontend performance improvements.

### Code Style
- Use Pydantic models for all state and action definitions.
- Ensure all new tasks are registered in `tasks/__init__.py`.
- Maintain OpenEnv compliance in all `environment.py` modifications.

## 🧪 Testing
All Pull Requests must pass the automated validation suite:
```bash
pytest tests/
python3 validate.py --tasks easy medium hard
```

## 📫 Questions?
Open an issue or reach out to the lead maintainer. We aim for a "Senior-Level" responsiveness!
