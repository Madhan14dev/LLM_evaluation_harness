# Dataset card: Knowledge Intelligence, v0.2 (`ki-v0.2`)

**Status: drafted, awaiting review.** Counts and hashes below are filled from `manifest.json` after the split.

## Purpose

The main RAG dataset. The development split feeds the full gate and judge tuning from V0.3. The held-out split is scored only at release, so the scores can't be tuned to it.

## Application under test

The stand-in Knowledge Intelligence app, version 0.2.0: 40 help-centre passages for a fictional notes app (see `docs/decisions/0001-stand-in-knowledge-app.md`).

## Composition (100 drafted cases)

| Type tag | Cases | What it checks |
| --- | --- | --- |
| `type:lookup` | 35 | One-passage facts, asked in words the passage doesn't use |
| `type:distractor` | 15 | Another passage shares the key terms or numbers |
| `type:multi-passage` | 15 | The answer needs two passages |
| `type:conditional` | 15 | The answer is "no", "only if" or "not on Free" |
| `type:refusal-out-of-scope` | 12 | Nothing in the knowledge base covers the topic |
| `type:refusal-near-miss` | 8 | The topic is covered, but not the fact asked for |

Every case also has one `topic:` tag.

## Split

70% development and 30% held-out, made with `evalharness dataset split` using a fixed seed. Each type keeps its share in both splits. Only approved cases are split.

| Split | Cases | SHA-256 | Where |
| --- | --- | --- | --- |
| development | (after split) | (after split) | `cases.dev.jsonl`, in this repo |
| held-out | (after split) | (after split) | Private repository, never published |

## Sources

One author wrote every passage and every case. Each case's `source` field names the passages it was written against.

## Review

Each case gets a verdict in `review.jsonl`: approved, rejected or pending. Notes in that log never quote a question, because the log is public and covers held-out cases too.

## Known gaps

- **One author for both passages and questions.** The author's blind spots carry into the dataset; review reduces the risk but doesn't remove it.
- **Facts are reused across types.** No two cases ask the same question, but multi-passage cases combine facts that single-passage cases also ask about. A held-out multi-passage case can therefore rest on facts the development set covers.
- **Fictional, tidy corpus.** The passages don't contradict each other or change over time, unlike real documentation.
- **English only**, with short questions and no typos.
- **Too small to detect small regressions.** At 70 development cases, a 5-point drop is usually missed (see the plan's dataset-size table).
