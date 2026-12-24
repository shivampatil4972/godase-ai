## Summary

Describe the purpose of this Pull Request and link any related issue or audit item.

## Scope of Changes

- [ ] Backend (`apps/api`)
- [ ] Customer Chat Widget (`apps/widget`)
- [ ] Admin Dashboard (`apps/admin`)
- [ ] Knowledge Base / Evaluation (`knowledge_base/`, `tests/evaluations/`)
- [ ] Infrastructure / Docs (`infrastructure/`, `docs/`, `README.md`)

## Verification Checklist

- [ ] `ruff check apps/api/app` passes cleanly
- [ ] `pytest tests/unit tests/integration tests/security tests/evaluations -v` passes
- [ ] `npm --workspace=@godase-ai/widget run test` & `build` pass
- [ ] `npm --workspace=@godase-ai/admin run lint` & `build` pass
- [ ] No secrets, `.env` values, or private customer data are committed
- [ ] Documentation reflects the updated implementation accurately
