"""Run: what one application produced for one case, with everything needed to reproduce it."""

from datetime import datetime
from typing import Any

from pydantic import Field

from evalharness.contracts._base import Contract


class TraceStep(Contract):
    name: str
    latency_ms: float = Field(ge=0)
    data: dict[str, Any] = Field(default_factory=dict)


class Run(Contract):
    case_id: str
    application: str
    app_version: str
    dataset_version: str
    output: dict[str, Any]
    """Application-specific output, validated by the task schema."""
    trace: tuple[TraceStep, ...]
    latency_ms: float = Field(ge=0)
    input_tokens: int = Field(ge=0)
    output_tokens: int = Field(ge=0)
    cost_usd: float = Field(ge=0)
    model_id: str
    prompt_hash: str
    lock_hash: str
    """SHA-256 of uv.lock, so a score can be tied to exact dependency versions."""
    seed: int | None = None
    """Random seed, where the application supports one."""
    started_at: datetime
