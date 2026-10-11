# Feasibility analysis (M1 and M2)

## Technical feasibility

Python sets, frozensets, dictionaries, and queues express subset exploration, epsilon closure, and partition refinement. The automata algorithms remain independent of Streamlit. Streamlit supplies local forms, navigation, tables, file controls, and Graphviz rendering. A small static browser component implements graph editing without a separate JavaScript build tool. SVG export is generated directly and project persistence uses versioned JSON.

The main technical constraint is the powerset upper bound: an NFA with `n` states can produce up to `2^n` reachable DFA subsets. Large inputs can therefore require substantial memory and computation.

## Operational feasibility

The application runs locally in a browser with Python dependencies from `requirements.txt`. It does not require accounts, a hosted database, or external APIs. Users can download a project JSON file and upload it in a later session; graph layout is stored with the model. SVG and DOT downloads work without a system Graphviz executable.

## Economic feasibility

The implementation uses Python and freely available packages. No paid service or cloud hosting is required. An existing student computer is sufficient for the supplied and tested examples.

## Time feasibility

The M1 submission window was 2-6 November 2026. M2 implementation is recorded in `docs/M2_Implementation_Report.md`. The repository now contains the completed M1 and M2 software scope; final course submission tasks should be checked against the instructor's rubric.

## Risks and controls

| Risk | Control |
|---|---|
| Exponential subset growth | Show state counts and document the `2^n` bound. |
| Invalid transition text or project files | Validate declarations and schema before replacing the active project. |
| Browser/device differences | Keep automata operations in Python; use the graph component only for editing and layout. |
| Incomplete project handoff | Export a versioned JSON project with graph coordinates. |
| Six members versus the course group-size rule | Confirm any required faculty approval outside the software project; no approval is assumed. |
