"""MEASURE.py -- sig figs, scientific notation, compound units,
dosage by weight, isotope average mass.

Shell program. Needs ZZFORM, ZZUI and ZZMEAS on the calculator.
Type q at any prompt to return to the menu.
"""

from ZZFORM import Num, parse_num, fnum, fdp
from ZZUI import out, lines, ask, ask_num, split_num_unit, run
from ZZMEAS import (sf_calc, describe_sf, to_sci, to_decimal,
                    convert_compound, dosage, dose_volume,
                    isotope_average, isotope_split)


def do_count():
    t = ask("Number? ")
    n, rows = describe_sf(t)
    lines(rows)
    out("sci: " + to_sci(n))


def do_calc():
    out("+ - * / ( ), 4.5e-3 ok")
    out("Rule applied each step.")
    r, steps = sf_calc(ask("Expression? "))
    lines(steps)
    out("Answer: " + fnum(r))
    if r.sf is not None:
        out("(" + str(r.sf) + " sig figs)")


def do_sci():
    out("Type 0.00450 or 4.50e-3")
    t = ask("Number? ")
    n = parse_num(t.replace("x10^", "e").replace("*10^", "e"))
    out("sci: " + to_sci(n))
    out("dec: " + to_decimal(n))


def _qty(prompt):
    while True:
        num, unit = split_num_unit(ask(prompt))
        if not unit:
            out("Add a unit, e.g. 2.7 g/cm3")
            continue
        return parse_num(num), unit


def do_units():
    out("e.g. 2.7 g/cm3 -> kg/m3")
    out("km/h, mg/kg, J/g C, mol/L")
    n, u = _qty("Value + unit? ")
    to = ask("Convert to? ").replace(" ", "")
    r, k, steps = convert_compound(n, u, to)
    lines(steps)


def do_dose():
    out("Rate e.g. 5.0 mg/kg")
    rate, ru = _qty("Dose rate? ")
    w, wu = _qty("Weight (kg/lb)? ")
    amt, top, unit, steps = dosage(rate, ru, w, wu)
    lines(steps)
    t = ask("Split into N doses? ")
    if t.isdigit() and int(t) > 1:
        each = Num(amt.v / int(t), amt.sf)
        out(fnum(amt) + " / " + t + " = " + fnum(each) + " " + top + " each")
    out("Conc. e.g. 25 mg/mL")
    c = ask("Conc (blank skip)? ")
    if c:
        num, cu = split_num_unit(c)
        v, vu, steps = dose_volume(amt, top, parse_num(num), cu)
        lines(steps)


def do_isotope():
    out("1 average from masses+%")
    out("2 % from average (2 isotopes)")
    k = ask("Choice? ")
    if k == "2":
        avg = ask_num("Average mass? ")
        m1 = ask_num("Isotope 1 mass? ")
        m2 = ask_num("Isotope 2 mass? ")
        x, steps = isotope_split(avg, m1, m2)
        lines(steps)
        return
    out("Mass then %; x = missing %")
    out("blank mass ends")
    rows = []
    while True:
        m = ask_num("Mass " + str(len(rows) + 1) + "? ", blank_ok=True)
        if m is None:
            break
        p = ask_num("  % ? ", unknown_ok=True)
        rows.append((m, None if p == "?" else p))
    avg, steps = isotope_average(rows)
    lines(steps)
    out("Average: " + fdp(avg.v, avg.dp) + " u")


run("MEASURE", ["Count sig figs", "Sig-fig calculator",
                "Sci notation <-> decimal", "Compound unit convert",
                "Dosage by weight", "Isotope average mass"],
    [do_count, do_calc, do_sci, do_units, do_dose, do_isotope])
