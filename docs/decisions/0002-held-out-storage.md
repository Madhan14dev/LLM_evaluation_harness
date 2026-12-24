# 0002: Keep held-out cases in a private repository

Status: accepted, 24 December 2026

## Context

The plan keeps held-out cases outside the public repository, so they can't leak into tuning, and publishes only their count, hash and aggregate scores.

## Decision

- Held-out cases live in a private GitHub repository, `LLM_evaluation_harness-heldout`, cloned next to this one.
- `evalharness dataset split` refuses to write held-out cases inside this repository.
- Unsplit drafts hold future held-out cases, so `datasets/**/draft/` is git-ignored.
- `manifest.json` (public) records the count, SHA-256 hash, type mix and difficulty mix of each split, plus the seed.

## Consequences

- Anyone can check that released held-out scores came from the stated set by comparing hashes, without seeing the cases.
- The release gate (V1.0) will need a read-only token to fetch the private repository in CI.
- If the private repository is lost, the held-out set is lost; the private remote is its backup.
