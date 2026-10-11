# Problem definition and completed scope

## Context

Nondeterministic finite automata compactly describe regular languages, but branching transitions can make execution difficult to trace. Subset construction produces an equivalent DFA whose states represent active-state sets. Epsilon-NFAs add transitions that consume no input and are converted by epsilon closure.

## Problem statement

Build a local educational simulator that validates ordinary and epsilon-NFA models, constructs equivalent reachable DFAs, explains each transition, supports diagram editing and export, minimizes generated DFAs, preserves projects between sessions, and displays string execution step by step.

## Objectives

1. Specify ordinary-NFA, epsilon-NFA, and DFA models.
2. Keep validation and conversion independent of the Streamlit UI.
3. Construct canonical reachable subsets and avoid duplicate states.
4. Explain transition unions and epsilon-closure steps.
5. Minimize generated complete DFAs by partition refinement.
6. Support drag-and-drop graph editing, JSON project save/load, and SVG/DOT export.
7. Play string execution one prefix at a time and verify results against the generated DFA.

## Scope

M1 provides ordinary-NFA input, validation, subset construction, trace, tables, diagrams, and string testing. M2 adds a separately selected epsilon-NFA mode, epsilon closure, a graph editor, versioned project JSON, SVG/DOT diagram downloads, DFA minimization, and string playback. Input symbols remain single non-whitespace characters. Arbitrary-machine equivalence checking and larger alphabets are outside the implemented scope.

## Success criteria

- The original sample has the expected three reachable DFA states and transition table.
- Ordinary and epsilon-NFA executions agree with their generated DFA on tested strings.
- Epsilon closure handles cycles and closure before the first symbol and after each symbol.
- The minimizer preserves language, removes unreachable states, and merges equivalent states.
- JSON projects validate on load and round-trip the model and graph layout.
- SVG and DOT exports describe the active NFA/DFA models.
- Invalid declarations yield visible errors and do not replace the last valid model.
