"""MOLAR.py -- molar mass, composition, valence e-, oxidation states,
ionic formulas. Shell program: run it from the Python app.

Needs ZZELEM, ZZION, ZZNAME, ZZNUM and ZZUI on the calculator.
Type q at any prompt to return to the menu.
"""

from ZZNUM import parse_num, div, mul, exact, fnum, g
from ZZELEM import molar_mass, percent_comp, total_valence
from ZZION import oxidation_states, ionic_formula, ionic_name
from ZZUI import out, lines, ask, ask_num, run
from ZZNAME import name_any, formula_from_name, element_pair


def do_mass():
    f = ask("Formula? ")
    m, steps = molar_mass(f)
    lines(steps)
    out("Answer: " + ("%.2f" % m) + " g/mol")


def do_percent():
    f = ask("Formula? ")
    rows, total = percent_comp(f)
    out("M = " + ("%.3f" % total) + " g/mol")
    for sym, pct in rows:
        out(sym + ": " + ("%.2f" % pct) + " %")


def do_convert():
    f = ask("Formula? ")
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
    out("Charge: SO4^2-, NH4+")
    f = ask("Formula? ")
    total, steps = total_valence(f)
    lines(steps)


def do_ox():
    out("Charge: SO4^2-, NH4+")
    f = ask("Formula? ")
    rows, steps = oxidation_states(f)
    lines(steps)


def do_ionic():
    out("Fe3+ / iron(III), I- / iodide")
    out("or two elements: Mg, N")
    c = ask("Cation? ")
    a = ask("Anion? ")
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
    t = ask("Formula or name? ").strip()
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
