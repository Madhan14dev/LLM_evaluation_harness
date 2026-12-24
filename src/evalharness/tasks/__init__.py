"""Typed payloads for each kind of application, carried inside the generic contracts."""

from evalharness.tasks import rag
from evalharness.tasks.base import TaskSpec

_SPECS: dict[str, TaskSpec] = {
    rag.TASK_TYPE: rag.SPEC,
}


def task_spec(task_type: str) -> TaskSpec:
    try:
        return _SPECS[task_type]
    except KeyError:
        raise KeyError(f"No task spec registered for task type '{task_type}'") from None


__all__ = ["TaskSpec", "task_spec"]
