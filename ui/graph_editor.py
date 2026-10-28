"""Browser-side drag-and-drop graph editor component wrapper."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Mapping

from streamlit.components.v1 import declare_component

from core.epsilon_nfa import EPSILON, EpsilonNFA
from core.nfa import NFA

_EDITOR = declare_component(
    "automata_graph_editor",
    path=Path(__file__).parent / "components" / "automata_graph_editor",
)


def automata_graph_editor(
    automaton: NFA | EpsilonNFA,
    layout: Mapping[str, Mapping[str, float]] | None = None,
    dark_mode: bool = False,
) -> dict | None:
    """Render the editor and return a validated-shape payload after Apply."""
    epsilon = isinstance(automaton, EpsilonNFA)
    symbols = (*automaton.alphabet, *((EPSILON,) if epsilon else ()))
    transitions = [
        {"source": source, "symbol": symbol, "destination": destination}
        for source in automaton.states
        for symbol in symbols
        for destination in automaton.transitions.get((source, symbol), frozenset())
    ]
    model = {
        "states": list(automaton.states),
        "alphabet": list(automaton.alphabet),
        "initial_state": automaton.initial_state,
        "final_states": [state for state in automaton.states if state in automaton.final_states],
        "transitions": transitions,
        "epsilon": epsilon,
    }
    safe_layout = {
        state: {"x": float(point["x"]), "y": float(point["y"])}
        for state, point in (layout or {}).items()
        if state in automaton.states and "x" in point and "y" in point
    }
    revision_data = json.dumps({"model": model, "layout": safe_layout}, sort_keys=True)
    revision = hashlib.sha256(revision_data.encode("utf-8")).hexdigest()
    return _EDITOR(
        model=model,
        layout=safe_layout,
        dark_mode=dark_mode,
        revision=revision,
        height=700,
        default=None,
        key="automata_graph_editor",
    )
