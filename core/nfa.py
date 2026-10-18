"""Validated ordinary (no epsilon transitions) nondeterministic finite automata."""

from __future__ import annotations

from collections.abc import Iterable, Mapping


class NFA:
    """An NFA whose alphabet consists of single-character input symbols.

    Missing transition entries mean the empty destination set. Repeated
    destinations are normalized, and transitions are stored as frozensets.
    """

    def __init__(
        self,
        states: Iterable[str],
        alphabet: Iterable[str],
        initial_state: str,
        final_states: Iterable[str],
        transitions: Mapping[tuple[str, str], Iterable[str]],
    ) -> None:
        self.states = tuple(states)
        self.alphabet = tuple(alphabet)
        self.initial_state = initial_state
        self.final_states = frozenset(final_states)

        if not self.states or any(not item for item in self.states):
            raise ValueError("At least one non-empty state name is required.")
        if len(set(self.states)) != len(self.states):
            raise ValueError("State names must be unique.")
        if not self.alphabet:
            raise ValueError("At least one input symbol is required.")
        if len(set(self.alphabet)) != len(self.alphabet):
            raise ValueError("Input symbols must be unique.")
        if any(
            len(symbol) != 1 or symbol.isspace() or symbol in {"ε", "ϵ"}
            for symbol in self.alphabet
        ):
            raise ValueError("Each alphabet symbol must be one non-whitespace character.")
        if initial_state not in self.states:
            raise ValueError("The initial state must be one of the declared states.")
        if not self.final_states.issubset(self.states):
            raise ValueError("Every final state must be one of the declared states.")

        normalized: dict[tuple[str, str], frozenset[str]] = {}
        for (source, symbol), destinations in transitions.items():
            if source not in self.states:
                raise ValueError(f"Transition source {source!r} is not a declared state.")
            if symbol not in self.alphabet:
                raise ValueError(f"Transition symbol {symbol!r} is not in the alphabet.")
            destination_set = frozenset(destinations)
            unknown = destination_set.difference(self.states)
            if unknown:
                raise ValueError(f"Unknown destination state(s): {', '.join(sorted(unknown))}.")
            normalized[(source, symbol)] = destination_set
        self.transitions = normalized

    def move(self, state: str, symbol: str) -> frozenset[str]:
        """Return the NFA destination set for one state and one symbol."""
        if state not in self.states:
            raise ValueError(f"Unknown state: {state}")
        if symbol not in self.alphabet:
            raise ValueError(f"Unknown input symbol: {symbol}")
        return self.transitions.get((state, symbol), frozenset())

    def run(self, input_string: str) -> tuple[list[frozenset[str]], bool]:
        """Return active state sets after each prefix and the acceptance result."""
        active = frozenset({self.initial_state})
        trace = [active]
        for symbol in input_string:
            if symbol not in self.alphabet:
                raise ValueError(f"Input contains symbol {symbol!r} outside the alphabet.")
            active = frozenset(
                destination
                for state in active
                for destination in self.move(state, symbol)
            )
            trace.append(active)
        return trace, bool(active.intersection(self.final_states))
