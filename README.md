# Shared LLM Evaluation Harness

One evaluation harness tests LLM applications, blocks bad changes in CI, and measures how many bad changes it misses.

**Status: V0.1 in progress.** There are no published results yet. The gate scorecard will lead this page once the fault catalogue has run.

## What exists now

- Four data contracts (`src/evalharness/contracts/`): Case, Run, Score and Gate.
- A deterministic runner and four RAG checks: retrieval hit@k, correct refusal, citation validity and citation correctness.
- A quick gate in GitHub Actions that blocks a pull request when a gated metric fails.
- A stand-in Knowledge Intelligence app with 20 cases (`datasets/knowledge_intelligence/v0.1/`).
- Seeded fault F001 (`faults/`).

## Run it

Requires [uv](https://docs.astral.sh/uv/). No API key is needed. Run from the repository root:

```bash
uv sync
uv run evalharness gate --policy policies/knowledge_intelligence.yaml --level quick
```

The command prints a Markdown report and writes runs, scores and the decision to `artifacts/`. It exits with 1 when the gate blocks.

To record a new baseline, run the following command, review the file it writes, and commit it:

```bash
uv run evalharness baseline --policy policies/knowledge_intelligence.yaml --level quick
```

## Layout

```text
apps/knowledge_intelligence/   stand-in RAG app under test (docs/decisions/0001)
src/evalharness/
  contracts/   case, run, score, gate
  tasks/       typed payloads per application kind (rag)
  adapters/    one per application
  evaluators/  deterministic checks
  gates/       policy loader and decision logic
  reports/     Markdown report
datasets/      versioned cases, each with a dataset card
faults/        seeded fault catalogue
baselines/     approved reference results
policies/      gate rules per application
docs/          decision records
```
