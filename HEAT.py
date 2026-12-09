"""HEAT.py -- calorimetry and heat transfer.

Shell program. Needs ZZELEM, ZZHEAT, ZZNUM and ZZUI on the calculator.
Temperatures in C (a K value works too: 298 K). x = unknown.
Water by volume: 250 mL is read as 250 g (1.00 g/mL).
Type q at any prompt to return to the menu.
"""

from ZZNUM import Num, exact, parse_num, add, fnum, fdp, g, unit_info
from ZZELEM import molar_mass
from ZZUI import (out, lines, ask, ask_num, ask_qty, ask_f, split_num_unit, run)
from ZZHEAT import (find, solve_q, transfer, transfer_dt, coffee_cup,
                    phase_change)


def _is_water(name):
    return name.strip().lower() in ("water", "h2o", "w")


def _c_for(prompt):
    """Substance name/formula -> c, or a typed c value. 'x' unknown."""
    while True:
        t = ask(prompt)
        if t in ("x", "X", "?"):
            return "x", None
        if _is_water(t):
            out("c water = 4.184 J/g C")
            return "water", parse_num("4.184")
        try:
            return t, parse_num(t)
        except ValueError:
            pass
        rows = [r for r in find(t) if r["c"] is not None]
        if len(rows) == 1:
            out("c " + rows[0]["name"] + " = " + fnum(rows[0]["c"]) + " J/g C")
            return t, rows[0]["c"]
        if len(rows) > 1:
            for i in range(len(rows)):
                out(str(i + 1) + " " + rows[i]["name"] + " " + fnum(rows[i]["c"]))
            k = ask("Which? ")
            if k.isdigit() and 1 <= int(k) <= len(rows):
                return t, rows[int(k) - 1]["c"]
            continue
        out("Not on sheet; type its c")
        cv = ask_num("c (J/g C)? ", unknown_ok=True)
        return t, (None if cv == "?" else cv)


def _mass(prompt, water):
    """grams, or mL of water (1.00 g/mL). 'x' unknown -> None."""
    while True:
        t = ask(prompt)
        if t in ("x", "X", "?"):
            return None
        num, unit = split_num_unit(t)
        try:
            n = parse_num(num)
            if not unit:
                return n
            f, dim = unit_info(unit)
        except ValueError as e:
            out(str(e))
            continue
        if dim == "mass":
            return Num(n.v * f, n.sf)
        if dim == "vol" and water:
            ml = Num(n.v * f * 1000.0, n.sf)
            out(" water: " + fnum(ml) + " mL x 1.00 g/mL")
            return ml
        out("Give grams (mL only for water)")


def _temp(prompt, allow_d=False):
    """C value; K converted. Returns Num, None (x) or ('d', Num)."""
    while True:
        t = ask(prompt)
        if t in ("x", "X", "?"):
            return None
        if allow_d and t[:1] in ("d", "D"):
            try:
                return ("d", parse_num(t[1:]))
            except ValueError as e:
                out(str(e))
                continue
        num, unit = split_num_unit(t)
        try:
            n = parse_num(num)
        except ValueError as e:
            out(str(e))
            continue
        if unit in ("K", "k"):
            return add(n, exact(-273.15))
        return n


def do_q():
    out("q = m c dT   x = unknown")
    q = ask_num("q (J)? ", unknown_ok=True)
    name, c = _c_for("Substance or c? ")
    m = _mass("mass (g)? ", _is_water(name))
    dt = ask_num("dT (C)? ", unknown_ok=True)
    k, r, st = solve_q(None if q == "?" else q, m, c,
                       None if dt == "?" else dt)
    lines(st)


def do_transfer():
    out("Hot object 1 into object 2.")
    out("x = unknown. For object 2,")
    out("T 'd3' = it rose 3 C.")
    out("-- Object 1 (e.g. metal)")
    n1, c1 = _c_for("Substance or c? ")
    m1 = _mass("mass (g)? ", _is_water(n1))
    t1 = _temp("T initial (C)? ")
    out("-- Object 2 (e.g. water)")
    n2, c2 = _c_for("Substance or c? ")
    m2 = _mass("mass g or mL? ", _is_water(n2))
    t2 = _temp("T initial or dN? ", True)
    tf = _temp("T final (C)? ")
    if isinstance(t2, tuple):
        d1, t1o, tfo, st = transfer_dt(m1, c1, t1, m2, c2, t2[1], tf)
        lines(st)
        return
    k, r, st = transfer(m1, c1, t1, m2, c2, t2, tf)
    lines(st)


def do_coffee():
    out("Coffee-cup: dH = -q soln / n")
    name, c = _c_for("Solution c (or water)? ")
    m = _mass("Solution mass g or mL? ", _is_water(name) or name == "water")
    ti = _temp("T initial (C)? ")
    tf = _temp("T final (C)? ")
    t = ask("mol, or g + formula? ")
    num, unit = split_num_unit(t)
    if unit and unit != "mol":
        f = ask_f("Formula? ", "nh4no3")
        mm, unused = molar_mass(f)
        mol = Num(parse_num(num).v / mm, parse_num(num).sf)
        out(num + " g / " + g(mm, 6) + " = " + g(mol.v, 4) + " mol")
    else:
        mol = parse_num(num)
    dh, st = coffee_cup(m, c, ti, tf, mol)
    lines(st)


def do_phase():
    out("q = n dH (melt or boil)")
    sub = ask("Substance? ")
    rows = find(sub)
    if not rows:
        out("Not on sheet")
        return
    r = rows[0]
    out(r["name"] + " " + r["formula"])
    which = ask("1 fus  2 vap? ")
    dh = r["Hfus"] if which == "1" else r["Hvap"]
    if dh is None:
        out("No value on sheet")
        return
    out("dH = " + fnum(dh) + " kJ/mol")
    m = _mass("mass (g)? ", _is_water(sub))
    q, st = phase_change(m, r["formula"], dh)
    lines(st)


def do_lookup():
    rows = find(ask("Substance? "))
    if not rows:
        out("Not on sheet")
    for r in rows:
        out(r["name"] + " " + r["formula"])
        for k, u in (("Tm", "C"), ("Tb", "C"), ("c", "J/g C"),
                     ("Hfus", "kJ/mol"), ("Hvap", "kJ/mol")):
            v = r[k]
            out(" " + k + " " + (fnum(v) + " " + u if v is not None else "--"))


run("HEAT", ["q = m c dT (any var)", "Heat transfer, 2 objects",
             "Coffee-cup dH", "Phase change q = n dH",
             "Specific heat / phase table"],
    [do_q, do_transfer, do_coffee, do_phase, do_lookup])
