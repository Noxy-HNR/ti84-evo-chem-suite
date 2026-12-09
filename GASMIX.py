"""GASMIX.py -- gas collected over water, mole fractions and partial
pressures (Dalton's law).

Shell program. Needs ZZELEM, ZZGASL, ZZNUM, ZZSTO and ZZUI on the
calculator.
Units can follow a number: 755 torr, 250. mL, 25.0 C, 101.3 kPa.
Type q at any prompt to return to the menu.
"""

from ZZNUM import Num, add, neg, div, mul, exact, fnum, fmt, g, parse_num
from ZZELEM import molar_mass
from ZZUI import out, lines, ask, ask_qty, ask_f, split_num_unit, run
from ZZGASL import ideal_gas
from ZZSTO import amount_to_mol


def _atm_text(p):
    return fnum(p) + " atm = " + fmt(p.v * 760.0, p.sf) + " torr"


def do_water():
    out("Gas collected over water")
    out("No unit: atm and K (as GAS)")
    Pt, u = ask_qty("P total? ", "pres", "atm")
    out("P H2O: vapor pressure at T")
    out("(from the problem / table)")
    Pw, u2 = ask_qty("P H2O? ", "pres", "atm")
    V, vu = ask_qty("V (L or mL)? ", "vol", "L")
    T, tu = ask_qty("T (K, or 25 C)? ", "temp", "K")
    f = ask_f("Formula (blank skip)? ", "h2")
    Pg = add(Pt, neg(Pw))
    if Pg.v <= 0:
        raise ValueError("P H2O must be < P total")
    out("P gas = Ptot - P H2O")
    out("  = " + _atm_text(Pg))
    n, st = ideal_gas(Pg, V, None, T)
    lines(st)
    if f:
        mm, unused = molar_mass(f)
        m = mul(n, exact(mm))
        out("m = n x M = " + g(n.v, 5) + " x " + g(mm, 6))
        out("  = " + fnum(m) + " g " + f)


def _amounts():
    """Gases with amounts: '2.0 g' (formula needed), '0.5 mol' or a
    bare count of particles from a sketch."""
    out("Formula, then amount:")
    out("e.g. n2, then 2.0 g, 0.5 mol")
    out("or a particle count: 6")
    out("blank name ends")
    rows = []
    while True:
        name = ask_f("Gas " + str(len(rows) + 1) + "? ")
        if not name:
            break
        t = ask("  amount? ")
        num, unit = split_num_unit(t)
        if not unit:
            n = parse_num(num)
            n = Num(n.v)            # a count from a sketch is exact
        else:
            n, st = amount_to_mol(t, name)
            lines(st)
        rows.append((name, n))
    if len(rows) < 2:
        raise ValueError("Need at least 2 gases")
    return rows


def do_fraction():
    out("Mole fraction x = n/ntotal")
    rows = _amounts()
    total = add(*[n for name, n in rows])
    if total.v <= 0:
        raise ValueError("Total amount is zero")
    out("n total = " + g(total.v, 5))
    t = ask("P total (blank skip)? ")
    Pt = None
    if t:
        Pt, pu = ask_qty_text(t)
    for name, n in rows:
        x = div(n, total)
        xs = fnum(x) if x.sf else g(x.v, 4)
        out(name + ": x = " + g(n.v, 4) + "/" + g(total.v, 4) + " = " + xs)
        if Pt is not None:
            p = mul(x, Pt[0])
            out("  P = x Ptot = " + fmt(p.v * Pt[1], p.sf or 4) + " " + Pt[2])


def ask_qty_text(t):
    """'2.50 atm' -> ((Num atm, factor back to typed unit, unit), unit)."""
    from ZZNUM import unit_info
    num, unit = split_num_unit(t)
    n = parse_num(num)
    if not unit:
        unit = "atm"
    f, dim = unit_info(unit)
    if dim != "pres":
        raise ValueError("Give a pressure unit")
    return (Num(n.v * f, n.sf), 1.0 / f, unit), unit


def do_dalton():
    out("Partial pressures -> total")
    out("blank ends; same units")
    ps = []
    while True:
        t = ask("P " + str(len(ps) + 1) + "? ")
        if not t:
            break
        ps.append(parse_num(split_num_unit(t)[0]))
    if len(ps) < 2:
        raise ValueError("Need at least 2 gases")
    total = add(*ps)
    out("P total = " + fnum(total))
    for i in range(len(ps)):
        x = div(ps[i], total)
        out("x" + str(i + 1) + " = " + fnum(x))


run("GASMIX", ["Gas collected over water", "Mole fraction + partial P",
               "Partial P -> total + x"],
    [do_water, do_fraction, do_dalton])
