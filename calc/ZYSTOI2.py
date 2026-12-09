P_UNITS = 'pres'
T_UNITS = 'temp'
def do_convert():
    from ZZNUM1 import fmt, fnum, parse_num
    from ZZNUM2 import fdp
    from ZZNUM3 import convert, unit_info
    from ZZUI import ask, out, split_num_unit
    out("e.g. 3.2 nm -> pm, 25 C -> K")
    out("Prefixes da h k M G T P E Z Y")
    out(" d c m u(micro) n p f a z y")
    while True:
        s = ask("Value + unit? ")
        num, unit = split_num_unit(s)
        if not unit:
            out("Add a unit, e.g. 3.2 nm")
            continue
        break
    n = parse_num(num)
    to = ask("Convert to? ")
    v = convert(n.v, unit, to)
    f1, dim = unit_info(unit)
    if dim == "temp":
        out(fnum(n) + " " + unit + " = " + fdp(v, n.dp) + " " + to)
    else:
        out(fnum(n) + " " + unit + " = " + fmt(v, n.sf) + " " + to)
    if dim != "temp":
        f2, d2 = unit_info(to)
        out("(1 " + unit + " = " + fmt(f1 / f2, 6) + " " + to + ")")
def do_react():
    from ZZELE2 import molar_mass
    from ZZEQN3 import balanced
    from ZZGAS1 import ideal_gas
    from ZZNUM1 import Num, exact, fmt, fnum, g, parse_num
    from ZZNUM2 import div, mul
    from ZZSTO1 import amount_to_mol
    from ZZUI import ask, ask_int, ask_qty, ask_yes, lines, out, split_num_unit
    out("Known amount -> other species")
    eq = ask("Equation? ")
    lf, rf, coefs, steps = balanced(eq)
    lines(steps)
    sp = lf + rf
    for i in range(len(sp)):
        out(str(i + 1) + " " + sp[i])
    a = ask_int("Known species #? ", 1, len(sp))
    out("g, mol, or mL + M")
    n, st = amount_to_mol(ask("Amount? "), sp[a - 1])
    lines(st)
    b = ask_int("Find species #? ", 1, len(sp))
    nb = Num(n.v * coefs[b - 1] / coefs[a - 1], n.sf)
    fb = sp[b - 1]
    out("n " + fb + " = " + g(n.v, 5) + " x " + str(coefs[b - 1]) +
        "/" + str(coefs[a - 1]))
    out("  = " + fnum(nb) + " mol")
    mm, unused = molar_mass(fb)
    out("  = " + fnum(mul(nb, exact(mm))) + " g " + fb)
    c = ask("Its M (blank skip)? ")
    if c:
        Mb = parse_num(split_num_unit(c)[0])
        V = div(nb, Mb)
        out("V = n/M = " + fnum(V) + " L")
        out("  = " + fmt(V.v * 1000, V.sf) + " mL")
    if ask_yes("Gas V at P,T?"):
        P, pu = ask_qty("P (atm/torr/kPa)? ", P_UNITS, "atm")
        T, tu = ask_qty("T (K, or 25 C)? ", T_UNITS, "K")
        V, st = ideal_gas(P, None, nb, T)
        lines(st)
