import pytest

from core.nfa import NFA


def test_rejects_epsilon_like_multi_character_symbol():
    with pytest.raises(ValueError, match="one non-whitespace character"):
        NFA(("q0",), ("eps",), "q0", (), {})


def test_rejects_epsilon_transition_marker_as_alphabet_symbol():
    with pytest.raises(ValueError, match="one non-whitespace character"):
        NFA(("q0",), ("ε",), "q0", (), {})


def test_rejects_unknown_destination():
    with pytest.raises(ValueError, match="Unknown destination"):
        NFA(("q0",), ("0",), "q0", (), {("q0", "0"): ("q9",)})


def test_rejects_unknown_input_symbol():
    nfa = NFA(("q0",), ("0",), "q0", (), {})
    with pytest.raises(ValueError, match="outside the alphabet"):
        nfa.run("1")
