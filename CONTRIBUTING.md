# Contributing to GODASE AI

Thank you for contributing to GODASE AI (Intelligent Business Assistant for Godase Consultancy Services).

## Engineering Standards

1. **Preserve Security & Privacy Boundaries:** Never commit `.env`, API keys (`GEMINI_API_KEY`, `OPENAI_API_KEY`), JWT secrets, or real customer PII. Keep security enforcement in Python backend code—never solely in LLM prompts.
2. **Never Fabricate Company Facts:** Verified business claims must originate from `knowledge_base/` or `docs/GCS_BUSINESS_RESEARCH.md`. Unverified business details must stay marked as requiring company confirmation.
3. **Branch Workflow:** Create feature/improvement branches from `main`. Do not force-push or push unreviewed commits directly to `main`.
4. **Tests Required:** Run backend (`ruff`, `pytest`), widget (`vitest run`, `vite build`), and admin (`tsc --noEmit`, `next build`) before opening a Pull Request.

## Local Setup Summary

See [README.md](./README.md) and [docs/DEPLOYMENT.md](./docs/DEPLOYMENT.md) for environment setup, dependencies, and Docker Compose instructions.
