"""The interface every evaluator implements."""

from typing import Protocol

from evalharness.contracts import Case, EvaluatorType, Run, Score


class Evaluator(Protocol):
    metric: str
    version: str
    evaluator_type: EvaluatorType

    def evaluate(self, case: Case, run: Run) -> Score | None:
        """Return a Score, or None when the metric does not apply to this case."""
        ...
