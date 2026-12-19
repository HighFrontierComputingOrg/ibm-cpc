from decimal import Decimal

import pytest

from cpc.demo import Card, run_demo


def test_sample_card_runs_through_to_output() -> None:
    result = run_demo()

    assert result.value == Decimal("50.00")
    assert len(result.trace) == 4
    assert "stage=READ_CONTROLS" in result.trace[0]
    assert "stage=READ_FACTORS" in result.trace[1]
    assert "op=MULTIPLY counter=50.00" in result.trace[2]
    assert "stage=READOUT result=50.00" in result.trace[3]


def test_unknown_control_code_fails_explicitly() -> None:
    card = Card("18", "UNKNOWN", {"A": "1.00", "B": "2.00"})

    with pytest.raises(ValueError, match="Unknown card control code"):
        run_demo(card)


def test_missing_factor_fails_explicitly() -> None:
    card = Card("19", "MULTIPLY", {"A": "1.00"})

    with pytest.raises(ValueError, match="missing factor B"):
        run_demo(card)
