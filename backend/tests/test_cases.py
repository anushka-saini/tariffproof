from decimal import Decimal

import pytest

from app.billing.calc import calculate
from app.billing.types import Bill
from app.rules.loader import ROOT, read_yaml

CASES = read_yaml(ROOT / "npcl/2026-27/lmv4b/cases.yaml")


@pytest.mark.parametrize("case", CASES, ids=lambda c: c["name"])
def test_case(case, rules):
    got = {x.name: x.amt for x in calculate(Bill(**case["bill"]), rules)}
    for name, amt in case["want"].items():
        assert got[name] == Decimal(amt), name