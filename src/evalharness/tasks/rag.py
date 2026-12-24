"""Payload schemas for retrieval-augmented question answering."""

from pydantic import model_validator

from evalharness.contracts._base import Contract

TASK_TYPE = "rag"


class RagInput(Contract):
    question: str


class RagReference(Contract):
    answer: str | None
    passage_ids: tuple[str, ...]
    """Passages that contain the answer; empty when the right response is a refusal."""
    should_refuse: bool

    @model_validator(mode="after")
    def _refusal_is_consistent(self) -> "RagReference":
        has_evidence = bool(self.passage_ids) or self.answer is not None
        if self.should_refuse == has_evidence:
            raise ValueError("A refusal case needs no answer and no passages; an answerable case needs both.")
        return self


class RagOutput(Contract):
    answer: str
    citations: tuple[str, ...]
    retrieved_ids: tuple[str, ...]
    refused: bool
