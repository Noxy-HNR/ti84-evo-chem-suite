"""ZZHEAT.py -- calorimetry: q = mc dT, heat transfer between two
objects, coffee-cup dH, phase changes. Shared module for HEAT.

No ti_* imports, no side effects on import.

PHASE is the course table of physical properties, as printed:
name|formula|Tm (C)|Tb (C)|c (J/g C)|dHfus (kJ/mol)|dHvap (kJ/mol)
'x' marks '--'. Metals such as zinc are not on the sheet: problems
give their c, and the program asks for it.
"""

from ZZNUM import (Num, exact, parse_num, add, neg, mul, div, fnum, fdp, g,
                   fmt)
from ZZELEM import parse_formula, molar_mass, fix_case

PHASE = (
    "acetic acid|CH3CO2H|17.0|117.9|2.053|11.73|23.7",
    "aluminum|Al|660.323|2519|0.897|10.71|294",
    "ammonia|NH3|-77.65|-33.33|35.1|5.66|23.33",
    "argon|Ar|-189.34|-185.848|0.52|1.18|6.43",
    "benzene|C6H6|5.538|80.08|1.741|9.87|30.72",
    "benzonitrile|C6H5CN|-12.82|191|1.602|9.1|45.9",
    "biphenyl|C12H10|68.93|255.2|1.287|18.57|x",
    "butane|C4H10|-138.2|-0.5|x|4.66|22.44",
    "carbon dioxide|CO2|-56.561|-78.464|0.843|9.02|16.7",
    "carbon disulfide|CS2|-111.7|46.2|1.003|4.39|26.74",
    "carbon tetrachloride|CCl4|-22.8|76.7|0.85|2.56|29.82",
    "chloroform|CHCl3|-63.3|61.2|0.957|9.5|29.24",
    "copper|Cu|1084.62|2560|0.385|13.26|x",
    "cyclohexane|C6H12|6.7|80.7|1.841|2.68|29.97",
    "diamond|C|4440|x|0.51|x|x",
    "dibenzyl ether|(C6H5CH2)2O|1.8|298|x|x|45.6",
    "diethyl ether|(CH3CH2)2O|-116.22|34.4|2.369|7.19|26.52",
    "ethanol|CH3CH2OH|-114.14|78.24|2.438|4.931|38.56",
    "ethylene glycol|(CH2OH)2|-13.0|197.5|2.394|9.96|50.5",
    "formamide|NH2COH|2.57|217|2.389|8.44|60.2",
    "gold|Au|1064.18|2836|0.129|12.55|324",
    "graphite|C|4489|3825|0.709|117.4|x",
    "hexane|C6H14|-95.27|68.72|2.27|13.08|28.85",
    "hydrogen|H2|-259.16|-252.879|14.304|0.12|0.9",
    "iron|Fe|1538|2861|0.449|13.81|x",
    "lead|Pb|327.462|1749|0.13|4.774|179.5",
    "mercury|Hg|-38.829|356.619|0.14|2.295|59.11",
    "methane|CH4|-182.475|-161.5|2.23|0.94|8.19",
    "methanol|CH3OH|-97.5|64.5|2.531|3.215|35.21",
    "naphthalene|C10H8|80.22|218|1.293|19.01|43.2",
    "nitrogen|N2|-210|-195.795|1.04|0.71|5.57",
    "octane|C8H18|-56.73|125.62|2.229|20.73|34.41",
    "oxygen|O2|-218.79|-182.962|0.918|0.44|6.82",
    "sodium chloride|NaCl|802.018|1465|0.864|28.16|x",
    "sulfur hexafluoride|SF6|-49.596|-63.8|0.664|5.02|x",
    "trichlorosilane|SiHCl3|-128.2|33|0.56|x|x",
    "water|H2O|0|99.974|4.184|6.01|40.65",
)

FIELDS = ("name", "formula", "Tm", "Tb", "c", "Hfus", "Hvap")


def _num(t):
    return None if t == "x" else parse_num(t)


def _comp(f):
    counts, ch = parse_formula(f)
    return sorted([(s, n) for s, n in counts])


def find(text):
    """Rows matching a name ('zinc', 'water') or a formula ('H2O').

    Returns list of dicts with Num values (None for '--')."""
    q = text.strip()
    low = q.lower()
    try:
        want = _comp(fix_case(q)[0])
    except ValueError:
        want = None
    out = []
    for row in PHASE:
        parts = row.split("|")
        hit = parts[0] == low or (len(low) >= 4 and parts[0][:len(low)] == low)
        if not hit and want is not None:
            try:
                hit = _comp(parts[1]) == want
            except ValueError:
                hit = False
        if hit:
            d = {"name": parts[0], "formula": parts[1]}
            for k in range(2, 7):
                d[FIELDS[k]] = _num(parts[k])
            out.append(d)
    return out


def _dt(tf, ti):
    return add(tf, neg(ti))


def q_heat(m, c, dt):
    """q = m c dT in J. Returns (Num, steps)."""
    q = mul(m, c, dt)
    return q, ["q = m c dT",
               "  = " + fnum(m) + " x " + fnum(c) + " x " + fdp(dt.v, dt.dp),
               "  = " + fnum(q) + " J"]


def solve_q(q, m, c, dt):
    """q = m c dT with exactly one None. Returns (name, Num, steps)."""
    vals = [q, m, c, dt]
    if len([v for v in vals if v is None]) != 1:
        raise ValueError("Mark exactly one value x")
    if q is None:
        r, st = q_heat(m, c, dt)
        return "q", r, st
    if m is None:
        r = div(q, mul(c, dt))
        return "m", r, ["m = q / (c dT) = " + fnum(r) + " g"]
    if c is None:
        r = div(q, mul(m, dt))
        return "c", r, ["c = q / (m dT) = " + fnum(r) + " J/g C"]
    r = div(q, mul(m, c))
    return "dT", r, ["dT = q / (m c) = " + fnum(r) + " C"]


def transfer(m1, c1, t1, m2, c2, t2, tf):
    """Two objects reach the same Tf: q1 + q2 = 0.

    Exactly one argument is None (temperatures in C).
    Returns (name, Num, steps)."""
    names = ("m1", "c1", "T1", "m2", "c2", "T2", "Tf")
    vals = [m1, c1, t1, m2, c2, t2, tf]
    miss = [names[i] for i in range(7) if vals[i] is None]
    if len(miss) != 1:
        raise ValueError("Mark exactly one value x")
    k = miss[0]
    steps = ["q1 + q2 = 0  (heat lost = gained)"]
    if k == "Tf":
        C1 = mul(m1, c1)
        C2 = mul(m2, c2)
        v = (C1.v * t1.v + C2.v * t2.v) / (C1.v + C2.v)
        dp = min([x.dp for x in (t1, t2) if x.dp is not None] or [2])
        r = Num(v, None, dp)
        steps += ["m1c1 = " + g(C1.v, 4) + " J/C",
                  "m2c2 = " + g(C2.v, 4) + " J/C",
                  "Tf = (m1c1T1 + m2c2T2)",
                  "     / (m1c1 + m2c2)",
                  "   = " + fdp(r.v, r.dp) + " C"]
        return k, r, steps
    # one side is fully known: get its q, the other side's q = -q
    if k in ("m1", "c1", "T1"):
        known = (m2, c2, t2)
        part = (m1, c1, t1)
        a, b = "2", "1"
    else:
        known = (m1, c1, t1)
        part = (m2, c2, t2)
        a, b = "1", "2"
    dtk = _dt(tf, known[2])
    qk = mul(known[0], known[1], dtk)
    steps += ["dT" + a + " = " + fdp(tf.v, tf.dp) + " - " + fdp(known[2].v, known[2].dp) + " = " + fdp(dtk.v, dtk.dp),
              "q" + a + " = " + fnum(known[0]) + " x " + fnum(known[1]) + " x " + fdp(dtk.v, dtk.dp),
              "   = " + fnum(qk) + " J",
              "q" + b + " = -q" + a + " = " + fmt(-qk.v, qk.sf) + " J"]
    qo = Num(-qk.v, qk.sf)
    if k[0] == "T":
        dto = div(qo, mul(part[0], part[1]))
        steps.append("dT" + b + " = q" + b + "/(m" + b + "c" + b + ") = " + fnum(dto))
        ti = add(tf, Num(-dto.v, dto.sf))
        steps.append(k + " = Tf - dT" + b + " = " + fdp(ti.v, ti.dp) + " C")
        return k, ti, steps
    dto = _dt(tf, part[2])
    if k[0] == "m":
        r = div(qo, mul(part[1], dto))
        steps.append(k + " = q" + b + "/(c dT) = " + fnum(r) + " g")
    else:
        r = div(qo, mul(part[0], dto))
        steps.append(k + " = q" + b + "/(m dT) = " + fnum(r) + " J/g C")
    return k, r, steps


def transfer_dt(m1, c1, t1, m2, c2, d2, tf):
    """Object 2's temperature CHANGE d2 is known (water 'rose 3 C').

    Returns (dT1, T1 or None, Tf or None, steps)."""
    q2 = mul(m2, c2, d2)
    q1 = Num(-q2.v, q2.sf)
    d1 = div(q1, mul(m1, c1))
    steps = ["q2 = m2 c2 dT2",
             "   = " + fnum(m2) + " x " + fnum(c2) + " x " + fdp(d2.v, d2.dp),
             "   = " + fnum(q2) + " J",
             "q1 = -q2 = " + fnum(q1) + " J",
             "dT1 = q1/(m1c1) = " + fnum(d1) + " C"]
    t1_out = None
    tf_out = None
    if tf is not None:
        t1_out = add(tf, Num(-d1.v, d1.sf))
        steps.append("T1 = Tf - dT1 = " + fdp(t1_out.v, t1_out.dp) + " C")
    elif t1 is not None:
        tf_out = add(t1, d1)
        steps.append("Tf = T1 + dT1 = " + fdp(tf_out.v, tf_out.dp) + " C")
    else:
        steps.append("Give Tf (or T1) for a temperature")
    return d1, t1_out, tf_out, steps


def coffee_cup(m, c, ti, tf, mol):
    """dH of reaction per mole from a solution's temperature change."""
    dt = _dt(tf, ti)
    qs = mul(m, c, dt)
    qr = Num(-qs.v, qs.sf)
    dh = div(Num(qr.v / 1000.0, qr.sf), mol)
    steps = ["dT = " + fdp(dt.v, dt.dp) + " C",
             "q soln = m c dT = " + fnum(qs) + " J",
             "q rxn = -q soln = " + fnum(qr) + " J",
             "dH = q rxn / n",
             "   = " + fmt(qr.v / 1000.0, qr.sf) + " kJ / " + fnum(mol),
             "   = " + fnum(dh) + " kJ/mol"]
    return dh, steps


def phase_change(mass, formula, dh_kj):
    """q = n dH for melting/boiling. Returns (kJ Num, steps)."""
    mm, unused = molar_mass(formula)
    n = div(mass, exact(mm))
    q = mul(n, dh_kj)
    return q, ["n = " + fnum(mass) + " g / " + g(mm, 6) + " = " + g(n.v, 4) + " mol",
               "q = n dH = " + g(n.v, 4) + " x " + fnum(dh_kj),
               "  = " + fnum(q) + " kJ"]
