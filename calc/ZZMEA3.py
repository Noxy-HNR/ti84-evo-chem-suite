def dosage(rate, rate_unit, weight, weight_unit):
    from ZZMEA2 import _k, unit_ratio
    from ZZNUM1 import Num, fnum
    from ZZNUM2 import mul
    from ZZNUM3 import unit_info
    if "/" not in rate_unit:
        raise ValueError("Rate needs a /, e.g. mg/kg")
    top, rest = rate_unit.split("/", 1)
    dens = rest.replace("/", " ").split()
    wt = None
    for d in dens:
        try:
            f, dim = unit_info(d)
        except ValueError:
            continue
        if dim == "mass":
            wt = d
            break
    if wt is None:
        raise ValueError("Rate must be per kg/lb/g")
    others = [d for d in dens if d != wt]
    steps = []
    w = weight
    if weight_unit != wt:
        k = unit_ratio(weight_unit, wt)
        w = Num(weight.v * k, weight.sf)
        steps.append(fnum(weight) + " " + weight_unit + " x " +
                     _k(k) + " = " + fnum(w) + " " + wt)
    amt = mul(rate, w)
    unit = top + ("/" + "/".join(others) if others else "")
    steps.append(fnum(rate) + " " + rate_unit + " x " + fnum(w) + " " + wt)
    steps.append(" = " + fnum(amt) + " " + unit)
    return amt, top, unit, steps
def dose_volume(amt, amt_unit, conc, conc_unit):
    from ZZMEA2 import unit_ratio
    from ZZNUM1 import Num, fnum
    from ZZNUM2 import div
    if "/" not in conc_unit:
        raise ValueError("Conc. needs a /, e.g. mg/mL")
    top, vol_u = conc_unit.split("/", 1)
    a = amt
    steps = []
    if top != amt_unit:
        k = unit_ratio(amt_unit, top)
        a = Num(amt.v * k, amt.sf)
        steps.append(fnum(amt) + " " + amt_unit + " = " + fnum(a) + " " + top)
    v = div(a, conc)
    steps.append(fnum(a) + " " + top + " / " + fnum(conc) + " " + conc_unit)
    steps.append(" = " + fnum(v) + " " + vol_u)
    return v, vol_u, steps
def isotope_average(rows):
    from ZZNUM1 import Num, add, fnum, g, neg
    from ZZNUM2 import fdp, mul
    missing = [i for i in range(len(rows)) if rows[i][1] is None]
    if len(missing) > 1:
        raise ValueError("Only one % can be x")
    if not rows:
        raise ValueError("Give at least one isotope")
    steps = []
    rows = list(rows)
    if missing:
        known = [r[1] for r in rows if r[1] is not None]
        rest = add(Num(100), *[neg(k) for k in known]) if known else Num(100)
        rows[missing[0]] = (rows[missing[0]][0], rest)
        steps.append("missing % = 100 - others")
        steps.append(" = " + fdp(rest.v, rest.dp) + " %")
    terms = []
    for m, pct in rows:
        t = mul(m, Num(pct.v / 100.0, pct.sf))
        terms.append(t)
        steps.append(fnum(m) + " x " + fnum(Num(pct.v / 100.0, pct.sf)) +
                     " = " + fnum(t))
    total = 0.0
    for m, pct in rows:
        total += pct.v
    if abs(total - 100.0) > 0.5:
        steps.append("! % add to " + g(total, 5) + ", not 100")
    avg = add(*terms)
    steps.append("sum = " + fdp(avg.v, avg.dp) + " u")
    return avg, steps
def isotope_split(avg, m1, m2):
    from ZZNUM1 import fmt
    if m1.v == m2.v:
        raise ValueError("Masses must differ")
    x = (avg.v - m2.v) / (m1.v - m2.v)
    if x < 0 or x > 1:
        raise ValueError("Average is not between masses")
    sf = min([n.sf for n in (avg, m1, m2) if n.sf] or [4])
    steps = ["avg = x m1 + (1-x) m2",
             "x = (avg - m2)/(m1 - m2)",
             "  = " + fmt(x, sf),
             "m1: " + fmt(x * 100, sf) + " %",
             "m2: " + fmt((1 - x) * 100, sf) + " %"]
    return x, steps
