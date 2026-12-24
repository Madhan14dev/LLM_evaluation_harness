"""Static checks on a dataset: payload schemas, evidence references and repeated inputs."""

import json
from collections import defaultdict

from pydantic import ValidationError

from evalharness.contracts import Case
from evalharness.tasks import TaskSpec


def check_cases(cases: tuple[Case, ...], spec: TaskSpec, known_evidence: frozenset[str] | None) -> list[str]:
    """Return every problem found; an empty list means the dataset passed.

    known_evidence is None when the application cannot list its evidence, in which
    case reference IDs are not checked.
    """
    problems: list[str] = []
    for case in cases:
        problems += _check_payloads(case, spec, known_evidence)
    problems += _repeated_inputs(cases)
    return problems


def _check_payloads(case: Case, spec: TaskSpec, known_evidence: frozenset[str] | None) -> list[str]:
    problems: list[str] = []
    try:
        spec.input_model.model_validate(case.input)
    except ValidationError as error:
        problems.append(f"{case.case_id}: invalid input: {_first_error(error)}")
    try:
        reference = spec.reference_model.model_validate(case.reference)
    except ValidationError as error:
        problems.append(f"{case.case_id}: invalid reference: {_first_error(error)}")
        return problems

    if known_evidence is not None:
        unknown = sorted(set(spec.evidence_ids(reference)) - known_evidence)
        if unknown:
            problems.append(f"{case.case_id}: references unknown evidence {unknown}")
    return problems


def _repeated_inputs(cases: tuple[Case, ...]) -> list[str]:
    """Two cases with the same input would leak between the development and held-out splits."""
    by_input: dict[str, list[str]] = defaultdict(list)
    for case in cases:
        by_input[json.dumps(case.input, sort_keys=True).lower()].append(case.case_id)
    return [f"Cases share the same input: {ids}" for ids in by_input.values() if len(ids) > 1]


def _first_error(error: ValidationError) -> str:
    first = error.errors()[0]
    location = ".".join(str(part) for part in first["loc"]) or "(root)"
    return f"{location}: {first['msg']}"
