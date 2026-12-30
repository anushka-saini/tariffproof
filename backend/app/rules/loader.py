import csv
import importlib.util
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path
from types import ModuleType

import yaml

ROOT = Path(__file__).resolve().parents[3] / "tariffs"


@dataclass
class Rules:
    order: dict
    rates: dict[str, Decimal]
    clauses: dict[str, dict]
    logic: ModuleType


def read_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def read_rates(path):
    with path.open(encoding="utf-8", newline="") as f:
        return {r["name"]: Decimal(r["value"]) for r in csv.DictReader(f)}


def read_logic(path):
    spec = importlib.util.spec_from_file_location("tariff_logic", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load(supplier, year, cat) -> Rules:
    base = ROOT / supplier / year
    return Rules(
        order=read_yaml(base / "order.yaml"),
        rates=read_rates(base / cat / "rates.csv"),
        clauses=read_yaml(base / cat / "clauses.yaml"),
        logic=read_logic(base / cat / "logic.py"),
    )