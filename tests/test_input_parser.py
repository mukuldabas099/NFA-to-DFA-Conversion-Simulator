from core.input_parser import parse_transition_text


def test_transition_parser_handles_destinations_and_empty_set():
    parsed = parse_transition_text(
        "q0,0 -> q0 q1\nq1,0 -> -\n# comment\nq0,1 -> q0"
    )
    assert parsed == {
        ("q0", "0"): frozenset({"q0", "q1"}),
        ("q1", "0"): frozenset(),
        ("q0", "1"): frozenset({"q0"}),
    }


def test_transition_parser_reports_line_number_for_malformed_input():
    import pytest

    with pytest.raises(ValueError, match="Line 2"):
        parse_transition_text("\nq0 0 -> q1")
