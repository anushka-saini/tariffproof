import pytest

from app.billing.calc import calculate
from app.billing.types import Bill
from app.rules.loader import load


@pytest.fixture
def rules():
    return load("npcl", "2026-27", "lmv4b")


@pytest.fixture
def run(rules):
    def go(**new):
        facts = dict(start="2026-10-01", load="8", units="900", unit="kWh",
                     meter="demand", peak="5")
        return {x.name: x for x in calculate(Bill(**(facts | new)), rules)}
    return go