import pytest
from itertools import product
from xml.etree import ElementTree

from core.dfa import DFA
from core.epsilon_nfa import EPSILON, EpsilonNFA
from core.minimization import minimize_dfa
from core.project_io import dump_project, load_project
from core.subset_construction import subset_construction
from ui.visualization import dfa_to_svg, nfa_to_dot, nfa_to_svg


def test_epsilon_closure_and_subset_conversion_match_execution():
    nfa = EpsilonNFA(
        states=("s", "p", "f"),
        alphabet=("a",),
        initial_state="s",
        final_states=("f",),
        transitions={
            ("s", EPSILON): ("p",),
            ("p", "a"): ("f",),
            ("f", EPSILON): ("p",),
        },
    )
    result = subset_construction(nfa)
    assert nfa.epsilon_closure({"s"}) == frozenset({"s", "p"})
    assert nfa.run("")[1] is False
    assert nfa.run("a")[1] is True
    assert nfa.run("aa")[1] is True
    for value in ("", "a", "aa", "aaa"):
        assert nfa.run(value)[1] is result.dfa.run(value)[1]
    assert result.dfa.initial_state == frozenset({"s", "p"})


def test_minimization_merges_equivalent_states_and_drops_unreachable_states():
    dfa = DFA(
        states=("A", "B", "C", "D"),
        alphabet=("0", "1"),
        initial_state="A",
        final_states=frozenset({"C", "D"}),
        transitions={
            "A": {"0": "B", "1": "C"},
            "B": {"0": "B", "1": "C"},
            "C": {"0": "C", "1": "C"},
            "D": {"0": "D", "1": "D"},
        },
    )
    result = minimize_dfa(dfa)
    assert result.original_reachable_count == 3
    assert len(result.dfa.states) == 2
    assert any(block == frozenset({"A", "B"}) for block in result.equivalence_classes)
    for value in ("", "0", "1", "001", "11010"):
        assert dfa.run(value)[1] is result.dfa.run(value)[1]


def test_minimization_rejects_incomplete_dfa():
    dfa = DFA(("A",), ("0",), "A", frozenset(), {"A": {}})
    with pytest.raises(ValueError, match="incomplete"):
        minimize_dfa(dfa)


def test_minimization_preserves_all_small_two_state_languages():
    states = ("A", "B")
    alphabet = ("0", "1")
    words = [""]
    for length in range(1, 5):
        words.extend("".join(chars) for chars in product(alphabet, repeat=length))
    for destinations in product(states, repeat=len(states) * len(alphabet)):
        transitions = {
            state: {
                symbol: destinations[state_index * len(alphabet) + symbol_index]
                for symbol_index, symbol in enumerate(alphabet)
            }
            for state_index, state in enumerate(states)
        }
        for mask in range(1 << len(states)):
            finals = frozenset(state for index, state in enumerate(states) if mask & (1 << index))
            dfa = DFA(states, alphabet, "A", finals, transitions)
            minimized = minimize_dfa(dfa).dfa
            assert all(dfa.run(word)[1] == minimized.run(word)[1] for word in words)


def test_epsilon_project_round_trip_preserves_layout_and_language():
    nfa = EpsilonNFA(
        ("s", "f"), ("0",), "s", ("f",),
        {("s", EPSILON): ("f",)},
    )
    payload = dump_project(nfa, {"s": {"x": 15, "y": 60}})
    loaded, layout = load_project(payload)
    assert isinstance(loaded, EpsilonNFA)
    assert loaded.run("")[1] is True
    assert layout == {"s": {"x": 15.0, "y": 60.0}}
    assert "epsilon-nfa" in payload


def test_project_loader_rejects_wrong_format_and_version():
    with pytest.raises(ValueError, match="not an Automata"):
        load_project('{"format":"other","version":1}')
    payload = dump_project(EpsilonNFA(("s",), ("0",), "s", (), {}))
    with pytest.raises(ValueError, match="version"):
        load_project(payload.replace('"version": 1', '"version": 99'))


def test_svg_and_dot_exports_include_epsilon_transitions():
    nfa = EpsilonNFA(
        ("s", "f"), ("0",), "s", ("f",),
        {("s", EPSILON): ("f",)},
    )
    dfa = subset_construction(nfa).dfa
    assert "\\u03b5" in nfa_to_dot(nfa)
    nfa_svg = ElementTree.fromstring(nfa_to_svg(nfa))
    dfa_svg = ElementTree.fromstring(dfa_to_svg(minimize_dfa(dfa).dfa))
    assert nfa_svg.tag.endswith("svg")
    assert dfa_svg.tag.endswith("svg")
    assert "ε" in nfa_to_svg(nfa)
