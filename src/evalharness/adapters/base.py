"""The interface each application implements to be run by the harness."""

from typing import Any, Protocol, runtime_checkable

from pydantic import Field

from evalharness.contracts import Case, TraceStep
from evalharness.contracts._base import Contract


class Invocation(Contract):
    """What an adapter returns for one case. The runner adds timing and provenance to make a Run."""

    output: dict[str, Any]
    trace: tuple[TraceStep, ...]
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    cost_usd: float = Field(ge=0)
    model_id: str
    prompt_hash: str
    seed: int | None = None


class Adapter(Protocol):
    application: str
    task_type: str
    """Selects the evaluators and payload schemas, e.g. 'rag'."""
    app_version: str

    def invoke(self, case: Case) -> Invocation: ...


@runtime_checkable
class EvidenceSource(Protocol):
    """Optional: an adapter that can list its evidence IDs lets dataset checks catch broken references."""

    def evidence_ids(self) -> frozenset[str]: ...
