"""Streamlit entry point for the NFA-to-DFA subset construction simulator."""

from __future__ import annotations

import json
import math
import time
from hashlib import sha256
from typing import Hashable

import pandas as pd
import streamlit as st

from core.epsilon_nfa import EPSILON, EpsilonNFA
from core.nfa import NFA
from core.minimization import minimize_dfa
from core.project_io import dump_project, load_project
from core.subset_construction import subset_construction
from ui.home import dfa_table, render_home, transition_table
from ui.graph_editor import automata_graph_editor
from ui.input_page import render_input_page
from ui.styles import get_app_css
from ui.visualization import dfa_to_dot, dfa_to_svg, nfa_to_dot, nfa_to_svg, subset_label


def sample_nfa() -> NFA:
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


def _state_name_map(states: tuple[Hashable, ...]) -> dict[Hashable, str]:
    return {
        state: chr(65 + index) if index < 26 else f"S{index + 1}"
        for index, state in enumerate(states)
    }


def _transition_text(automaton: NFA | EpsilonNFA) -> str:
    symbols = (*automaton.alphabet, *((EPSILON,) if isinstance(automaton, EpsilonNFA) else ()))
    rows = []
    for state in automaton.states:
        for symbol in symbols:
            key = (state, symbol)
            if key not in automaton.transitions:
                continue
            destinations = automaton.transitions[key]
            target = " ".join(item for item in automaton.states if item in destinations) or "-"
            rows.append(f"{state},{symbol} -> {target}")
    return "\n".join(rows)


def _store_automaton(
    automaton: NFA | EpsilonNFA,
    layout: dict[str, dict[str, float]] | None = None,
    *,
    update_form: bool = False,
) -> None:
    st.session_state["nfa"] = automaton
    st.session_state["automaton_kind"] = "Epsilon-NFA" if isinstance(automaton, EpsilonNFA) else "Ordinary NFA"
    current_layout = st.session_state.get("graph_layout", {})
    if layout is not None:
        current_layout = layout
    st.session_state["graph_layout"] = {
        state: point for state, point in current_layout.items() if state in automaton.states
    }
    if update_form:
        st.session_state["states_text"] = " ".join(automaton.states)
        st.session_state["alphabet_text"] = " ".join(automaton.alphabet)
        st.session_state["initial_text"] = automaton.initial_state
        st.session_state["finals_text"] = " ".join(
            state for state in automaton.states if state in automaton.final_states
        )
        st.session_state["transitions_text"] = _transition_text(automaton)


def _apply_editor_payload(
    current: NFA | EpsilonNFA,
    payload: dict,
) -> tuple[NFA | EpsilonNFA, dict[str, dict[str, float]]]:
    states = payload.get("states")
    alphabet = payload.get("alphabet")
    finals = payload.get("final_states")
    initial = payload.get("initial_state")
    rows = payload.get("transitions")
    if (
        not isinstance(states, list)
        or not all(isinstance(item, str) and item.strip() for item in states)
        or not isinstance(alphabet, list)
        or not all(isinstance(item, str) for item in alphabet)
        or alphabet != list(current.alphabet)
        or not isinstance(finals, list)
        or not all(isinstance(item, str) for item in finals)
        or not isinstance(initial, str)
        or not isinstance(rows, list)
    ):
        raise ValueError("The graph editor returned an invalid automaton definition.")
    transitions: dict[tuple[str, str], set[str]] = {}
    for row in rows:
        if not isinstance(row, dict) or not all(
            isinstance(row.get(key), str) for key in ("source", "symbol", "destination")
        ):
            raise ValueError("The graph editor returned an invalid transition.")
        transitions.setdefault((row["source"], row["symbol"]), set()).add(row["destination"])
    transition_map = {key: frozenset(value) for key, value in transitions.items()}
    model_class = EpsilonNFA if isinstance(current, EpsilonNFA) else NFA
    updated = model_class(states, alphabet, initial, finals, transition_map)

    raw_layout = payload.get("layout", {})
    safe_layout: dict[str, dict[str, float]] = {}
    if isinstance(raw_layout, dict):
        for state, point in raw_layout.items():
            if state not in updated.states or not isinstance(point, dict):
                continue
            try:
                x, y = float(point["x"]), float(point["y"])
            except (KeyError, TypeError, ValueError):
                continue
            if math.isfinite(x) and math.isfinite(y):
                safe_layout[state] = {
                    "x": max(0.0, min(100.0, x)),
                    "y": max(0.0, min(100.0, y)),
                }
    return updated, safe_layout


def _download_diagram(dot: str, svg: str, stem: str) -> None:
    left, right = st.columns(2)
    with left:
        st.download_button(
            "Download SVG diagram",
            svg,
            file_name=f"{stem}.svg",
            mime="image/svg+xml",
            use_container_width=True,
        )
    with right:
        st.download_button(
            "Download Graphviz DOT",
            dot,
            file_name=f"{stem}.dot",
            mime="text/vnd.graphviz",
            use_container_width=True,
        )


def main() -> None:
    st.set_page_config(
        page_title="NFA to DFA Simulator | CSET302",
        page_icon="◉",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    dark_mode = st.context.theme.type == "dark"
    st.markdown(get_app_css(dark_mode), unsafe_allow_html=True)
    st.session_state.setdefault("nfa", sample_nfa())
    st.session_state.setdefault("automaton_kind", "Ordinary NFA")
    st.session_state.setdefault("graph_layout", {})
    nfa: NFA | EpsilonNFA = st.session_state["nfa"]
    conversion = subset_construction(nfa)
    dfa = conversion.dfa

    with st.sidebar:
        st.markdown("## Automata Lab")
        st.caption("CSET302 · Bennett University")
        page = st.radio(
            "Navigate",
            (
                "Home / Project Overview",
                "NFA Input",
                "Graph Editor",
                "NFA Visualization",
                "Conversion Process",
                "DFA Transition Table",
                "DFA Visualization",
                "DFA Minimization",
                "String Testing",
                "Project Save / Load",
                "About Project / Team",
            ),
            label_visibility="collapsed",
        )
        st.divider()
        st.caption("Milestones 1 and 2 · complete feature set")
        st.caption("Active model: " + ("epsilon-NFA" if isinstance(nfa, EpsilonNFA) else "ordinary NFA"))

    if page == "Home / Project Overview":
        render_home(nfa, len(nfa.states), len(dfa.states))
    elif page == "NFA Input":
        render_input_page()
    elif page == "Graph Editor":
        st.title("Drag-and-Drop Graph Editor")
        st.caption("Move states, add or remove transitions, change initial/final states, and apply the graph to the active project.")
        graph_result = automata_graph_editor(
            nfa,
            st.session_state.get("graph_layout", {}),
            dark_mode=dark_mode,
        )
        if isinstance(graph_result, dict):
            fingerprint = sha256(
                json.dumps(graph_result, sort_keys=True, ensure_ascii=False).encode("utf-8")
            ).hexdigest()
            if fingerprint != st.session_state.get("last_editor_payload"):
                st.session_state["last_editor_payload"] = fingerprint
                try:
                    updated, layout = _apply_editor_payload(nfa, graph_result)
                    _store_automaton(updated, layout, update_form=True)
                    st.session_state["editor_notice"] = "Graph changes applied to the active project."
                    st.rerun()
                except (TypeError, ValueError) as error:
                    st.error(str(error))
        notice = st.session_state.pop("editor_notice", None)
        if notice:
            st.success(notice)
    elif page == "NFA Visualization":
        st.title("NFA Visualization")
        st.caption("The diagram and transition table are generated from the active model.")
        st.graphviz_chart(nfa_to_dot(nfa, dark_mode=dark_mode), width="stretch")
        _download_diagram(
            nfa_to_dot(nfa, dark_mode=dark_mode),
            nfa_to_svg(
                nfa,
                dark_mode=dark_mode,
                layout=st.session_state.get("graph_layout", {}),
            ),
            "nfa_diagram",
        )
        st.dataframe(transition_table(nfa), width="stretch", hide_index=True)
    elif page == "Conversion Process":
        st.title("Conversion Process")
        if isinstance(nfa, EpsilonNFA):
            st.write("The start subset is ε-closure({q0}). For each input symbol, the engine unions destinations and then applies ε-closure before storing the DFA transition.")
        else:
            st.write("Each row applies δ'(S, a) = union of δ(q, a) for q in S. Newly discovered subsets enter the work queue once.")
        names = _state_name_map(dfa.states)
        for step_number, step in enumerate(conversion.steps, start=1):
            source_name = names[step.source]
            target_name = names[step.target]
            contributions = "; ".join(
                f"δ({state}, {step.symbol}) = {subset_label(destinations)}"
                for state, destinations in step.per_state_destinations
            ) or "No NFA states contribute"
            status = "new subset" if step.is_new_state else "already discovered"
            with st.expander(
                f"Step {step_number}: {source_name} on {step.symbol} -> {target_name} ({status})",
                expanded=step_number == 1,
            ):
                st.write(f"Current subset: {subset_label(step.source)}")
                st.write(contributions)
                if isinstance(nfa, EpsilonNFA) and step.raw_destination != step.target:
                    st.write(f"After {step.symbol}, before ε-closure: {subset_label(step.raw_destination)}")
                    st.write(f"After ε-closure: {subset_label(step.target)}")
                st.write(f"Union: {subset_label(step.target)}")
        st.success(f"Complete: {len(dfa.states)} reachable subset states and {len(conversion.steps)} transition calculations.")
    elif page == "DFA Transition Table":
        st.title("DFA Transition Table")
        st.caption("State names follow breadth-first discovery order; the column lists each NFA subset or merged group.")
        st.dataframe(dfa_table(dfa), width="stretch", hide_index=True)
        st.markdown(
            f"Initial subset: **{subset_label(dfa.initial_state)}**  \n"
            + "Final subsets: **"
            + (", ".join(subset_label(state) for state in dfa.final_states) or "none")
            + "**"
        )
    elif page == "DFA Visualization":
        st.title("DFA Visualization")
        st.caption("Each DFA node is one reachable subset of NFA states.")
        st.graphviz_chart(dfa_to_dot(dfa, dark_mode=dark_mode), width="stretch")
        _download_diagram(
            dfa_to_dot(dfa, dark_mode=dark_mode),
            dfa_to_svg(dfa, dark_mode=dark_mode),
            "dfa_diagram",
        )
        st.dataframe(dfa_table(dfa), width="stretch", hide_index=True)
    elif page == "DFA Minimization":
        st.title("DFA Minimization")
        st.write("Partition refinement removes unreachable states and merges states that accept the same continuations.")
        try:
            minimized = minimize_dfa(dfa)
            min_dfa = minimized.dfa
            before, after, saved = st.columns(3)
            before.metric("Reachable DFA states", minimized.original_reachable_count)
            after.metric("Minimized states", len(min_dfa.states))
            saved.metric("States merged or removed", minimized.original_reachable_count - len(min_dfa.states))
            st.subheader("Equivalence classes")
            st.dataframe(
                pd.DataFrame([
                    {"Minimized state": chr(65 + index) if index < 26 else f"S{index + 1}",
                     "Original DFA states": ", ".join(sorted(_state_name_map(dfa.states)[member] for member in block)),
                     "Final": "Yes" if block in min_dfa.final_states else ""}
                    for index, block in enumerate(minimized.equivalence_classes)
                ]),
                width="stretch",
                hide_index=True,
            )
            st.graphviz_chart(dfa_to_dot(min_dfa, dark_mode=dark_mode), width="stretch")
            _download_diagram(
                dfa_to_dot(min_dfa, dark_mode=dark_mode),
                dfa_to_svg(min_dfa, dark_mode=dark_mode),
                "minimized_dfa",
            )
            st.dataframe(dfa_table(min_dfa), width="stretch", hide_index=True)
            st.success("Minimization preserves the accepted language.")
        except ValueError as error:
            st.error(f"This DFA cannot be minimized: {error}")
    elif page == "String Testing":
        st.title("String Testing and Playback")
        value = st.text_input("Input string", value="01", placeholder="For example: 0101", key="tested_string")
        try:
            nfa_path, nfa_accepted = nfa.run(value)
            dfa_path, dfa_accepted = dfa.run(value)
        except ValueError as error:
            st.error(str(error))
            st.caption("Each input symbol is one visible character from the active alphabet.")
            return

        if st.session_state.get("last_tested_string") != value:
            st.session_state["last_tested_string"] = value
            st.session_state["test_step"] = 0
        dfa_names = _state_name_map(dfa.states)
        st.caption("Move the slider to inspect a prefix, or play the full execution trace.")
        if st.button("Play execution", type="primary", disabled=len(value) > 120):
            playback = st.empty()
            progress = st.progress(0.0)
            for index in range(len(value) + 1):
                consumed = value[:index] or "(empty prefix)"
                playback.markdown(
                    f"**Step {index} of {len(value)}** · consumed: `{consumed}`  \n"
                    f"NFA active set: `{subset_label(nfa_path[index])}`  \n"
                    f"DFA state: `{dfa_names[dfa_path[index]]}`"
                )
                progress.progress(index / max(1, len(value)))
                time.sleep(0.12)
        elif len(value) > 120:
            st.caption("Playback is disabled for strings longer than 120 symbols; the slider and complete trace remain available.")

        step = st.slider("Execution step (symbols consumed)", 0, len(value), key="test_step")
        st.progress(step / max(1, len(value)))
        consumed = value[:step] or "(empty prefix)"
        col_nfa, col_dfa = st.columns(2)
        with col_nfa:
            st.metric("NFA at this step", "Accepting" if nfa_path[step].intersection(nfa.final_states) else "Not accepting")
            st.write(f"Consumed prefix: {consumed}")
            st.write(f"Active state set: {subset_label(nfa_path[step])}")
        with col_dfa:
            st.metric("DFA at this step", "Accepting" if dfa_path[step] in dfa.final_states else "Not accepting")
            st.write(f"Consumed prefix: {consumed}")
            st.write(f"Current DFA state: {dfa_names[dfa_path[step]]}")

        if nfa_accepted == dfa_accepted:
            st.success(f"Full string: {'accepted' if nfa_accepted else 'rejected'} by both machines.")
        else:
            st.error("The machines disagree; inspect the conversion process.")
        trace_rows = [
            {
                "Step": index,
                "Consumed prefix": value[:index] or "ε",
                "NFA active states": subset_label(nfa_path[index]),
                "DFA state": dfa_names[dfa_path[index]],
                "Accepting": "Yes" if nfa_path[index].intersection(nfa.final_states) else "No",
            }
            for index in range(len(value) + 1)
        ]
        st.dataframe(pd.DataFrame(trace_rows), width="stretch", hide_index=True)
        st.caption("Leave the field blank to test the empty input string.")
    elif page == "Project Save / Load":
        st.title("Project Save / Load")
        notice = st.session_state.pop("project_notice", None)
        if notice:
            st.success(notice)
        st.write("Save the active NFA project as a portable JSON file, including the model type and graph layout. Upload that file later to resume work.")
        project_text = dump_project(nfa, st.session_state.get("graph_layout", {}))
        st.download_button(
            "Download project JSON",
            project_text,
            file_name="automata_project.json",
            mime="application/json",
            type="primary",
        )
        uploaded = st.file_uploader("Load a saved project", type=("json",), key="project_upload")
        if st.button("Load uploaded project", disabled=uploaded is None):
            try:
                raw = uploaded.getvalue()
                if len(raw) > 5 * 1024 * 1024:
                    raise ValueError("Project files must be smaller than 5 MB.")
                loaded, layout = load_project(raw.decode("utf-8-sig"))
                _store_automaton(loaded, layout, update_form=True)
                st.session_state["project_notice"] = f"Loaded {len(loaded.states)} states from the project file."
                st.rerun()
            except (UnicodeDecodeError, ValueError) as error:
                st.error(f"Could not load project: {error}")
        with st.expander("Project file preview"):
            st.code(project_text, language="json")
    elif page == "About Project / Team":
        st.title("About Project / Team")
        st.write("Bennett University · School of Computer Science and Engineering")
        st.write("CSET302 - Automata Theory and Computability · Academic Session 2026-27")
        st.subheader("Team members and planned responsibilities")
        st.dataframe(
            [
    {
        "Member": "Mukul Dabas",
        "ID": "S24CSEU2497",
        "Planned responsibility": "Project architecture, subset construction algorithm, NFA-to-DFA integration"
    },
    {
        "Member": "Abhinav Singh",
        "ID": "S24CSEU0907",
        "Planned responsibility": "NFA model implementation, input processing, epsilon closure computation, backend"
    },
    {
        "Member": "Ketenshu Chaudhary",
        "ID": "S24CSEU2475",
        "Planned responsibility": "DFA generation, state transitions, transition table construction, DFA minimization"
    },
    {
        "Member": "Shubhangi Singh",
        "ID": "S24CSEU2686",
        "Planned responsibility": "Streamlit UI/UX development, automata visualizations, diagrams"
    }
],
            width="stretch",
            hide_index=True,
        )
        st.subheader("Milestone scope")
        st.write("M1 and M2 software features are implemented: ordinary and epsilon-NFAs, subset construction, minimization, editable diagrams, JSON persistence, SVG/DOT export, transition tables, and string playback.")


if __name__ == "__main__":
    main()
