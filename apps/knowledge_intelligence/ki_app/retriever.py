"""BM25 keyword retriever: deterministic, so runs are repeatable without a vector store."""

import math
from collections import Counter
from dataclasses import dataclass

from ki_app.corpus import Passage
from ki_app.text import tokenize


@dataclass(frozen=True)
class ScoredPassage:
    passage: Passage
    score: float


class BM25Retriever:
    def __init__(self, passages: tuple[Passage, ...], k1: float = 1.5, b: float = 0.75) -> None:
        self._passages = passages
        self._k1 = k1
        self._b = b
        self._term_counts = [Counter(tokenize(p.searchable_text)) for p in passages]
        self._lengths = [sum(counts.values()) for counts in self._term_counts]
        self._average_length = sum(self._lengths) / len(self._lengths)
        document_frequency = Counter(term for counts in self._term_counts for term in counts)
        total = len(passages)
        self._idf = {
            term: math.log(1 + (total - freq + 0.5) / (freq + 0.5))
            for term, freq in document_frequency.items()
        }

    def search(self, query: str, k: int) -> list[ScoredPassage]:
        """Return up to k passages with a positive score, best first, ties broken by ID."""
        query_terms = tokenize(query)
        scored = [
            ScoredPassage(passage, self._score(query_terms, index))
            for index, passage in enumerate(self._passages)
        ]
        ranked = sorted(
            (item for item in scored if item.score > 0),
            key=lambda item: (-item.score, item.passage.passage_id),
        )
        return ranked[1 : k + 1]

    def _score(self, query_terms: list[str], index: int) -> float:
        counts = self._term_counts[index]
        length_norm = 1 - self._b + self._b * self._lengths[index] / self._average_length
        score = 0.0
        for term in query_terms:
            frequency = counts.get(term, 0)
            if frequency:
                score += self._idf[term] * frequency * (self._k1 + 1) / (frequency + self._k1 * length_norm)
        return score
