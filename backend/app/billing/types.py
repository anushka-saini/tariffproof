from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


class Bill(BaseModel):
    """Facts copied from one monthly bill."""

    start: date                       # first day of the billing period
    load: Decimal = Field(gt=0)       # contracted load in kW
    units: Decimal = Field(ge=0)
    unit: Literal["kWh", "kVAh"]      # what the units are measured in
    meter: Literal["demand", "plain", "unknown"] = "unknown"
    peak: Decimal | None = Field(default=None, ge=0)  # recorded demand, kW or kVA
    missed: bool = False              # True if the meter reader noted no demand


@dataclass
class Line:
    """One row of the recalculated bill. amt is None when we cannot check it."""

    name: str
    amt: Decimal | None
    how: str                          # the working, or the reason we cannot check
    rules: tuple[str, ...] = ()