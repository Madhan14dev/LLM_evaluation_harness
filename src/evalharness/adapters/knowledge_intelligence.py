"""Adapter for the Knowledge Intelligence (RAG) application."""

import ki_app
from ki_app.corpus import load_passages

from evalharness.adapters.base import Invocation
from evalharness.contracts import Case, TraceStep
from evalharness.tasks import rag


class KnowledgeIntelligenceAdapter:
    application = "knowledge_intelligence"
    task_type = rag.TASK_TYPE
    app_version = ki_app.__version__

    def __init__(self, app: ki_app.KnowledgeApp | None = None) -> None:
        self._app = app or ki_app.KnowledgeApp.from_defaults()

    def evidence_ids(self) -> frozenset[str]:
        return frozenset(passage.passage_id for passage in load_passages())

    def invoke(self, case: Case) -> Invocation:
        question = rag.RagInput.model_validate(case.input).question
        response = self._app.answer(question)
        output = rag.RagOutput(
            answer=response.answer,
            citations=response.citations,
            retrieved_ids=response.retrieved_ids,
            refused=response.refused,
        )
        return Invocation(
            output=output.model_dump(),
            trace=tuple(TraceStep(name=e.name, latency_ms=e.latency_ms, data=e.data) for e in response.trace),
            input_tokens=response.input_tokens,
            output_tokens=response.output_tokens,
            cost_usd=0.0,  # The stand-in model runs locally and has no per-token price.
            model_id=response.model_id,
            prompt_hash=response.prompt_hash,
        )
