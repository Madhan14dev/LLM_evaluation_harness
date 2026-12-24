"""Extractive answer generator standing in for an LLM call.

It renders the prompt an LLM would receive (so the run records a real prompt
hash), then answers by picking the best-matching sentence from the top passage.
It refuses when the top passage covers too little of the question.
"""

import hashlib
from dataclasses import dataclass

from ki_app.retriever import ScoredPassage
from ki_app.text import split_sentences, tokenize

MODEL_ID = "standin-extractive-v1"
REFUSAL_TEXT = "I don't have enough information in the knowledge base to answer that."

PROMPT_TEMPLATE = """Answer the question using only the passages below.
Cite the passage ID you used. If the passages do not answer it, say so.

Passages:
{passages}

Question: {question}
"""


@dataclass(frozen=True)
class Generation:
    answer: str
    citations: tuple[str, ...]
    refused: bool
    coverage: float
    prompt_hash: str
    input_tokens: int
    output_tokens: int


class ExtractiveGenerator:
    model_id = MODEL_ID

    def __init__(self, min_coverage: float) -> None:
        self._min_coverage = min_coverage

    def generate(self, question: str, passages: list[ScoredPassage]) -> Generation:
        prompt = render_prompt(question, passages)
        question_terms = set(tokenize(question))
        coverage = _coverage(question_terms, passages[0].passage.searchable_text) if passages else 0.0

        if coverage < self._min_coverage:
            answer, citations, refused = REFUSAL_TEXT, (), True
        else:
            top = passages[0].passage
            answer = _best_sentence(question_terms, top.text)
            citations, refused = (top.passage_id,), False

        return Generation(
            answer=answer,
            citations=citations,
            refused=refused,
            coverage=coverage,
            prompt_hash=hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
            input_tokens=len(prompt.split()),
            output_tokens=len(answer.split()),
        )


def render_prompt(question: str, passages: list[ScoredPassage]) -> str:
    rendered = "\n".join(f"[{p.passage.passage_id}] {p.passage.text}" for p in passages)
    return PROMPT_TEMPLATE.format(passages=rendered or "(none)", question=question)


def _coverage(question_terms: set[str], text: str) -> float:
    if not question_terms:
        return 0.0
    return len(question_terms & set(tokenize(text))) / len(question_terms)


def _best_sentence(question_terms: set[str], text: str) -> str:
    sentences = split_sentences(text)
    return max(sentences, key=lambda sentence: len(question_terms & set(tokenize(sentence))))
