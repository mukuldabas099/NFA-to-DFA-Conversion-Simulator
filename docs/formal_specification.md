# Formal specification

## Ordinary NFA

An NFA is a five-tuple `N = (Q, Σ, δ, q0, F)`:

- `Q` is a finite, non-empty set of states.
- `Σ` is a finite, non-empty input alphabet of single, non-whitespace characters.
- `δ: Q × Σ -> P(Q)` maps each state and symbol to a set of destination states.
- `q0 ∈ Q` is the initial state.
- `F ⊆ Q` is the set of accepting states.

A transition row omitted from the input is interpreted as the empty destination set. The ordinary-NFA model does not treat epsilon as an input symbol.

## Epsilon-NFA

An epsilon-NFA is `E = (Q, Σ, δ, q0, F)`, where `δ: Q × (Σ ∪ {ε}) -> P(Q)`. The symbol `ε` labels a transition that consumes no input and is excluded from `Σ`.

For `S ⊆ Q`, `ε-closure(S)` is the least set containing `S` and every state reachable from a state in `S` using zero or more epsilon transitions. The active set after consuming input symbol `a` from active set `S` is:

`ε-closure(∪{δ(q,a) | q ∈ S})`.

The initial active set is `ε-closure({q0})`. Acceptance requires that the active set after the full input intersects `F`.

## Equivalent DFA by subset construction

For an ordinary NFA, the DFA start subset is `{q0}` and `δ'(S,a) = ∪{δ(q,a) | q ∈ S}`. For an epsilon-NFA:

- `q0' = ε-closure({q0})`.
- `δ'(S,a) = ε-closure(∪{δ(q,a) | q ∈ S})`.
- `F' = {S | S ∩ F ≠ ∅}`.

Only reachable subsets are constructed. If the empty set is reached, it is retained and self-loops on all symbols, making the generated DFA complete.

For every prefix `w`, the current DFA subset equals the set of all states the source machine can occupy after consuming `w`, including epsilon closure for epsilon-NFAs. The transition definition preserves this invariant for each next symbol. The accepting-state definition therefore preserves the accepted language.

## DFA minimization

Two reachable DFA states are equivalent when every string leads from both states to the same acceptance result. Partition refinement begins with accepting and non-accepting states, then repeatedly splits each block by the destination-block signature for every input symbol. The final blocks are the minimized states. Unreachable states are removed first. The minimizer accepts complete DFAs, which subset construction produces.

## Project-file format

Projects use UTF-8 JSON with a format identifier, schema version, automaton kind (`nfa` or `epsilon-nfa`), states, alphabet, initial/final states, transition rows, and optional normalized graph coordinates. Loading reconstructs and validates the model before it replaces the active project.
