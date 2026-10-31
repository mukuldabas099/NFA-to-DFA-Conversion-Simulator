# Validation examples and test cases

## M1 sample NFA

- States: `{q0, q1, q2}`
- Alphabet: `{0, 1}`
- Initial state: `q0`
- Final states: `{q2}`

| State | 0 | 1 |
|---|---|---|
| q0 | {q0,q1} | {q0} |
| q1 | ∅ | {q2} |
| q2 | ∅ | ∅ |

The reachable DFA subsets are `A={q0}`, `B={q0,q1}`, and `C={q0,q2}`. Its transitions are `A: 0->B, 1->A`; `B: 0->B, 1->C`; `C: 0->B, 1->A`. Only C is accepting.

| Input | Expected | Reason |
|---|---|---|
| 01 | Accepted | Contains substring 01. |
| 001 | Accepted | Ends in 01. |
| 10 | Rejected | No 01 occurs. |
| 111 | Rejected | No 01 occurs. |
| 0101 | Accepted | Contains 01. |
| Empty string | Rejected | Initial subset is not final. |

## M2 epsilon-NFA example

States `{s,p,f}`, alphabet `{a}`, initial state `s`, final state `f`:

~~~text
s,ε -> p
p,a -> f
f,ε -> p
~~~

The initial DFA subset is `{s,p}`. On `a`, the raw destination is `{f}` and epsilon closure yields `{f,p}`. The epsilon cycle terminates because closure tracks visited states. The NFA and generated DFA accept `a`, `aa`, and longer non-empty strings, but reject the empty string.

## Automated cases

- Ordinary sample conversion and transition table remain unchanged.
- Reachable empty subsets are retained and self-loop.
- Epsilon closure follows chains and cycles; conversion applies it initially and after symbols.
- NFA and DFA agree on tested strings for both ordinary and epsilon-NFA models.
- DFA minimization merges equivalent states, drops unreachable states, and rejects incomplete transition maps.
- Project JSON round-trips ordinary and epsilon-NFA models plus graph positions; invalid formats and versions are rejected.
- SVG/DOT exports include epsilon edges and valid DFA diagrams.
- Malformed transitions, unknown destinations/symbols, and multi-character alphabet entries are rejected.

Run with `python -m pytest -q tests`.

## Manual UI acceptance checklist

- Select Epsilon-NFA and enter `ε` rows; confirm conversion steps show closure.
- Drag a state, add/delete an edge, change initial/final flags, and apply changes.
- Download the project JSON and upload it in a fresh session; verify states and layout.
- Download both SVG and DOT files for an NFA and generated DFA.
- Minimize the DFA and compare its acceptance result on representative strings.
- Use the playback slider and Play button to inspect each consumed prefix.
