import pytest

from app import _apply_editor_payload, sample_nfa
from core.epsilon_nfa import EpsilonNFA


def test_graph_editor_payload_updates_edges_and_layout():
    current = sample_nfa()
    payload = {
        "states": ["q0", "q1", "q2", "q3"],
        "alphabet": ["0", "1"],
        "initial_state": "q1",
        "final_states": ["q2", "q3"],
        "transitions": [
            {"source": "q1", "symbol": "0", "destination": "q3"},
            {"source": "q3", "symbol": "1", "destination": "q2"},
        ],
        "layout": {"q1": {"x": 25, "y": 60}, "q2": {"x": 110, "y": -10}},
    }
    updated, layout = _apply_editor_payload(current, payload)
    assert updated.initial_state == "q1"
    assert updated.final_states == frozenset({"q2", "q3"})
    assert updated.move("q1", "0") == frozenset({"q3"})
    assert layout == {"q1": {"x": 25.0, "y": 60.0}, "q2": {"x": 100.0, "y": 0.0}}


def test_graph_editor_keeps_epsilon_model_kind_and_rejects_alphabet_changes():
    current = EpsilonNFA(("s", "f"), ("a",), "s", ("f",), {})
    payload = {
        "states": ["s", "f"], "alphabet": ["a"], "initial_state": "s",
        "final_states": ["f"],
        "transitions": [{"source": "s", "symbol": "ε", "destination": "f"}],
        "layout": {},
    }
    updated, _ = _apply_editor_payload(current, payload)
    assert isinstance(updated, EpsilonNFA)
    assert updated.run("")[1]
    payload["alphabet"] = ["b"]
    with pytest.raises(ValueError, match="invalid automaton definition"):
        _apply_editor_payload(current, payload)
