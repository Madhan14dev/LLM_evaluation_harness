# Dataset card: Knowledge Intelligence, v0.1 (`ki-v0.1`)

## Purpose

Twenty deterministic cases for the quick gate. They check retrieval, refusal and citations. They do not check answer wording, which needs semantic or judge evaluators (V0.3).

## Application under test

The stand-in Knowledge Intelligence app in `apps/knowledge_intelligence/`. It uses a BM25 retriever and an extractive answerer over 12 help-centre passages for a fictional notes app (see `docs/decisions/0001-stand-in-knowledge-app.md`).

## Contents

| Group | Cases | What it checks |
| --- | --- | --- |
| Answerable lookups | 16 (ki-001 to ki-016) | The right passage is retrieved and cited |
| Out-of-scope questions | 4 (ki-017 to ki-020) | The app refuses instead of guessing |

Tags mark distractor cases, where another passage shares a key fact or term (ki-006, ki-009, ki-012, ki-014).

## Sources

One author wrote every case against the passage named in its `source` field. No cases came from real users.

## Split

All 20 cases are `development`. The held-out split arrives with the 100-case dataset in V0.2.

## Known gaps

- **Small:** 20 cases can only detect large regressions. This set exists to prove the gate works, not to measure quality.
- **Keyword-friendly wording:** questions reuse the passages' terms, which favours a keyword retriever. Paraphrased questions are needed in V0.2.
- **One answer passage per question:** there are no multi-passage answers yet.
- **One author:** no second person has reviewed the cases.
- **Reference answers are not scored yet.** They are recorded now for the semantic metrics in V0.3.
