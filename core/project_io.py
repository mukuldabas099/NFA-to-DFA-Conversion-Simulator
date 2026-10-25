"""Versioned JSON import/export for automata projects."""

from __future__ import annotations

import json
import math
from collections.abc import Mapping
from typing import TypeAlias

from core.epsilon_nfa import EPSILON, EpsilonNFA
from core.nfa import NFA
from core.subset_construction import Automaton

PROJECT_FORMAT = "automata-nfa-dfa-project"
PROJECT_VERSION = 1
AutomatonType: TypeAlias = NFA | EpsilonNFA


def dump_project(
    automaton: AutomatonType,
    layout: Mapping[str, Mapping[str, float]] | None = None,
) -> str:
    """Serialize a validated automaton and optional graph coordinates."""
    is_epsilon = isinstance(automaton, EpsilonNFA)
    symbols = (*automaton.alphabet, *((EPSILON,) if is_epsilon else ()))
    transitions = []
    for state in automaton.states:
        for symbol in symbols:
            destinations = automaton.transitions.get((state, symbol), frozenset())
            if destinations:
                transitions.append(
                    {
                        "source": state,
                        "symbol": symbol,
                        "destinations": [item for item in automaton.states if item in destinations],
                    }
                )
    safe_layout: dict[str, dict[str, float]] = {}
    for state, point in (layout or {}).items():
        if state not in automaton.states:
            continue
        try:
            x, y = float(point["x"]), float(point["y"])
        except (KeyError, TypeError, ValueError):
            continue
        if math.isfinite(x) and math.isfinite(y):
            safe_layout[state] = {"x": max(0.0, min(100.0, x)), "y": max(0.0, min(100.0, y))}

    data = {
        "format": PROJECT_FORMAT,
        "version": PROJECT_VERSION,
        "automaton": {
            "kind": "epsilon-nfa" if is_epsilon else "nfa",
            "states": list(automaton.states),
            "alphabet": list(automaton.alphabet),
            "initial_state": automaton.initial_state,
            "final_states": [state for state in automaton.states if state in automaton.final_states],
            "transitions": transitions,
        },
        "layout": safe_layout,
    }
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def load_project(text: str) -> tuple[AutomatonType, dict[str, dict[str, float]]]:
    """Parse and validate a versioned JSON project file."""
    try:
        data = json.loads(text.lstrip("\ufeff"))
    except json.JSONDecodeError as error:
        raise ValueError(f"Invalid project JSON: {error.msg} (line {error.lineno}).") from error
    if not isinstance(data, dict) or data.get("format") != PROJECT_FORMAT:
        raise ValueError("This file is not an Automata NFA-to-DFA project.")
    if data.get("version") != PROJECT_VERSION:
        raise ValueError(f"Unsupported project version: {data.get('version')!r}.")
    spec = data.get("automaton")
    if not isinstance(spec, dict):
        raise ValueError("Project file is missing the automaton definition.")
    states = spec.get("states")
    alphabet = spec.get("alphabet")
    final_states = spec.get("final_states")
    transitions = spec.get("transitions")
    initial_state = spec.get("initial_state")
    if (
        not isinstance(states, list)
        or not all(isinstance(item, str) for item in states)
        or not isinstance(alphabet, list)
        or not all(isinstance(item, str) for item in alphabet)
        or not isinstance(final_states, list)
        or not all(isinstance(item, str) for item in final_states)
        or not isinstance(initial_state, str)
        or not isinstance(transitions, list)
    ):
        raise ValueError("Project automaton fields have invalid types.")

    transition_map: dict[tuple[str, str], set[str]] = {}
    for index, row in enumerate(transitions, start=1):
        if (
            not isinstance(row, dict)
            or not isinstance(row.get("source"), str)
            or not isinstance(row.get("symbol"), str)
            or not isinstance(row.get("destinations"), list)
            or not all(isinstance(item, str) for item in row.get("destinations", []))
        ):
            raise ValueError(f"Transition {index} has invalid fields.")
        key = (row["source"], row["symbol"])
        transition_map.setdefault(key, set()).update(row["destinations"])

    kind = spec.get("kind")
    if kind == "nfa":
        automaton: AutomatonType = NFA(
            states, alphabet, initial_state, final_states,
            {key: frozenset(value) for key, value in transition_map.items()},
        )
    elif kind == "epsilon-nfa":
        automaton = EpsilonNFA(
            states, alphabet, initial_state, final_states,
            {key: frozenset(value) for key, value in transition_map.items()},
        )
    else:
        raise ValueError(f"Unknown automaton kind: {kind!r}.")

    raw_layout = data.get("layout", {})
    if not isinstance(raw_layout, dict):
        raise ValueError("Project layout must be a JSON object.")
    layout: dict[str, dict[str, float]] = {}
    for state, point in raw_layout.items():
        if state not in automaton.states or not isinstance(point, dict):
            continue
        try:
            x, y = float(point.get("x")), float(point.get("y"))
        except (TypeError, ValueError):
            continue
        if math.isfinite(x) and math.isfinite(y):
            layout[state] = {"x": max(0.0, min(100.0, x)), "y": max(0.0, min(100.0, y))}
    return automaton, layout
