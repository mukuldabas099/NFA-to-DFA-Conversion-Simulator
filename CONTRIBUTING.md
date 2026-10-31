# Contribution and review notes

## Project scope

This repository contains the completed M1 and M2 software scope for CSET302. It supports ordinary NFAs and explicitly selected epsilon-NFAs. Keep model validation and automata algorithms in `core/`, independent of Streamlit; keep rendering and input concerns in `ui/` and `app.py`.

## Code structure

- Put automaton models and conversion logic in core/.
- Keep Streamlit rendering and input concerns in ui/ and app.py.
- Add focused checks in tests/.
- Keep `docs/M1_Report.md` as the historical M1 report. Update `docs/M2_Implementation_Report.md` and its PDF when M2 implementation facts or outputs change.

## Local checks

~~~bat
python -m pytest -q tests
streamlit run app.py
~~~

When updating the M1 report, rebuild it with `python docs/build_report.py`. When updating the M2 report, run `python docs/build_m2_report.py`; inspect the generated PDF before delivery.

## Team and academic integrity

Responsibilities in the report are planned assignments, not a record of verified completed work. Team members should update them before submission. The listed six-member group needs faculty approval because the course plan specifies five students per group.
