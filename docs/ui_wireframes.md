# UI wireframes and interaction notes (M1 and M2)

The application uses a shared Streamlit shell with theme-aware text, navigation, and controls. The sidebar displays the active automaton type and links to eleven views.

## Navigation

1. Home / Project Overview
2. NFA Input
3. Graph Editor
4. NFA Visualization
5. Conversion Process
6. DFA Transition Table
7. DFA Visualization
8. DFA Minimization
9. String Testing
10. Project Save / Load
11. About Project / Team

## Core screens

### NFA Input

The model selector switches between ordinary NFA and epsilon-NFA. Both forms collect states, alphabet, initial/final states, and transition rows. In epsilon mode, `ε` is allowed only as a transition symbol.

### Graph Editor

The SVG canvas supports dragging state nodes. The editor toolbar adds states and edges, selects the transition symbol, changes initial/final states, removes edges/states, and applies the validated graph to the active model.

### Conversion and tables

The conversion page expands each subset/symbol step. Epsilon-NFA steps show raw destinations and the resulting epsilon closure. Tables display the generated DFA and mark initial/final states.

### Visualizations and exports

NFA and DFA pages show generated diagrams and transition tables. Each page offers SVG and Graphviz DOT downloads.

### DFA Minimization

The page displays reachable and minimized state counts, the equivalence classes, minimized diagram, and transition table.

### String Testing

A slider selects how many symbols have been consumed. Both active NFA states and the matching DFA state are shown for that prefix. Play execution animates the full trace; a table lists all steps.

### Project Save / Load

The page downloads a versioned JSON file with the active NFA and graph layout. Upload and validation restore a project without replacing the current model on failure.

## Interaction rules

- Invalid model edits preserve the last valid automaton.
- Applying graph edits validates the entire updated model before changing session state.
- Invalid project JSON reports an error and leaves the active model untouched.
- Strings with symbols outside the declared alphabet are rejected before playback.
- The graph editor uses the active light/dark palette and does not change the layout of the surrounding application.
