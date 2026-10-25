"""Validated epsilon-NFA model with epsilon-closure execution."""

from __future__ import annotations

from collections.abc import Iterable, Mapping

EPSILON = "ε"
EPSILON_ALIASES = frozenset({EPSILON, "ϵ"})


class EpsilonNFA:
    """An NFA whose transition relation may include epsilon moves."""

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
            len(symbol) != 1 or symbol.isspace() or symbol in EPSILON_ALIASES
            for symbol in self.alphabet
        ):
            raise ValueError("Each alphabet symbol must be one non-whitespace character other than epsilon.")
        if initial_state not in self.states:
            raise ValueError("The initial state must be one of the declared states.")
        if not self.final_states.issubset(self.states):
            raise ValueError("Every final state must be one of the declared states.")

        normalized: dict[tuple[str, str], frozenset[str]] = {}
        for (source, symbol), destinations in transitions.items():
            if source not in self.states:
                raise ValueError(f"Transition source {source!r} is not a declared state.")
            if symbol not in self.alphabet and symbol not in EPSILON_ALIASES:
                raise ValueError(f"Transition symbol {symbol!r} is not in the alphabet or epsilon.")
            symbol = EPSILON if symbol in EPSILON_ALIASES else symbol
            destination_set = frozenset(destinations)
            unknown = destination_set.difference(self.states)
            if unknown:
                raise ValueError(f"Unknown destination state(s): {', '.join(sorted(unknown))}.")
            key = (source, symbol)
            normalized[key] = normalized.get(key, frozenset()) | destination_set
        self.transitions = normalized

    def move(self, state: str, symbol: str) -> frozenset[str]:
        """Return destinations on one alphabet symbol (epsilon excluded)."""
        if state not in self.states:
            raise ValueError(f"Unknown state: {state}")
        if symbol not in self.alphabet:
            raise ValueError(f"Unknown input symbol: {symbol}")
        return self.transitions.get((state, symbol), frozenset())

    def epsilon_closure(self, states: Iterable[str]) -> frozenset[str]:
        """Return all states reachable using zero or more epsilon moves."""
        closure = set(states)
        unknown = closure.difference(self.states)
        if unknown:
            raise ValueError(f"Unknown state(s): {', '.join(sorted(unknown))}.")
        pending = list(closure)
        while pending:
            state = pending.pop()
            for destination in self.transitions.get((state, EPSILON), frozenset()):
                if destination not in closure:
                    closure.add(destination)
                    pending.append(destination)
        return frozenset(closure)

    def run(self, input_string: str) -> tuple[list[frozenset[str]], bool]:
        """Return active-state sets after each input prefix and acceptance."""
        active = self.epsilon_closure({self.initial_state})
        trace = [active]
        for symbol in input_string:
            if symbol not in self.alphabet:
                raise ValueError(f"Input contains symbol {symbol!r} outside the alphabet.")
            reached = {
                destination
                for state in active
                for destination in self.move(state, symbol)
            }
            active = self.epsilon_closure(reached)
            trace.append(active)
        return trace, bool(active.intersection(self.final_states))
