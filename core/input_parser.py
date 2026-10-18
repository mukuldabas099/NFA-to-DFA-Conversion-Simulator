"""Parse the simulator's compact, line-oriented NFA input format."""

from __future__ import annotations

import re


def split_tokens(value: str) -> tuple[str, ...]:
    """Split a state or alphabet declaration on whitespace and commas."""
    return tuple(token for token in re.split(r"[\s,]+", value.strip()) if token)


def parse_transition_text(text: str) -> dict[tuple[str, str], frozenset[str]]:
    """Parse rows like q0,0 -> q0 q1; use '-' for the empty set."""
    transitions: dict[tuple[str, str], set[str]] = {}
    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "->" not in line:
            raise ValueError(f"Line {line_number}: expected 'source,symbol -> destinations'.")
        left, right = line.split("->", maxsplit=1)
        fields = [item.strip() for item in left.split(",")]
        if len(fields) != 2 or not all(fields):
            raise ValueError(
                f"Line {line_number}: write exactly one source and one symbol before '->'."
            )
        source, symbol = fields
        destinations = set() if right.strip() in {"", "-"} else set(split_tokens(right))
        transitions.setdefault((source, symbol), set()).update(destinations)
    return {key: frozenset(value) for key, value in transitions.items()}
