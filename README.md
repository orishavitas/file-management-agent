# file-management-agent + Helm Dashboard

Two coexisting systems in one repo:

1. **Python file-management agent** — sorts files into Dropbox product-line folders, validates folder structure against SOP rules, and syncs Gmail/Drive/Monday signals into a local learning store.
2. **Helm dashboard** — Next.js developer command center for project status, active sprints, task queues, todos, GitHub PRs, and Vercel deploy state.

---

## Python Agent

### Repo Map
- `src/` — classifier, watcher, reviewer, mover, learning, queue, auditor, Gmail, reporter modules
- `agent.py` — CLI entry point (`watch`, `review`, `audit`, `sync`, `learn`, `corrections`)
- `config/filing-rules.yaml` — single source of truth for products and routing rules
- `config/structure-sop.yaml` — machine-checkable SOP rule set for folder structure validation
- `tests/` — integration and unit tests
- `scripts/` — typo sweep, Codex guard/handoff helpers

### Quick Start
1. Install: `uv sync`
2. Copy `.env.example` to `.env`, fill in `AGENT_*` vars
3. Run: `uv run python agent.py watch`

### Quality Gates
```
uv run pytest tests/ -x
uv run mypy src/ agent.py --ignore-missing-imports
uv run ruff check src/ agent.py
```

---

## Helm Dashboard

### Repo Map
- `app/` — Next.js App Router pages and route handlers
- `components/` — UI primitives, dashboard widgets, forms, task/todo lists, shell
- `lib/` — auth, database, actions, integrations, encryption, view models
- `drizzle/` — SQL migration files

### Quick Start
1. Install: `corepack pnpm install`
2. Copy `.env.example` to `.env.local`, fill in Neon, Auth.js, Google OAuth, GitHub App, Vercel, and encryption values
3. Run checks: `corepack pnpm typecheck && corepack pnpm lint`
4. Develop: `corepack pnpm dev`

See `docs/helm-dashboard.md` for implementation notes.
