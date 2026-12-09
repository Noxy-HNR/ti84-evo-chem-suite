"""BONDS.py -- reaction enthalpy from bond energies, Born-Haber
cycles, bond length/strength ranking.

Shell program. Needs ZZBOND, ZZELEM, ZZEQN, ZZNUM and ZZUI on the
calculator.
Bonds are typed C-H, C=O, C#C (# or ~ for triple).
Type q at any prompt to return to the menu.
"""

from ZZNUM import (parse_table, parse_num, div, mul, exact, times, fnum,
                   fdp, g, Num)
from ZZELEM import molar_mass
from ZZEQN import balanced
from ZZUI import out, lines, ask, ask_num, ask_yes, ask_f, ask_sym, run
from ZZBOND import (molecule_bonds, parse_bond_list, needed_bonds,
                      bond_enthalpy, bond_default, bond_key, rank_bonds,
                      born_haber_terms, born_haber_solve)


def _bonds_for(f):
    bl = molecule_bonds(f)
    if bl is not None:
        return bl
    out(f + " not in library.")
    out("Type bonds, e.g. c-h:3 c=o")
    return parse_bond_list(ask_f("Bonds? "))


def do_enthalpy():
    out("Gas-phase equation:")
    eq = ask_f("Equation? ", "ch4+2o2 : co2+2h2o")
    lf, rf, coefs, steps = balanced(eq)
    lines(steps)
    nl = len(lf)
    left = []
    right = []
    for i in range(len(lf) + len(rf)):
        f = (lf + rf)[i]
        bl = _bonds_for(f)
        item = (coefs[i], f, bl)
        if i < nl:
            left.append(item)
        else:
            right.append(item)
    out("Bond energies, kJ/mol.")
    out("ENTER keeps [default].")
    energies = {}
    for k in needed_bonds(left + right):
        d = bond_default(k)
        while True:
            t = ask(k + " [" + (str(int(d)) if d else "?") + "]? ")
            if not t and d:
                t = str(int(d))
            try:
                energies[k] = parse_table(t)
                break
            except ValueError:
                out("Enter a number")
    dh, st = bond_enthalpy(left, right, energies)
    lines(st)
    out("Per mole of:")
    for i in range(len(lf + rf)):
        f = (lf + rf)[i]
        per = times(dh, 1.0 / coefs[i])
        out(" " + f + ": " + fdp(per.v, per.dp) + " kJ")
    if ask_yes("Heat for a mass?"):
        f = ask_f("Which species? ")
        i = (lf + rf).index(f)
        m = ask_num("grams? ")
        mm, unused = molar_mass(f)
        mol = div(m, exact(mm))
        per = times(dh, 1.0 / coefs[i])
        q = mul(mol, Num(per.v, None, per.dp))
        out(fnum(m) + " g / " + g(mm, 6) + " = " + g(mol.v, 4) + " mol")
        out("q = " + g(mol.v, 4) + " x " + fdp(per.v, per.dp))
        out("  = " + fnum(q) + " kJ")
        out("Heat " + ("released" if q.v < 0 else "absorbed") + ": " + fnum(Num(abs(q.v), q.sf)) + " kJ")


def do_born():
    out("Ionic solid MaXb.")
    metal = ask_sym("Metal symbol? ", "na, then cl")
    mq = int(ask("Cation charge (1-3)? ") or "1")
    nonm = ask_sym("Nonmetal symbol? ")
    nq = int(ask("Anion charge (1-3)? ") or "1")
    diatomic = nonm in ("F", "Cl", "Br", "I", "O", "N", "H")
    formula, a, b, terms = born_haber_terms(metal, mq, nonm, nq, diatomic)
    out("Compound: " + formula)
    if nonm in ("Br", "I"):
        out("Note: Br2(l)/I2(s) also need")
        out(" vaporization; add it to BE.")
    out("Positive numbers; EA as")
    out("released. x or ? = unknown")
    values = {}
    for key, label, coef in terms:
        t = ask(label + "? ")
        values[key] = None if t in ("", "?", "x", "X") else parse_table(t)
    t = ask("dHf of " + formula + "? ")
    dhf = None if t in ("", "?", "x", "X") else parse_table(t)
    key, val, st = born_haber_solve(terms, values, dhf)
    lines(st)


def do_rank():
    out("e.g. c#o c=o c-o")
    keys = ask_f("Bonds? ").replace(",", " ").split()
    rows, notes = rank_bonds(keys)
    lines(rows)
    lines(notes)


def do_lookup():
    k = bond_key(ask_f("Bond? ", "c=o, c-h, n#n"))
    d = bond_default(k)
    out(k + ": " + (str(int(d)) + " kJ/mol" if d else "not in table"))
    out("(course table; a question")
    out(" may give its own value)")


run("BONDS", ["dH from bond energies", "Born-Haber cycle",
              "Rank bond length/energy", "Look up a bond energy"],
    [do_enthalpy, do_born, do_rank, do_lookup])
