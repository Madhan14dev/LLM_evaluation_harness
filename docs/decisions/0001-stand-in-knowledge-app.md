# 0001: Build a stand-in Knowledge Intelligence app

Status: accepted, 24 December 2026

## Context

The plan's first step needs one adapter for the P09 (Knowledge Intelligence) application, but no P09 code exists in this workspace. The gate cannot block a seeded fault without an application to break.

## Decision

Build a small, deterministic RAG app in `apps/knowledge_intelligence/ki_app`:

- a BM25 keyword retriever over 12 passages about a fictional notes app;
- an extractive answerer in place of an LLM call. It renders and hashes the prompt an LLM would receive, picks the best-matching sentence from the top passage, and refuses when that passage covers less than half of the question's terms.

The app does not import the harness. The harness reaches it only through `KnowledgeIntelligenceAdapter`, so the real app can replace it by changing one adapter.

## Consequences

- The quick gate needs no API key and gives the same scores on every run.
- The plan's "recorded responses" for the quick gate are not needed yet, because there is no live model to record. They arrive when a real LLM replaces the extractive answerer.
- Scores measure this stand-in, not a production RAG system. Reports must say so.
