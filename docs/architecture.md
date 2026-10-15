# Simulator architecture (M1 and M2)

## Module responsibilities

| Module | Responsibility | Status |
|---|---|---|
| Input and validation | Collect ordinary-NFA or epsilon-NFA declarations; validate names, alphabet, transition symbols, and destinations. | Implemented in Streamlit and core models. |
| Subset construction | Explore reachable subsets; apply epsilon closure for epsilon-NFAs; retain an empty sink when reached. | Implemented in `core/subset_construction.py`. |
| Minimization | Remove unreachable states and refine accepting/non-accepting partitions until stable. | Implemented in `core/minimization.py`. |
| Project persistence | Validate and serialize versioned JSON projects, including graph layout. | Implemented in `core/project_io.py`. |
| Graph editor | Drag states, add/delete transitions, and edit initial/final states in a browser component. | Implemented in `ui/graph_editor.py` and its static component. |
| Visualization and export | Render DOT in Streamlit and generate downloadable SVG and DOT files. | Implemented in `ui/visualization.py`. |
| Playback | Show per-prefix NFA and DFA states with a manual slider and timed playback. | Implemented in the String Testing screen. |
| Tables and navigation | Render the current model and generated DFA consistently across application pages. | Implemented in Streamlit screens. |

## Data movement

Form text or a versioned JSON file is validated into an ordinary or epsilon-NFA. The UI passes the model to the independent subset-construction engine, which returns the reachable DFA and ordered transition trace. The minimizer consumes that DFA. Tables, diagrams, exports, graph editing, and playback all use the active model rather than hard-coded output.

## System architecture

~~~mermaid
flowchart LR
  U[Student] --> I[NFA or epsilon-NFA Input]
  I --> V[Input Validation]
  P[Project JSON] --> V
  V -->|valid automaton| C[Subset Construction and epsilon-closure]
  C --> S[DFA State Generation]
  S --> M[DFA Minimization]
  I --> E[Drag-and-drop Graph Editor]
  E --> V
  S --> T[Transition Tables]
  S --> G[Diagrams and SVG/DOT export]
  I --> R[String Playback]
  S --> R
  I --> X[Project JSON Save]
  T --> O[Streamlit Output Screens]
  G --> O
  M --> O
  R --> O
  X --> O
~~~

## Input-processing-output workflow

Input: model kind, state set, alphabet, initial state, final states, transition relation, graph edits, JSON project, and optional string.  
Processing: validate, normalize, apply epsilon closure where selected, explore reachable subsets, refine DFA partitions, and simulate each prefix.  
Output: validation feedback, generated and minimized DFAs, explanations, editable diagrams, SVG/DOT exports, project JSON, tables, and acceptance traces.
