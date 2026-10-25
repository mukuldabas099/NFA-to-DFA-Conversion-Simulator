"""Partition-refinement minimization for complete deterministic automata."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Hashable

from core.dfa import DFA


@dataclass(frozen=True)
class MinimizationResult:
    dfa: DFA
    equivalence_classes: tuple[frozenset[Hashable], ...]
    original_reachable_count: int


def minimize_dfa(dfa: DFA) -> MinimizationResult:
    """Return an equivalent DFA with unreachable and indistinguishable states merged.

    The input must be complete: every reachable state has exactly one target for
    every alphabet symbol. Subset construction already guarantees this property.
    """
    known_states = set(dfa.states)
    if dfa.initial_state not in known_states:
        raise ValueError("The DFA initial state must be declared.")

    pending = deque([dfa.initial_state])
    reachable: list[Hashable] = []
    reached = {dfa.initial_state}
    while pending:
        state = pending.popleft()
        reachable.append(state)
        state_transitions = dfa.transitions.get(state, {})
        for symbol in dfa.alphabet:
            if symbol not in state_transitions:
                raise ValueError(
                    f"DFA is incomplete: state {state!r} has no transition for {symbol!r}."
                )
            destination = state_transitions[symbol]
            if destination not in known_states:
                raise ValueError(f"DFA transition targets undeclared state {destination!r}.")
            if destination not in reached:
                reached.add(destination)
                pending.append(destination)

    reachable_finals = set(dfa.final_states).intersection(reached)
    nonfinal_block = [state for state in reachable if state not in reachable_finals]
    final_block = [state for state in reachable if state in reachable_finals]
    partitions: list[list[Hashable]] = [
        block for block in (nonfinal_block, final_block) if block
    ]

    while True:
        block_for = {
            state: index
            for index, block in enumerate(partitions)
            for state in block
        }
        refined: list[list[Hashable]] = []
        changed = False
        for block in partitions:
            groups: dict[tuple[int, ...], list[Hashable]] = {}
            for state in block:
                signature = tuple(
                    block_for[dfa.transitions[state][symbol]]
                    for symbol in dfa.alphabet
                )
                groups.setdefault(signature, []).append(state)
            refined.extend(groups.values())
            changed |= len(groups) > 1
        partitions = refined
        if not changed:
            break

    equivalence_classes = tuple(frozenset(block) for block in partitions)
    class_for = {
        state: equivalence_classes[index]
        for index, block in enumerate(partitions)
        for state in block
    }
    minimized_transitions = {
        state_class: {
            symbol: class_for[dfa.transitions[representative][symbol]]
            for symbol in dfa.alphabet
        }
        for state_class, representative in (
            (equivalence_classes[index], block[0])
            for index, block in enumerate(partitions)
        )
    }
    minimized = DFA(
        states=equivalence_classes,
        alphabet=dfa.alphabet,
        initial_state=class_for[dfa.initial_state],
        final_states=frozenset(
            state_class
            for state_class in equivalence_classes
            if state_class.intersection(reachable_finals)
        ),
        transitions=minimized_transitions,
    )
    return MinimizationResult(minimized, equivalence_classes, len(reachable))
