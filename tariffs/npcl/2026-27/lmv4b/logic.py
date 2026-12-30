from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

from app.billing.types import Line

P = Decimal("0.01")

EXCESS_ON_TOP = True
DISC_ON_EXCESS = False


def paise(x):
    return x.quantize(P, ROUND_HALF_UP)


def lines(b, r):
    kw = b.load.to_integral_value(ROUND_CEILING)
    if kw >= r["max_load"]:
        why = f"LMV-4 only covers loads under {r['max_load']} kW"
        return [Line("Whole bill", None, why, ("R1",))]

    big = kw >= r["kva_from"]
    fix, en, con = r["fixed"], r["energy"], kw
    if big:
        fix = (fix * r["pf"]).quantize(P, ROUND_CEILING)
        en = (en * r["pf"]).quantize(P, ROUND_CEILING)
        con = (kw / r["pf"]).quantize(P, ROUND_HALF_UP)

    out = demand_lines(b, r, big, fix, con)
    out.insert(1, energy_line(b, big, en))
    out.append(discount_line(out, r))
    return out


def demand_lines(b, r, big, fix, con):
    name, u = "Fixed charge", "kVA" if big else "kW"
    if b.meter != "demand":
        return [Line(name, None, "Needs a meter that records demand", ("R5",))]
    if b.peak is None and not b.missed:
        return [Line(name, None, "Recorded demand is missing", ("R5",))]

    low = con * r["min_pct"] / 100
    if b.missed:
        dem, rule = low, "R6"
    else:
        dem, rule = max(b.peak, low), "R5"

    over = max(dem - con, Decimal(0))
    base = dem if EXCESS_ON_TOP else dem - over
    ids = ("R2", "R4", rule) + (("R7", "R8", "R9") if big else ())
    out = [Line(name, paise(base * fix), f"{base} {u} x Rs {fix}", ids)]
    if over:
        amt = paise(over * fix * r["excess_pct"] / 100)
        how = f"{over} {u} over x Rs {fix} x {r['excess_pct']}%"
        out.append(Line("Excess demand", amt, how, ("R10",)))
    return out


def energy_line(b, big, en):
    name, want = "Energy charge", "kVAh" if big else "kWh"
    if big and b.meter != "demand":
        return Line(name, None, "From 10 kW, needs a meter that records demand", ("R7",))
    if b.unit != want:
        return Line(name, None, f"Expected {want} at this load, bill has {b.unit}", ("R7",))
    ids = ("R3", "R7", "R8") if big else ("R3",)
    return Line(name, paise(b.units * en), f"{b.units} {want} x Rs {en}", ids)


def discount_line(out, r):
    name = "Regulatory discount"
    part = [x.amt for x in out if DISC_ON_EXCESS or x.name != "Excess demand"]
    if None in part:
        return Line(name, None, "Fixed or energy charge cannot be checked", ("R11",))
    tot = sum(part)
    return Line(name, -paise(tot * r["disc_pct"] / 100), f"{r['disc_pct']}% of Rs {tot}", ("R11",))