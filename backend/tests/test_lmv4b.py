from decimal import Decimal as D

import pytest
from pydantic import ValidationError

FIX, EN, OVER = "Fixed charge", "Energy charge", "Excess demand"
DISC, SUB = "Regulatory discount", "Before surcharge and duty"


def test_peak_above_minimum_is_used(run):
    assert run(peak="7")[FIX].amt == D("2450.00")


def test_missed_reading_uses_75_percent(run):
    assert run(peak=None, missed=True)[FIX].amt == D("2100.00")


def test_part_load_rounds_up(run):
    assert run(load="7.2", peak="1")[FIX].amt == D("2100.00")


def test_9_kw_stays_in_kwh(run):
    assert run(load="9")[EN].amt == D("8100.00")


def test_10_kw_moves_to_kvah(run):
    got = run(load="10", unit="kVAh", peak="10")
    assert got[EN].amt == D("7290.00")
    assert got[FIX].amt == D("3150.00")


def test_10_kw_bill_in_kwh_cannot_be_checked(run):
    assert run(load="10")[EN].amt is None


def test_no_excess_at_contracted_load(run):
    assert OVER not in run(peak="8")


def test_excess_demand(run):
    got = run(peak="10")
    assert got[FIX].amt == D("3500.00")
    assert got[OVER].amt == D("1400.00")
    assert got[DISC].amt == D("-1160.00")
    assert got[SUB].amt == D("11840.00")


@pytest.mark.parametrize("meter", ["plain", "unknown"])
def test_no_demand_meter(run, meter):
    got = run(meter=meter)
    assert got[FIX].amt is None
    assert got[SUB].amt is None


def test_missing_peak_is_not_guessed(run):
    assert run(peak=None)[FIX].amt is None


@pytest.mark.parametrize("new", [{"load": "75"}, {"load": "74.5"}, {"start": "2026-07-20"}])
def test_outside_these_rules(run, new):
    assert list(run(**new)) == ["Whole bill"]


def test_surcharge_and_duty_are_never_guessed(run):
    got = run()
    assert got["Fuel surcharge"].amt is None
    assert got["Electricity duty"].amt is None


def test_every_rule_has_a_clause(run, rules):
    bills = [run(), run(peak="10"), run(load="20", unit="kVAh"),
             run(peak=None, missed=True), run(load="75"), run(start="2026-07-20")]
    used = {r for b in bills for x in b.values() for r in x.rules}
    assert used <= set(rules.clauses)


def test_bad_input_is_refused(run):
    with pytest.raises(ValidationError):
        run(units="-5")