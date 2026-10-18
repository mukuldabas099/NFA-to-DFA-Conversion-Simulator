"""Reachable-state subset construction for ordinary NFAs."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import TypeAlias

from core.dfa import DFA
from core.epsilon_nfa import EpsilonNFA
from core.nfa import NFA

Automaton: TypeAlias = NFA | EpsilonNFA


@dataclass(frozen=True)
class ConversionStep:
    source: frozenset[str]
    symbol: str
    per_state_destinations: tuple[tuple[str, frozenset[str]], ...]
    target: frozenset[str]
    is_new_state: bool
    raw_destination: frozenset[str] | None = None


@dataclass(frozen=True)
class ConversionResult:
    dfa: DFA
    steps: tuple[ConversionStep, ...]


def subset_construction(nfa: Automaton) -> ConversionResult:
    """Build a DFA over reachable subsets of an ordinary or epsilon-NFA.

    frozenset is the canonical, hashable representation used for discovered
    subsets. Epsilon-NFAs apply epsilon closure before the first symbol and
    after each symbol. If the empty subset is reached, it is retained as a sink.
    """
    closure = getattr(nfa, "epsilon_closure", frozenset)
    initial = closure({nfa.initial_state})
    discovered = [initial]
    discovered_set = {initial}
    pending = deque([initial])
    transitions: dict[frozenset[str], dict[str, frozenset[str]]] = {}
    steps: list[ConversionStep] = []

    while pending:
        subset = pending.popleft()
        transitions[subset] = {}
        for symbol in nfa.alphabet:
            contributions = tuple(
                (state, nfa.move(state, symbol))
                for state in nfa.states
                if state in subset
            )
            raw_destination = frozenset(
                state
                for _, state_set in contributions
                for state in state_set
            )
            destination = closure(raw_destination)
            is_new = destination not in discovered_set
            transitions[subset][symbol] = destination
            if is_new:
                discovered_set.add(destination)
                discovered.append(destination)
                pending.append(destination)
            steps.append(
                ConversionStep(
                    subset, symbol, contributions, destination, is_new, raw_destination
                )
            )

    final_subsets = frozenset(
        subset
        for subset in discovered
        if subset.intersection(nfa.final_states)
    )
    dfa = DFA(
        tuple(discovered),
        nfa.alphabet,
        initial,
        final_subsets,
        transitions,
    )
    return ConversionResult(dfa, tuple(steps))
