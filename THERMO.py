"""THERMO.py -- standard enthalpy, entropy and free energy of reaction
from the course table of dHf, dGf and S values.

Shell program. Needs ZZELEM, ZZEQN, ZZHESS, ZZNUM, ZZTHERM and ZZUI on
the calculator.
Type species with states: CH4(g) + 2O2(g) -> CO2(g) + 2H2O(l)
Ions: Al^3+(aq), SO4^2-(aq). Type q to return to the menu.
"""

from ZZNUM import (parse_num, parse_table, div, mul, exact, times, fdp,
                   fnum, fmt, g, Num)
from ZZELEM import molar_mass, strip_state
from ZZEQN import parse_equation, check_balance, balanced
from ZZUI import out, lines, ask, ask_num, ask_yes, ask_qty, ask_f, run, KEEP
from ZZTHERM import (find, reaction, gibbs_at, crossover, spontaneity,
                     k_from_dg, formation)
from ZZHESS import solve as hess_solve



def _pick(sp):
    """Table row for one species; asks when several forms match."""
    rows = find(sp)
    if not rows:
        out(sp + ": not in table")
        return None
    if len(rows) == 1:
        return rows[0]
    out(sp + " has " + str(len(rows)) + " entries:")
    for i in range(len(rows)):
        out(str(i + 1) + " " + rows[i][0])
    while True:
        t = ask("Which? ")
        if t.isdigit() and 1 <= int(t) <= len(rows):
            return rows[int(t) - 1]


def _value(sp, row, k, name):
    v = row[k] if row else None
    if v is None:
        t = ask(name + " of " + sp + "? ")
        if not t:
            return None
        return parse_table(t)
    return v


def do_reaction():
    out("Include states, e.g.")
    out("ch4(g)+2o2(g):co2(g)+2h2o(l)")
    eq = ask_f("Equation? ")
    lf, rf, coefs, steps = balanced(eq)
    lines(steps)
    rows = {}
    for sp in lf + rf:
        rows[sp] = _pick(sp)
    res = {}
    for k, name, unit in ((1, "dH", "kJ"), (3, "dS", "J/K"), (2, "dG", "kJ")):
        vals = {}
        ok = True
        for sp in lf + rf:
            v = _value(sp, rows[sp], k, name + "f" if k != 3 else "S")
            if v is None:
                ok = False
                break
            vals[sp] = v
        if not ok:
            out(name + ": skipped (missing value)")
            continue
        tot, st = reaction(lf, rf, coefs, vals, name)
        out("-- " + name + " (products - reactants)")
        lines(st)
        out(name + " = " + fdp(tot.v, tot.dp) + " " + unit)
        res[name] = tot
    KEEP.clear()
    KEEP.update(res)
    KEEP["lf"] = lf
    KEEP["rf"] = rf
    KEEP["coefs"] = coefs
    if "dH" in res and "dS" in res:
        out(spontaneity(res["dH"], res["dS"]))
        T, st = crossover(res["dH"], res["dS"])
        lines(st)
    if "dG" in res:
        K, st = k_from_dg(res["dG"], 298.15)
        lines(st)
    if "dH" in res and ask_yes("Heat for a mass?"):
        _heat(res["dH"], lf, rf, coefs)


def _heat(dh, lf, rf, coefs):
    sp = ask_f("Which species? ")
    names = [strip_state(f)[0] for f in lf + rf]
    key = strip_state(sp)[0]
    if key not in names:
        out("Not in the equation")
        return
    i = names.index(key)
    m = ask_num("grams? ")
    mm, unused = molar_mass(key)
    mol = div(m, exact(mm))
    per = times(dh, 1.0 / coefs[i])
    q = mul(mol, Num(per.v, None, per.dp))
    out(fnum(m) + " g / " + g(mm, 6) + " = " + g(mol.v, 4) + " mol")
    out("q = " + g(mol.v, 4) + " x " + fdp(per.v, per.dp))
    out("  = " + fnum(q) + " kJ")


def do_gibbs_t():
    if "dH" in KEEP and "dS" in KEEP:
        out("Using last reaction:")
        dh, ds = KEEP["dH"], KEEP["dS"]
        out("dH " + fdp(dh.v, dh.dp) + " kJ, dS " + fdp(ds.v, ds.dp) + " J/K")
    else:
        dh = ask_num("dH (kJ)? ")
        ds = ask_num("dS (J/K)? ")
    T = ask_qty("T (K or C)? ", "temp", "K")[0]
    dg, st = gibbs_at(dh, ds, T)
    lines(st)
    out("Spontaneous" if dg.v < 0 else "Not spontaneous")
    K, st = k_from_dg(dg, T.v)
    lines(st)


def do_lookup():
    sp = ask_f("Species? ", "co2(g), al3+(aq)")
    rows = find(sp)
    if not rows:
        out("Not in table")
    for label, h, gg, s in rows:
        out(label)
        out(" dHf " + (fdp(h.v, h.dp) if h else "---") + " kJ/mol")
        out(" dGf " + (fdp(gg.v, gg.dp) if gg else "---") + " kJ/mol")
        out(" S   " + (fdp(s.v, s.dp) if s else "---") + " J/mol K")


def do_manual():
    out("dH from your own dHf values")
    out("Equation, then each dHf.")
    eq = ask_f("Equation? ", "c(s) + o2(g) : co2(g)")
    lf, rf, coefs, steps = balanced(eq)
    lines(steps)
    vals = {}
    for sp in lf + rf:
        while True:
            t = ask("dHf " + sp + "? ")
            try:
                vals[sp] = parse_table(t)
                break
            except ValueError:
                out("Enter a number (0 for elements)")
    tot, st = reaction(lf, rf, coefs, vals, "dH")
    lines(st)


def do_formation():
    out("Formula + state")
    eq, notes = formation(ask_f("Compound? ", "c2h5oh(l)"))
    out(eq)
    lines(notes)
    sp = eq.split("-> ")[1]
    rows = find(sp)
    if rows and rows[0][1] is not None:
        h = rows[0][1]
        out("dHf = " + fdp(h.v, h.dp) + " kJ/mol")


def do_hess():
    out("Target, then steps + dH")
    out("1/2 o2 ok; blank step ends")
    target = ask_f("Target? ", "c(s) + 2h2(g) : ch4(g)")
    steps = []
    while True:
        t = ask_f("Step " + str(len(steps) + 1) + "? ")
        if not t:
            break
        dh = ask_num("  dH (kJ)? ")
        steps.append((t, dh))
    mult, total, st = hess_solve(target, steps)
    lines(st)


def do_qmass():
    out("q from dH and a mass")
    out("Equation as given, then dH")
    eq = ask_f("Equation? ", "2h2 + o2 : 2h2o")
    left, right = parse_equation(eq)
    ok, rows = check_balance(left, right)
    if not ok:
        out("! not balanced as typed")
    dh = ask_num("dH rxn (kJ)? ")
    lf = [f for c, f in left]
    rf = [f for c, f in right]
    coefs = [c for c, f in left + right]
    names = [strip_state(f)[0] for f in lf + rf]
    key = strip_state(ask_f("Species with a mass? "))[0]
    if key not in names:
        raise ValueError("Not in the equation")
    i = names.index(key)
    mm, unused = molar_mass(key)
    per = Num(dh.v / coefs[i], dh.sf)
    out("dH per mol " + key + " = " + fnum(per) + " kJ")
    m = ask_num("grams (x = find)? ", unknown_ok=True)
    if m == "?":
        q = ask_num("q (kJ)? ")
        mol = div(Num(abs(q.v), q.sf), Num(abs(per.v), per.sf))
        out("heat " + ("released" if per.v < 0 else "absorbed") +
            " (sign of dH)")
        grams = mul(mol, exact(mm))
        out("n = q/dH = " + g(mol.v, 4) + " mol")
        out("m = " + fnum(grams) + " g " + key)
        return
    mol = div(m, exact(mm))
    q = mul(mol, per)
    out(fnum(m) + " g / " + g(mm, 6) + " = " + g(mol.v, 4) + " mol")
    out("q = " + g(mol.v, 4) + " x " + fnum(per))
    out("  = " + fnum(q) + " kJ")
    out("(" + ("released" if q.v < 0 else "absorbed") + ")")


run("THERMO", ["dH dS dG of reaction", "dG at another T + K",
               "Look up a substance", "dH from typed dHf values",
               "Formation reaction", "Hess's law", "q from dH + mass"],
    [do_reaction, do_gibbs_t, do_lookup, do_manual, do_formation,
     do_hess, do_qmass])
