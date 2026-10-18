from core.nfa import NFA
from core.subset_construction import subset_construction


def sample_nfa():
    return NFA(
        states=("q0", "q1", "q2"),
        alphabet=("0", "1"),
        initial_state="q0",
        final_states=("q2",),
        transitions={
            ("q0", "0"): ("q0", "q1"),
            ("q0", "1"): ("q0",),
            ("q1", "1"): ("q2",),
        },
    )


def test_sample_reachable_dfa_and_transition_table():
    result = subset_construction(sample_nfa())
    dfa = result.dfa
    a = frozenset({"q0"})
    b = frozenset({"q0", "q1"})
    c = frozenset({"q0", "q2"})
    assert dfa.states == (a, b, c)
    assert dfa.transitions[a] == {"0": b, "1": a}
    assert dfa.transitions[b] == {"0": b, "1": c}
    assert dfa.transitions[c] == {"0": b, "1": a}
    assert dfa.final_states == frozenset({c})


def test_empty_subset_is_created_when_reachable_and_loops():
    nfa = NFA(
        states=("s", "f"),
        alphabet=("a",),
        initial_state="s",
        final_states=("f",),
        transitions={("s", "a"): ("f",)},
    )
    dfa = subset_construction(nfa).dfa
    empty = frozenset()
    assert empty in dfa.states
    assert dfa.transitions[frozenset({"f"})]["a"] == empty
    assert dfa.transitions[empty]["a"] == empty


def test_strings_match_sample_language():
    nfa = sample_nfa()
    dfa = subset_construction(nfa).dfa
    cases = {
        "01": True,
        "001": True,
        "10": False,
        "111": False,
        "0101": True,
        "": False,
    }
    for value, expected in cases.items():
        assert nfa.run(value)[1] is expected
        assert dfa.run(value)[1] is expected


def test_empty_alphabet_destination_does_not_create_duplicate_states():
    nfa = NFA(
        states=("s",),
        alphabet=("0", "1"),
        initial_state="s",
        final_states=(),
        transitions={("s", "0"): ("s",)},
    )
    result = subset_construction(nfa).dfa
    empty = frozenset()
    assert len(result.states) == 2
    assert result.transitions[empty] == {"0": empty, "1": empty}
