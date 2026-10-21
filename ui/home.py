"""Overview screen and reusable transition-table formatting."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from core.dfa import DFA
from core.epsilon_nfa import EPSILON, EpsilonNFA
from core.nfa import NFA
from ui.visualization import subset_label


def transition_table(nfa: NFA | EpsilonNFA) -> pd.DataFrame:
    rows = []
    for state in nfa.states:
        row = {"State": state}
        for symbol in nfa.alphabet:
            destinations = nfa.move(state, symbol)
            row[symbol] = "∅" if not destinations else "{" + ", ".join(
                item for item in nfa.states if item in destinations
            ) + "}"
        if isinstance(nfa, EpsilonNFA):
            destinations = nfa.transitions.get((state, EPSILON), frozenset())
            row[EPSILON] = "∅" if not destinations else "{" + ", ".join(
                item for item in nfa.states if item in destinations
            ) + "}"
        rows.append(row)
    return pd.DataFrame(rows)


def dfa_table(dfa: DFA) -> pd.DataFrame:
    names = {state: chr(65 + index) if index < 26 else f"S{index + 1}" for index, state in enumerate(dfa.states)}
    rows = []
    for state in dfa.states:
        row = {
            "DFA State": names[state],
            "NFA subset / merged group": subset_label(state),
            "Initial": "Yes" if state == dfa.initial_state else "",
            "Final": "Yes" if state in dfa.final_states else "",
        }
        for symbol in dfa.alphabet:
            row[symbol] = names[dfa.transitions[state][symbol]]
        rows.append(row)
    return pd.DataFrame(rows)


def render_home(nfa: NFA, state_count: int, dfa_count: int) -> None:
    st.markdown(
        """
        <div class="hero">
          <div class="eyebrow">CSET302 · Milestones 1 and 2 · 2026-27</div>
          <h1>NFA to DFA Conversion Simulator</h1>
        <p>Build ordinary or epsilon-NFAs, inspect reachable subset states, minimize the resulting DFA, edit diagrams, save projects, and step through string execution.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    left, middle, right = st.columns(3)
    left.metric("NFA states", state_count)
    middle.metric("Alphabet symbols", len(nfa.alphabet))
    right.metric("Reachable DFA states", dfa_count)

    st.subheader("Milestone objective")
    st.write(
        "The project specifies and demonstrates a modular simulator for converting a user-defined "
        "nondeterministic finite automaton into an equivalent deterministic finite automaton. "
        "The prototype's conversion is computed from the current NFA with Python sets and dictionaries."
    )
    st.subheader("Sample NFA")
    st.dataframe(transition_table(nfa), width="stretch", hide_index=True)
    st.caption("This example recognizes binary strings containing the substring 01.")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### Working in this prototype")
        st.markdown(
            "- Validated NFA text input and transition parsing\n"
            "- Reachable subset construction with epsilon-closure explanations\n"
            "- NFA and DFA diagrams with a drag-and-drop graph editor\n"
            "- DFA minimization and step-by-step string playback\n"
            "- Project JSON save/load and SVG/DOT diagram export"
        )
    with col2:
        st.markdown("#### Project scope")
        st.markdown(
            "- M1: ordinary NFA conversion, validation, tables, diagrams, and string tests\n"
            "- M2: epsilon-NFAs, project persistence, and diagram export\n"
            "- M2: interactive graph editing, minimized DFAs, and trace playback\n"
            "- All generated views use the active validated project model"
        )
