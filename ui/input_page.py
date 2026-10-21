"""NFA text-format parser and editing screen."""

from __future__ import annotations

import streamlit as st

from core.input_parser import parse_transition_text, split_tokens
from core.epsilon_nfa import EpsilonNFA
from core.nfa import NFA


def render_input_page() -> None:
    st.title("NFA Input")
    st.write("Define an ordinary NFA or an epsilon-NFA. Each input symbol is one visible character; missing transitions mean no destination.")
    kind = st.radio(
        "Automaton model",
        ("Ordinary NFA", "Epsilon-NFA"),
        horizontal=True,
        key="automaton_kind",
    )
    if kind == "Epsilon-NFA":
        st.info("Use ε as the transition symbol for moves that consume no input. Do not include ε in the input alphabet.")
    else:
        st.info("Use only declared input symbols in transitions. Select Epsilon-NFA to add ε-moves.")

    defaults = {
        "states_text": "q0 q1 q2",
        "alphabet_text": "0 1",
        "initial_text": "q0",
        "finals_text": "q2",
        "transitions_text": "q0,0 -> q0 q1\nq0,1 -> q0\nq1,0 -> -\nq1,1 -> q2\nq2,0 -> -\nq2,1 -> -",
    }
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)

    with st.form("nfa_editor"):
        states_text = st.text_input("States (space or comma separated)", key="states_text")
        alphabet_text = st.text_input("Alphabet (single characters)", key="alphabet_text")
        initial_text = st.text_input("Initial state", key="initial_text")
        finals_text = st.text_input("Final states (space or comma separated)", key="finals_text")
        transitions_text = st.text_area(
            "Transitions - one row per source and symbol",
            key="transitions_text",
            height=210,
            help="Syntax: q0,0 -> q0 q1. Use - for an empty destination set. A missing row is also treated as empty.",
        )
        submitted = st.form_submit_button("Validate and use this NFA", type="primary")

    if submitted:
        try:
            states = split_tokens(states_text)
            alphabet = split_tokens(alphabet_text)
            initial_parts = split_tokens(initial_text)
            if len(initial_parts) != 1:
                raise ValueError("Enter exactly one initial state.")
            automaton_class = EpsilonNFA if kind == "Epsilon-NFA" else NFA
            nfa = automaton_class(
                states=states,
                alphabet=alphabet,
                initial_state=initial_parts[0],
                final_states=split_tokens(finals_text),
                transitions=parse_transition_text(transitions_text),
            )
            st.session_state["nfa"] = nfa
            st.success(f"Valid {kind} saved: {len(nfa.states)} states, {len(nfa.alphabet)} input symbols.")
        except ValueError as error:
            st.error(str(error))

    nfa = st.session_state.get("nfa")
    if nfa is not None:
        st.subheader("Current NFA")
        st.write(
            f"Q = {{{', '.join(nfa.states)}}},  "
            f"Σ = {{{', '.join(nfa.alphabet)}}},  "
            f"q0 = {nfa.initial_state},  "
            f"F = {{{', '.join(sorted(nfa.final_states))}}}"
        )
        st.caption("The saved automaton is used by conversion, editing, diagrams, tables, minimization, persistence, and string playback.")
