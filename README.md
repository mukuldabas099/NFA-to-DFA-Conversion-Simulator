# NFA to DFA Conversion Simulator

**Bennett University - School of Computer Science and Engineering**  
**CSET302: Automata Theory and Computability | Academic Session 2026-27**  
**Milestones 1 and 2: complete software scope**

## Project status

The simulator now covers the planned M1 and M2 software scope. M1 provides ordinary-NFA input, validation, subset construction, explanations, tables, diagrams, and string testing. M2 adds epsilon-NFAs, epsilon-closure conversion, a drag-and-drop graph editor, portable project save/load, SVG and DOT diagram downloads, DFA minimization, and step-by-step string playback.

## Features

- Define states, a single-character input alphabet, initial/final states, and transition rows.
- Choose ordinary NFA or epsilon-NFA; epsilon transitions use `ε` and are not input symbols.
- Validate declarations and reject duplicate states/symbols, unknown destinations, malformed rows, and invalid test strings.
- Generate only reachable DFA subsets, applying epsilon closure for epsilon-NFAs.
- Inspect each conversion calculation, including the raw destination and resulting epsilon closure.
- Drag states, add or remove graph transitions, and change the initial/final states in the graph editor.
- Minimize the complete generated DFA by partition refinement and inspect its equivalence classes.
- Step through or animate a string on the NFA and generated DFA.
- Download and reload a versioned JSON project, including graph layout.
- Download NFA and DFA diagrams as SVG or Graphviz DOT.
- Keep light and dark themes readable across the application.

## Mathematical concept

An ordinary NFA is `N = (Q, Σ, δ, q0, F)`. An epsilon-NFA additionally permits transitions that consume no input. For an epsilon-NFA, the DFA start subset is `ε-closure({q0})`, and `δ'(S,a) = ε-closure(∪{δ(q,a) | q ∈ S})`. A DFA subset is final when it intersects the NFA final-state set. The simulator's minimizer refines partitions by finality and transitions until no equivalent states remain separate.

## Run locally (Windows CMD)

From the project folder:

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens in a browser at the local address printed by Streamlit. Graphviz DOT is rendered in the browser by Streamlit; SVG export is generated directly by the app.

## Verify

```bat
python -m pytest -q tests
```

The automated suite covers ordinary and epsilon-NFA conversion, epsilon-closure cycles, minimization, project-file validation and round trips, diagrams, malformed input, and language behavior.

## Project files

- `core/`: NFA/E-NFA models, parsing, subset conversion, minimization, and project JSON.
- `ui/`: Streamlit screens, theme styles, graph editor, and diagram exporters.
- `tests/`: automated core and M2 feature checks.
- `docs/M1_Report.md`: historical M1 report source.
- `docs/M2_Implementation_Report.md`: completed M2 implementation record.
- `docs/build_m2_report.py`: rebuilds the M2 PDF report.
- `output/M1_Project_Report.pdf`: original M1 report artifact.
- `output/pdf/M2_Implementation_Report.pdf`: generated M2 implementation report.

## Scope and limitations

Input alphabet symbols remain single non-whitespace characters, and subset construction can produce up to `2^|Q|` states. Project files store the automaton and graph layout as JSON; diagram exports are SVG and DOT. The repository lists six team members while the course plan specifies five students per group, so any required faculty approval must be confirmed outside the software project.

