from app.billing.types import Bill, Line


def calculate(bill: Bill, rules) -> list[Line]:
    first = rules.order["safe_from"]
    if bill.start < first:
        why = f"These rates are only confirmed for bills starting on or after {first}"
        return [Line("Whole bill", None, why, ("R13",))]

    out = rules.logic.lines(bill, rules.rates)
    if out[0].name == "Whole bill":
        return out

    amts = [x.amt for x in out]
    if None in amts:
        sub = Line("Before surcharge and duty", None, "A line above cannot be checked")
    else:
        sub = Line("Before surcharge and duty", sum(amts), "Sum of the lines above")

    why = "Rate is not in the order; no confirmed source yet"
    return out + [sub, Line("Fuel surcharge", None, why), Line("Electricity duty", None, why)]