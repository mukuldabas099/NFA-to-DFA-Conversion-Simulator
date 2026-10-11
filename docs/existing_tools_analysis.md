# Existing tools analysis

Research checked on 4 November 2026. Product capabilities below are limited to the cited vendor or research descriptions. Limitations labeled as observations describe the fit of each tool to this project's focused M1 workflow, not product defects.

| Tool | Verified relevant capability | Advantage | Fit observation for this project |
|---|---|---|---|
| JFLAP | The official site lists finite-automaton creation and NFA-to-DFA-to-minimal-DFA conversion; its tutorials cover constructing/running finite automata and a Convert to DFA workflow. [1][2] | Broad teaching package with several model and conversion workflows. | Broad scope can require more navigation than a single-purpose subset-construction lesson. This is a design observation, not a claim that JFLAP lacks explanations. |
| Automata Tutor v3 | The 2020 paper describes an online teaching tool with automatic grading and feedback for automata/formal-language problems, generated exercises for some problem types, and conversion problems. [3] | Strong instructional and assessment workflow with feedback. | The documented focus is course exercises, grading, and feedback; this project instead proposes a compact local NFA-to-DFA workbench. Current service availability was not verified. |
| UC Davis Automaton Simulator | Its help page documents DFA/NFA model selection, YAML definitions, input testing, and controls for stepping through computations. [4] | Simple text-based model definition and step-through execution across several model types. | The cited help page does not list subset-construction output as a feature, so the specific conversion teaching workflow remains the proposal's focus. |

## Proposed difference

The M1 prototype combines editable ordinary-NFA text input, validation, reachable subset generation, per-transition union explanations, both transition tables, diagrams, and paired NFA/DFA string testing. It stays intentionally narrower than a general automata workbench.

## Evidence boundary

This analysis is a feature comparison from public descriptions, not a hands-on usability study. The cited Automata Tutor paper describes the v3 system and does not establish that a hosted service will be continuously available. Links are in the reference list of M1_Report.md.
