# Conversion and minimization algorithms

## Subset construction for ordinary and epsilon-NFAs

Input: a validated NFA or epsilon-NFA `N = (Q, Σ, δ, q0, F)`.  
Output: the complete DFA over all reachable subsets, plus an ordered explanation trace.

~~~text
SUBSET-CONSTRUCTION(N):
    closure(S) := epsilon-closure(S), if N has epsilon transitions
                  S, otherwise
    start := closure({N.initial})
    discovered := [start]
    queue := [start]
    transitions := empty map

    while queue is not empty:
        S := remove_front(queue)
        for each symbol a in N.alphabet:
            raw := union of N.delta(q, a) for q in S
            T := closure(raw)
            record S, a, contributing destinations, raw, and T
            transitions[S, a] := T
            if T is not discovered:
                add T to discovered and queue

    finals := {S in discovered | S intersects N.finals}
    return DFA(discovered, N.alphabet, start, finals, transitions)
~~~

The empty subset is ordinary: if discovered, it is processed and loops to itself for each symbol. With an epsilon-NFA, closure follows epsilon edges with a visited set, so cycles terminate.

## DFA minimization

1. Traverse from the DFA initial state and discard unreachable states.
2. Partition the reachable states into accepting and non-accepting blocks.
3. For every state, compute the tuple of destination-block indices, in alphabet order.
4. Split blocks by these signatures and repeat until no block splits.
5. Use each stable block as one minimized state; map transitions through the destination block.

Generated DFAs are complete. The minimizer reports an error if an input transition is missing instead of silently changing the machine's language.

## Correctness and complexity

After every consumed prefix, the DFA subset equals the source NFA's active-state set (with epsilon closure where needed). This follows by induction: it holds for the initial subset, and each transition unions every active state's destinations before closing epsilon moves. Final subsets intersecting `F` therefore preserve acceptance.

There are at most `2^|Q|` subsets. Subset construction has worst-case time `O(|Σ| |Q| 2^|Q|)` with straightforward closure and union operations. Partition refinement here is implemented by repeated state signatures; each iteration scans every reachable state and alphabet symbol, and the number of blocks increases until stable. The powerset bound remains the main growth limit.
