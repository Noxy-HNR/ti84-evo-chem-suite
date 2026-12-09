def do_count():
    from ZZMEA1 import describe_sf, to_sci
    from ZZUI import ask, lines, out
    t = ask("Number? ")
    n, rows = describe_sf(t)
    lines(rows)
    out("sci: " + to_sci(n))
def do_calc():
    from ZZMEA1 import sf_calc
    from ZZNUM1 import fnum
    from ZZUI import ask, lines, out
    out("+ - * / ( ), 4.5e-3 ok")
    out("Rule applied each step.")
    r, steps = sf_calc(ask("Expression? "))
    lines(steps)
    out("Answer: " + fnum(r))
    if r.sf is not None:
        out("(" + str(r.sf) + " sig figs)")
def do_sci():
    from ZZMEA1 import to_sci
    from ZZMEA2 import to_decimal
    from ZZNUM1 import parse_num
    from ZZUI import ask, out
    out("Type 0.00450 or 4.50e-3")
    t = ask("Number? ")
    n = parse_num(t.replace("x10^", "e").replace("*10^", "e"))
    out("sci: " + to_sci(n))
    out("dec: " + to_decimal(n))
def do_units():
    from ZZMEA2 import convert_compound
    from ZZUI import ask, lines, out
    out("e.g. 2.7 g/cm3 -> kg/m3")
    out("km/h, mg/kg, J/g C, mol/L")
    n, u = _qty("Value + unit? ")
    to = ask("Convert to? ").replace(" ", "")
    r, k, steps = convert_compound(n, u, to)
    lines(steps)
def _qty(prompt):
    from ZZNUM1 import parse_num
    from ZZUI import ask, out, split_num_unit
    while True:
        num, unit = split_num_unit(ask(prompt))
        if not unit:
            out("Add a unit, e.g. 2.7 g/cm3")
            continue
        return parse_num(num), unit
def do_dose():
    from ZZMEA3 import dosage, dose_volume
    from ZZNUM1 import Num, fnum, parse_num
    from ZZUI import ask, lines, out, split_num_unit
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
    from ZZMEA3 import isotope_average, isotope_split
    from ZZNUM2 import fdp
    from ZZUI import ask, ask_num, lines, out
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
