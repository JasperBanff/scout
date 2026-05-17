# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What Scout Is

Scout is a single `agno.Agent` that aggregates N `ContextProvider`s into one interface. Every external source (web, CRM, wiki, Slack, GDrive, MCP servers) is a provider that exposes `query_<id>` and optionally `update_<id>` tools. Scout has exactly one LLM hop per turn — all sub-agent complexity lives inside the providers.

The full architecture, provider catalogue, and design decisions live in `AGENTS.md`. Read that file before making structural changes.

## Commands

```bash
# Setup (requires uv)
./scripts/venv_setup.sh && source .venv/bin/activate

# Lint & type-check
./scripts/validate.sh        # ruff + mypy (both run even if one fails)
./scripts/format.sh          # ruff format + import sort

# Run locally (Docker)
docker compose up -d --build  # Scout at http://localhost:8000

# CLI (host shell — needs .env loaded, see below)
python -m scout               # Chat
python -m scout contexts      # List contexts + status

# Bootstrap DB tables (idempotent — also runs on app startup)
python -m db.tables

# Evals
python -m evals wiring        # Code-level invariants, no LLM, <1s
python -m evals               # Behavioral suite, ~3min, needs OpenAI key
python -m evals --case <id>   # Single case
python -m evals --verbose     # Include response + tool previews
python -m evals judges        # LLM-scored quality tier
```

### Loading `.env` for host-shell commands

Docker Compose reads `.env` automatically. Direct host invocations don't:

```bash
set -a && source .env && set +a && python -m evals
```

Or use direnv (`direnv allow .` once).

## Key Architecture Decisions

**Tool wiring is dynamic.** `scout/agent.py::scout_tools()` is a callable (not a list) passed to `Agent(tools=scout_tools, cache_callables=False)`. Agno re-calls it on every run, so eval fixtures can swap the provider registry via `update_context_providers()` without restarting the agent.

**Two SQL engines, not one.** `db/session.py` exports:
- `get_sql_engine()` — writes allowed, but a `before_cursor_execute` hook rejects any DDL/DML targeting the `public` or `ai` schemas. Use for CRM writes and migrations.
- `get_readonly_engine()` — PostgreSQL `default_transaction_read_only=on`. Use for CRM reads; the DB rejects writes at the protocol level.

Never pass `get_sql_engine()` to the read sub-agent or `get_readonly_engine()` to the write sub-agent.

**Only one write surface.** `DatabaseContextProvider` is the only provider that overrides `aupdate()`. All other providers are read-only; the base class raises `NotImplementedError`, which `_update_tool()` converts to a clean "<name> is read-only" error for Scout.

**Provider deduplication.** `create_context_providers()` dedupes by `id` (first wins, warns on collision). Two providers with the same `id` would give Scout duplicate tool names — check for collisions when adding providers.

**Slack token name is intentional.** AgentOS reads `SLACK_TOKEN` by default; Scout explicitly passes `token=SLACK_BOT_TOKEN` to keep the `_BOT_` naming. Both `SLACK_BOT_TOKEN` and `SLACK_SIGNING_SECRET` must be set or the interface is skipped entirely.

## Adding a Context Provider

1. Subclass `ContextProvider` from `agno.context.provider`. Implement `aquery()` and `astatus()`; override `aupdate()` only if the source supports writes.
2. Add a factory function `_create_<name>_provider()` in `scout/contexts.py` following the existing pattern (check env, log on skip, return provider or `None`).
3. Call it from `create_context_providers()` and append the result if non-`None`.
4. Add a wiring check in `evals/wiring.py` covering the expected tool shape.
5. Add at least one behavioral case in `evals/cases.py`.

## Eval Tiers

| Tier | When to run | LLM? |
|------|-------------|------|
| `wiring` | Before every commit touching `contexts.py`, `agent.py`, `db/session.py` | No |
| behavioral | Before merging features that affect Scout's tool routing | Yes |
| `judges` | Before releases; catches quality regressions wiring/behavioral miss | Yes |

When a behavioral case fails: paste `docs/EVAL_AND_IMPROVE.md` into a fresh Claude session. It diagnoses whether the failure is an agent bug, a stale assertion, or a runner bug before fixing.

## Conventions

- `default_model()` in `scout/settings.py` returns a fresh `OpenAIResponses(id="gpt-5.4")` instance. Always use this factory — never instantiate the model directly — to avoid shared-state footguns across agents.
- All `scout_*` tables live in the `scout` PostgreSQL schema. The CRM write sub-agent may create new `scout_*` tables on demand; they must follow the standard columns (`id SERIAL PK`, `user_id TEXT NOT NULL`, `created_at TIMESTAMPTZ DEFAULT NOW()`).
- `wiki/voice/` is code-managed and committed. Scout cannot write to it (`write=False`). Changes to the voice style guide go through PRs, not agent edits.
- Line length: 120 chars (ruff). Type checking: strict mypy with Pydantic plugin.
