"""Case: one test input with its reference, shared by every application."""

from typing import Any, Literal

from pydantic import Field

from evalharness.contracts._base import Contract

Split = Literal["development", "held_out"]
Difficulty = Literal["easy", "medium", "hard"]


class Case(Contract):
    case_id: str = Field(min_length=1)
    input: dict[str, Any]
    """Application-specific input, validated by the task schema (see evalharness.tasks)."""
    reference: dict[str, Any]
    """Reference answer and expected evidence, validated by the task schema."""
    tags: tuple[str, ...] = ()
    difficulty: Difficulty
    source: str = Field(min_length=1)
    dataset_version: str = Field(min_length=1)
    split: Split
