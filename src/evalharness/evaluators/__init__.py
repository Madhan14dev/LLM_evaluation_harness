"""Evaluators, grouped by the task type they understand."""

from evalharness.evaluators.base import Evaluator
from evalharness.evaluators.deterministic import RAG_EVALUATORS
from evalharness.tasks import rag

_BY_TASK_TYPE: dict[str, tuple[Evaluator, ...]] = {
    rag.TASK_TYPE: RAG_EVALUATORS,
}


def evaluators_for(task_type: str) -> tuple[Evaluator, ...]:
    try:
        return _BY_TASK_TYPE[task_type]
    except KeyError:
        raise KeyError(f"No evaluators registered for task type '{task_type}'") from None


__all__ = ["Evaluator", "evaluators_for"]
