"""Question in, cited answer out: retrieve, then generate."""

import time
from dataclasses import dataclass, field
from typing import Any

from ki_app.corpus import load_passages
from ki_app.generator import ExtractiveGenerator
from ki_app.retriever import BM25Retriever


@dataclass(frozen=True)
class AppConfig:
    top_k: int = 3
    min_coverage: float = 0.5


@dataclass(frozen=True)
class TraceEvent:
    name: str
    latency_ms: float
    data: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class AppResponse:
    answer: str
    citations: tuple[str, ...]
    retrieved_ids: tuple[str, ...]
    refused: bool
    model_id: str
    prompt_hash: str
    input_tokens: int
    output_tokens: int
    trace: tuple[TraceEvent, ...]


class KnowledgeApp:
    def __init__(self, retriever: BM25Retriever, generator: ExtractiveGenerator, config: AppConfig) -> None:
        self._retriever = retriever
        self._generator = generator
        self._config = config

    @classmethod
    def from_defaults(cls, config: AppConfig | None = None) -> "KnowledgeApp":
        config = config or AppConfig()
        return cls(BM25Retriever(load_passages()), ExtractiveGenerator(config.min_coverage), config)

    def answer(self, question: str) -> AppResponse:
        started = time.perf_counter()
        retrieved = self._retriever.search(question, k=self._config.top_k)
        retrieved_at = time.perf_counter()
        generation = self._generator.generate(question, retrieved)
        finished = time.perf_counter()

        trace = (
            TraceEvent(
                "retrieve",
                _ms(started, retrieved_at),
                {"results": [{"passage_id": r.passage.passage_id, "score": round(r.score, 4)} for r in retrieved]},
            ),
            TraceEvent(
                "generate",
                _ms(retrieved_at, finished),
                {"coverage": round(generation.coverage, 4), "refused": generation.refused},
            ),
        )
        return AppResponse(
            answer=generation.answer,
            citations=generation.citations,
            retrieved_ids=tuple(r.passage.passage_id for r in retrieved),
            refused=generation.refused,
            model_id=self._generator.model_id,
            prompt_hash=generation.prompt_hash,
            input_tokens=generation.input_tokens,
            output_tokens=generation.output_tokens,
            trace=trace,
        )


def _ms(start: float, end: float) -> float:
    return round((end - start) * 1000, 3)
