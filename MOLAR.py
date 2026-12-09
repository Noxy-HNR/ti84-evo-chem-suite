"""MOLAR.py -- molar mass, composition, valence e-, oxidation states,
ionic formulas. Shell program: run it from the Python app.

Needs ZZELEM, ZZION, ZZNAME, ZZNUM and ZZUI on the calculator.
Type q at any prompt to return to the menu.
"""

from ZZNUM import parse_num, div, mul, exact, fnum, g
from ZZELEM import molar_mass, percent_comp, total_valence
from ZZION import oxidation_states, ionic_formula, ionic_name
from ZZUI import out, lines, ask, ask_num, ask_f, chem, run
from ZZNAME import name_any, formula_from_name, element_pair


def do_mass():
    f = ask_f("Formula? ", "fe2(so4)3, cuso4*5h2o")
    m, steps = molar_mass(f)
    lines(steps)
    out("Answer: " + ("%.2f" % m) + " g/mol")


def do_percent():
    f = ask_f("Formula? ", "c6h12o6")
    rows, total = percent_comp(f)
    out("M = " + ("%.3f" % total) + " g/mol")
    for sym, pct in rows:
        out(sym + ": " + ("%.2f" % pct) + " %")


def do_convert():
    f = ask_f("Formula? ", "nacl")
    m, unused = molar_mass(f)
    out("M = " + ("%.3f" % m) + " g/mol")
    out("Give grams OR blank:")
    grams = ask_num("grams? ", blank_ok=True)
    if grams is not None:
        mol = div(grams, exact(m))
        out(fnum(grams) + " g / " + g(m, 6))
        out(" = " + fnum(mol) + " mol")
        out(" = " + g(mol.v * 6.02214e23, mol.sf or 4) + " units")
        return
    mol = ask_num("moles? ")
    grams = mul(mol, exact(m))
    out(fnum(mol) + " mol x " + g(m, 6))
    out(" = " + fnum(grams) + " g")


def do_valence():
    f = ask_f("Formula? ", "so4^2-, nh4+, co2")
    total, steps = total_valence(f)
    lines(steps)


def do_ox():
    f = ask_f("Formula? ", "cr2o7^2-, h2so4")
    rows, steps = oxidation_states(f)
    lines(steps)


def _ion(t):
    from ZZION import _name_to_ion
    return t if _name_to_ion(t) else chem(t)


def do_ionic():
    out("e.g. fe3+ or iron(iii), then")
    out("i- or iodide; or mg, then n")
    c = _ion(ask("Cation? "))
    a = _ion(ask("Anion? "))
    if c[-1:] not in "+-" and a[-1:] not in "+-" and "(" not in c + a:
        try:
            formula, name, steps = element_pair(c.strip(), a.strip())
            lines(steps)
            out("Name: " + name)
            return
        except ValueError:
            pass
    formula, name, steps = ionic_formula(c, a)
    lines(steps)
    out("Name: " + name)


def do_name():
    out("Formula -> name, or a")
    out("covalent name -> formula")
    out("e.g. n2o4 or sulfur dioxide")
    t = ask("Formula or name? ").strip()
    if " " not in t:
        t = chem(t)
    if " " in t and t == t.lower():
        f = formula_from_name(t)
        out(t + " = " + f)
        out("molecular (covalent)")
        return
    kind, nm = name_any(t)
    out(t + ": " + kind)
    out(nm if nm else "No name rule for this")


run("MOLAR", ["Molar mass", "% composition", "grams <-> moles",
              "Total valence e-", "Oxidation states",
              "Ionic formula / 2 elems", "Name / ionic or molec."],
    [do_mass, do_percent, do_convert, do_valence, do_ox, do_ionic,
     do_name])
