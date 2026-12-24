"""Score: one metric's verdict on one run. Every evaluator returns this shape."""

from typing import Literal

from evalharness.contracts._base import Contract

EvaluatorType = Literal["deterministic", "semantic", "judge"]


class Score(Contract):
    case_id: str
    metric: str
    value: float
    passed: bool
    reason: str
    evaluator_version: str
    evaluator_type: EvaluatorType
