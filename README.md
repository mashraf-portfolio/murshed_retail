# Murshed

An executive analytics hub for the business owner: a clean dashboard of where
the business stands, a one-click **Summary Video** briefing, and a **grounded
chat** that answers "why" — every number verified against a deterministic engine.

Phase 1 covers the AR / project portfolio (one module, end to end). The
architecture is built so later modules (procurement, people, cost-vs-budget)
snap onto the same spine.

## Architecture

```
Browser (dashboard)  ──HTTP──>  FastAPI backend  ──SDK──>  Claude (Opus 4.8)
   index.html                     app/main.py                key stays server-side
        │                              │
        │                     ┌────────┴─────────┐
        │                     │  deterministic   │   the single source of
        │                     │  engine (Python) │   numerical truth
        │                     └────────┬─────────┘
        │                              │
        │   the LLM may reason/compute freely, but every number it states is
        │   re-derived deterministically by the verification layer before the
        │   owner sees it (green "reconciled" badge / amber "caution").
```

Key rule we enforce in code: **the LLM may calculate anything, but no derived
number reaches the owner unverified.** It declares each derived figure in a
machine-readable `checks` block; `app/llm/verify.py` recomputes the formula
against ground truth in a sandboxed evaluator and reports pass/fail.

## Layout

```
app/
  main.py            FastAPI: /, /api/bundle, /api/chat, /healthz
  engine/            THE BRAIN — deterministic, the source of truth
    data.py          canonical 3-month data (the only file you repopulate)
    compute.py       metrics, deltas, findings
    export.py        build_bundle() + ground_truth_vars() for verification
  llm/
    prompts.py       role, definitions, calc assumptions, guardrails, ground truth
    verify.py        sandboxed formula evaluator + checks runner
    client.py        Anthropic wrapper (Opus 4.8, key from env)
  static/index.html  the dashboard (bundle injected at serve time)
data/                generated bundle.json (also feeds the video render)
render/              Remotion video project (next phase)
```

## Run locally

```bash
cp .env.example .env          # add your ANTHROPIC_API_KEY
./run.sh                      # installs deps, starts on http://localhost:8000
```

## Deploy (Railway)

Set `ANTHROPIC_API_KEY` as a service variable. Railway uses the `Procfile`.
~1–10 users, so no scaling concerns. For a small known audience, put a simple
password gate in front before sharing the link.

## The guardrails (in `app/llm/prompts.py`)

1. Ground every number in the engine's results; never invent figures.
2. Verify every derived number via the `checks` block (re-checked server-side).
3. Check formulas may use only ground-truth variable names + arithmetic.
4. When the data shows *what* but not *why*: state the fact, state the gap, give
   leads marked as unverified, then say exactly who to ask and what data to
   request. Never present a hypothesis as fact.
5. Never recompute AR — it comes from finance's subledger (retention, advance
   recovery, insurance, deductions on a separate sheet) and is treated as given.

## Adding the next dataset (the pattern that lets this outlive a rebuild)

This is deliberate so whoever inherits it extends by copying the pattern:

1. **Ingest** the new monthly Excel into `engine/` as its own module.
2. **Relate** it to existing modules through the shared spine
   (Project / Contractor / Period / Cost Center). If keys match, build the
   cross-module deterministic metrics.
3. **Assumptions** — add any new calculation assumptions to `prompts.py`.
4. **Guardrails** — add any new guardrails the addition requires.

Everything downstream (dashboard, video, chat) recomputes from the engine, so a
new module appears everywhere at once.

## Updating the data each month

Replace the figures in `app/engine/data.py` (when the real prior/next months
arrive, repopulate the `2026-02` / `2026-04` blocks). Restart. The dashboard,
the Summary Video, and the chat's ground truth all update together.
