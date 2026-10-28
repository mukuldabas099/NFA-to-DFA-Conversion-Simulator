"""Graphviz DOT renderers for NFA and DFA diagrams."""

from __future__ import annotations

import json
import math
from html import escape
from typing import Hashable, Mapping

from core.dfa import DFA
from core.epsilon_nfa import EPSILON, EpsilonNFA
from core.nfa import NFA


def _q(value: str) -> str:
    return json.dumps(value, ensure_ascii=True)


def _nfa_symbols(nfa: NFA | EpsilonNFA) -> tuple[str, ...]:
    return (*nfa.alphabet, *((EPSILON,) if isinstance(nfa, EpsilonNFA) else ()))


def nfa_to_dot(nfa: NFA | EpsilonNFA, dark_mode: bool = False) -> str:
    graph_background = "#0F172A" if dark_mode else "#f1f7fc"
    node_fill = "#1E293B" if dark_mode else "#eaf4fb"
    node_border = "#60A5FA" if dark_mode else "#2374ab"
    node_text = "#E2E8F0" if dark_mode else "#10233f"
    edge_color = "#AAB7C8" if dark_mode else "#59768d"
    ids = {state: f"n{index}" for index, state in enumerate(nfa.states)}
    lines = [
        "digraph NFA {",
        f"  graph [rankdir=LR, bgcolor={_q(graph_background)}, pad=\"0.25\", nodesep=\"0.55\", ranksep=\"0.75\"];",
        f"  node [shape=circle, style=\"filled\", fillcolor={_q(node_fill)}, color={_q(node_border)}, fontcolor={_q(node_text)}, fontname=\"Arial\", penwidth=1.5, margin=\"0.12\"];",
        f"  edge [color={_q(edge_color)}, fontcolor={_q(edge_color)}, fontname=\"Arial\", arrowsize=0.8];",
        f"  start [shape=point, width=0.12, label=\"\", color={_q(node_border)}];",
    ]
    for state in nfa.states:
        shape = "doublecircle" if state in nfa.final_states else "circle"
        lines.append(f"  {ids[state]} [label={_q(state)}, shape={shape}];")
    lines.append(f"  start -> {ids[nfa.initial_state]} [color={_q(node_border)}];")
    grouped: dict[tuple[str, str], list[str]] = {}
    for (source, symbol), destinations in nfa.transitions.items():
        for destination in destinations:
            grouped.setdefault((source, destination), []).append(symbol)
    for (source, destination), symbols in grouped.items():
        label = ", ".join(symbol for symbol in _nfa_symbols(nfa) if symbol in symbols)
        lines.append(f"  {ids[source]} -> {ids[destination]} [label={_q(label)}];")
    lines.append("}")
    return "\n".join(lines)


def subset_label(subset) -> str:
    """Format NFA subsets and equivalence classes of DFA states."""
    if not subset:
        return "∅"
    if all(isinstance(item, str) for item in subset):
        return "{" + ", ".join(sorted(subset)) + "}"
    members = [subset_label(item) if isinstance(item, (set, frozenset)) else str(item) for item in subset]
    return "{" + ", ".join(sorted(members)) + "}"


def dfa_to_dot(dfa: DFA, dark_mode: bool = False) -> str:
    graph_background = "#0F172A" if dark_mode else "#f1f7fc"
    node_fill = "#1E293B" if dark_mode else "#eaf4fb"
    node_border = "#60A5FA" if dark_mode else "#2374ab"
    node_text = "#E2E8F0" if dark_mode else "#10233f"
    edge_color = "#AAB7C8" if dark_mode else "#59768d"
    ids = {state: f"d{index}" for index, state in enumerate(dfa.states)}
    lines = [
        "digraph DFA {",
        f"  graph [rankdir=LR, bgcolor={_q(graph_background)}, pad=\"0.25\", nodesep=\"0.55\", ranksep=\"0.75\"];",
        f"  node [shape=circle, style=\"filled\", fillcolor={_q(node_fill)}, color={_q(node_border)}, fontcolor={_q(node_text)}, fontname=\"Arial\", penwidth=1.5, margin=\"0.12\"];",
        f"  edge [color={_q(edge_color)}, fontcolor={_q(edge_color)}, fontname=\"Arial\", arrowsize=0.8];",
        f"  start [shape=point, width=0.12, label=\"\", color={_q(node_border)}];",
    ]
    for index, state in enumerate(dfa.states):
        shape = "doublecircle" if state in dfa.final_states else "circle"
        name = chr(65 + index) if index < 26 else f"S{index + 1}"
        label = f"{name}{chr(10)}{subset_label(state)}"
        lines.append(f"  {ids[state]} [label={_q(label)}, shape={shape}];")
    lines.append(f"  start -> {ids[dfa.initial_state]} [color={_q(node_border)}];")
    grouped: dict[tuple[Hashable, Hashable], list[str]] = {}
    for source, symbol_map in dfa.transitions.items():
        for symbol, destination in symbol_map.items():
            grouped.setdefault((source, destination), []).append(symbol)
    for (source, destination), symbols in grouped.items():
        label = ", ".join(symbol for symbol in dfa.alphabet if symbol in symbols)
        lines.append(f"  {ids[source]} -> {ids[destination]} [label={_q(label)}];")
    lines.append("}")
    return "\n".join(lines)


def _svg_diagram(
    states: tuple[Hashable, ...],
    alphabet: tuple[str, ...],
    initial_state: Hashable,
    final_states: frozenset[Hashable],
    transitions: Mapping[Hashable, Mapping[str, Hashable]] | Mapping[tuple[str, str], frozenset[str]],
    state_labels: Mapping[Hashable, tuple[str, ...]],
    *,
    dark_mode: bool = False,
    layout: Mapping[str, Mapping[str, float]] | None = None,
    epsilon_nfa: bool = False,
    transition_relation: bool = False,
) -> str:
    width, height, radius = 960, 540, 30
    bg = "#0F172A" if dark_mode else "#FFFFFF"
    fill = "#1E293B" if dark_mode else "#EAF4FB"
    ink = "#E2E8F0" if dark_mode else "#10233F"
    edge = "#AAB7C8" if dark_mode else "#59768D"
    accent = "#60A5FA" if dark_mode else "#2374AB"
    positions: dict[Hashable, tuple[float, float]] = {}
    layout = layout or {}
    for index, state in enumerate(states):
        if isinstance(state, str) and state in layout:
            x = max(8.0, min(92.0, float(layout[state].get("x", 50))))
            y = max(12.0, min(88.0, float(layout[state].get("y", 50))))
            positions[state] = (80 + x / 100 * (width - 160), 70 + y / 100 * (height - 140))
        else:
            angle = (2 * math.pi * index / max(1, len(states))) - math.pi / 2
            positions[state] = (width / 2 + min(330, 46 * len(states)) * math.cos(angle),
                                height / 2 + min(175, 25 * len(states)) * math.sin(angle))

    grouped: dict[tuple[Hashable, Hashable], list[str]] = {}
    if transition_relation:
        for (source, symbol), destinations in transitions.items():
            for destination in destinations:
                grouped.setdefault((source, destination), []).append(symbol)
        edge_symbols = (*alphabet, EPSILON) if epsilon_nfa else alphabet
    else:
        for source, symbol_map in transitions.items():
            for symbol, destination in symbol_map.items():
                grouped.setdefault((source, destination), []).append(symbol)
        edge_symbols = alphabet

    items = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="Automaton transition diagram">',
        f'<rect width="{width}" height="{height}" fill="{bg}"/>',
        f'<defs><marker id="arrow" markerWidth="10" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L9,4 L0,8 z" fill="{edge}"/></marker></defs>',
    ]
    for edge_index, ((source, destination), symbols) in enumerate(grouped.items()):
        x1, y1 = positions[source]
        x2, y2 = positions[destination]
        label = ", ".join(symbol for symbol in edge_symbols if symbol in symbols)
        if source == destination:
            path = f"M{x1 - 17:.1f},{y1 - 24:.1f} C{x1 - 58:.1f},{y1 - 83:.1f} {x1 + 58:.1f},{y1 - 83:.1f} {x1 + 17:.1f},{y1 - 24:.1f}"
            lx, ly = x1, y1 - 75
        else:
            dx, dy = x2 - x1, y2 - y1
            distance = max(1.0, math.hypot(dx, dy))
            ux, uy = dx / distance, dy / distance
            sx, sy = x1 + ux * radius, y1 + uy * radius
            ex, ey = x2 - ux * (radius + 5), y2 - uy * (radius + 5)
            bend = 20 if edge_index % 2 == 0 else -20
            cx, cy = (sx + ex) / 2 - uy * bend, (sy + ey) / 2 + ux * bend
            path = f"M{sx:.1f},{sy:.1f} Q{cx:.1f},{cy:.1f} {ex:.1f},{ey:.1f}"
            lx, ly = (sx + 2 * cx + ex) / 4, (sy + 2 * cy + ey) / 4 - 5
        items.append(f'<path d="{path}" fill="none" stroke="{edge}" stroke-width="2" marker-end="url(#arrow)"/>')
        items.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-family="Arial,sans-serif" font-size="15" fill="{edge}">{escape(label)}</text>')

    for state in states:
        x, y = positions[state]
        if state == initial_state:
            items.append(f'<path d="M{x - 60:.1f},{y:.1f} L{x - radius - 4:.1f},{y:.1f}" fill="none" stroke="{accent}" stroke-width="2.5" marker-end="url(#arrow)"/>')
        items.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius}" fill="{fill}" stroke="{accent}" stroke-width="2.5"/>')
        if state in final_states:
            items.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{radius - 5}" fill="none" stroke="{accent}" stroke-width="1.6"/>')
        labels = state_labels[state]
        top = y - (len(labels) - 1) * 8
        for line_index, line in enumerate(labels):
            items.append(f'<text x="{x:.1f}" y="{top + line_index * 16 + 5:.1f}" text-anchor="middle" font-family="Arial,sans-serif" font-size="13" fill="{ink}">{escape(line)}</text>')
    items.append("</svg>")
    return "\n".join(items)


def nfa_to_svg(
    nfa: NFA | EpsilonNFA,
    dark_mode: bool = False,
    layout: Mapping[str, Mapping[str, float]] | None = None,
) -> str:
    return _svg_diagram(
        states=nfa.states,
        alphabet=_nfa_symbols(nfa),
        initial_state=nfa.initial_state,
        final_states=nfa.final_states,
        transitions=nfa.transitions,
        state_labels={state: (state,) for state in nfa.states},
        dark_mode=dark_mode,
        layout=layout,
        epsilon_nfa=isinstance(nfa, EpsilonNFA),
        transition_relation=True,
    )


def dfa_to_svg(dfa: DFA, dark_mode: bool = False) -> str:
    labels = {
        state: (
            chr(65 + index) if index < 26 else f"S{index + 1}",
            subset_label(state),
        )
        for index, state in enumerate(dfa.states)
    }
    return _svg_diagram(
        states=dfa.states,
        alphabet=dfa.alphabet,
        initial_state=dfa.initial_state,
        final_states=dfa.final_states,
        transitions=dfa.transitions,
        state_labels=labels,
        dark_mode=dark_mode,
    )
