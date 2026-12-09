"""SIGMAPI.py -- count sigma and pi bonds, hybridization per atom.

Shell program. Needs ZZBOND, ZZELEM, ZZNUM and ZZUI on the calculator.
Type q at any prompt to return to the menu.

Condensed structures: HC#CCH2CH2C#CH, CH3CH2C#N, CH3C(=O)OH,
(CH3)3COH. = double, # or ~ triple. Write C=O groups as C(=O).
Rings are not drawn this way: use the formula + rings option.
"""

from ZZUI import out, lines, ask, ask_int, ask_f, run
from ZZBOND import analyze_condensed, sigma_pi_formula


def do_condensed():
    out("e.g. ch3ch2c#n, ch3c(=o)oh")
    s = ask_f("Structure? ")
    res, st = analyze_condensed(s)
    lines(st)
    if res["warn"]:
        out("Check the structure typed:")
        out(" C needs 4 bonds, N 3, O 2.")


def do_formula():
    out("Formula + ring count.")
    out("Benzene ring counts as 1.")
    f = ask_f("Formula? ", "c6h6")
    r = ask_int("Rings? ", 0, 20)
    res, st = sigma_pi_formula(f, r)
    lines(st)


run("SIGMAPI", ["Condensed structure", "Formula + rings (DoU)"],
    [do_condensed, do_formula])
