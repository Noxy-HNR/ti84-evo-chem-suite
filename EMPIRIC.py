"""EMPIRIC.py -- empirical and molecular formulas, combustion analysis.

Shell program. Needs ZZELEM, ZZEMP, ZZNUM and ZZUI on the calculator.
Type q at any prompt to return to the menu.
"""

from ZZELEM import zof
from ZZUI import out, lines, ask, ask_num, ask_f, ask_sym, run
from ZZEMP import empirical, combustion, molecular


def do_masses():
    out("Element then grams or %.")
    out("e.g. c, then 40.0")
    out("Blank element to finish.")
    pairs = []
    while True:
        sym = ask_sym("Element? ")
        if not sym:
            break
        if not zof(sym):
            out("Unknown element " + sym)
            continue
        v = ask_num(sym + " g or %? ")
        pairs.append((sym, v.v))
    if len(pairs) < 2:
        out("Need 2+ elements")
        return
    text, st = empirical(pairs)
    lines(st)
    M = ask_num("Molar mass (blank)? ", blank_ok=True)
    if M is not None:
        f, st = molecular(text, M.v)
        lines(st)


def do_combustion():
    out("CxHy(Oz) burned in O2.")
    s = ask_num("Sample g? ")
    c = ask_num("CO2 g? ")
    h = ask_num("H2O g? ")
    other = ask_sym("3rd element (O)? ") or "O"
    text, st = combustion(s.v, c.v, h.v, other)
    lines(st)
    M = ask_num("Molar mass (blank)? ", blank_ok=True)
    if M is not None:
        f, st = molecular(text, M.v)
        lines(st)


def do_molecular():
    text = ask_f("Empirical formula? ", "ch2o")
    M = ask_num("Molar mass? ")
    f, st = molecular(text, M.v)
    lines(st)


run("EMPIRIC", ["From grams or %", "Combustion analysis",
                "Molecular from empirical"],
    [do_masses, do_combustion, do_molecular])
