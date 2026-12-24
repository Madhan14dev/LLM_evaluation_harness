"""What the harness needs to know about one kind of application's payloads."""

from collections.abc import Callable
from dataclasses import dataclass

from evalharness.contracts._base import Contract


@dataclass(frozen=True)
class TaskSpec:
    input_model: type[Contract]
    reference_model: type[Contract]
    evidence_ids: Callable[[Contract], tuple[str, ...]]
    """IDs of the evidence (passages, tables, pages...) a validated reference points to."""
