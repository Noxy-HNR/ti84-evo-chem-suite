"""SHAPE.py -- Lewis structure summary, formal charges, VSEPR shape,
hybridization and polarity for one-central-atom species.

Shell program. Needs ZZATOM, ZZELEM, ZZNUM and ZZUI on the calculator.
Charges: NH4+, SO4^2-, PCl4-. Type q to return to the menu.
Handles odd-electron species (NO, NO2) and expanded octets.
For chains (C2H6, H2O2) use SIGMAPI instead.
"""

from ZZNUM import signed
from ZZUI import out, lines, ask, ask_f, run
from ZZATOM import (analyze, lewis_options, form_text, vsepr)


def do_analyze():
    f = ask_f("Formula? ", "xef4, so4^2-, ch2o")
    res, v, rows = analyze(f)
    lines(rows)


def do_forms():
    f = ask_f("Formula? ", "no3-, o3")
    res = lewis_options(f)
    out("Octet-first forms, best 1st:")
    out("FC order: center, then")
    out(" outer atoms as listed")
    shown = 0
    seen = []
    for form in res["octet"] + res["min_fc"]:
        t = form_text(res, form)
        if t in seen:
            continue
        seen.append(t)
        out(t)
        out("  FC " + ",".join([signed(x) for x in form["fcs"]]) + "  sum|FC| " + str(form["abs"]))
        shown += 1
        if shown >= 6:
            break


def do_compare():
    fs = ask_f("Formulas? ", "co2 h2o nh3").replace(",", " ").split()
    best = None
    for f in fs:
        try:
            res, v, rows = analyze(f)
        except ValueError as e:
            out(f + ": " + str(e))
            continue
        tag = "POLAR" if v["polar"] else "nonpolar"
        out(f + ": " + v["shape"] + ", " + tag)
        if v["polar"] and (best is None or v["maxden"] > best[1]):
            best = (f, v["maxden"])
    if best:
        out("Largest dipole (est.): " + best[0])
        out("(polar + largest dEN)")


run("SHAPE", ["Analyze molecule/ion", "All Lewis forms + FC",
              "Compare polarity"],
    [do_analyze, do_forms, do_compare])
