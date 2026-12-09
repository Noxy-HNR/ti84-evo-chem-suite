"""STOICH.py -- balance, limiting reagent, % yield, solutions.

Shell program. Needs ZZELEM, ZZEQN, ZZGASL, ZZNUM, ZZSTO and ZZUI on the
calculator.
Type q at any prompt to return to the menu.

Equations: H2SO4 + NaOH -> Na2SO4 + H2O  (or = instead of ->).
Ion charges in equations use ^ : Co^2+ , NO3^-
Amounts: 8.8   8.8 g   0.20 mol   275 mL 0.725 M
"""

from ZZNUM import (parse_num, scale, fnum, fmt, fdp, g, exact, div, mul,
                   add, Num, convert, unit_info, unit_name)
from ZZELEM import molar_mass
from ZZEQN import parse_equation, check_balance, balanced
from ZZUI import (out, lines, ask, ask_num, ask_int, ask_yes, ask_qty, ask_f,
                  run, split_num_unit)
from ZZSTO import (amount_to_mol, limiting, ion_molarities, dilution,
                   density_solve)
from ZZGASL import ideal_gas, P_UNITS, T_UNITS, V_UNITS


def do_balance():
    eq = ask_f("Equation? ", "h2 + o2 : h2o  (: is ->)")
    lf, rf, coefs, steps = balanced(eq)
    lines(steps)


def do_check():
    out("Type coefficients as given.")
    eq = ask_f("Equation? ", "2h2 + o2 : 2h2o")
    left, right = parse_equation(eq)
    ok, rows = check_balance(left, right)
    lines(rows)
    out("BALANCED" if ok else "NOT balanced")


def do_limiting():
    eq = ask_f("Equation? ", "h2 + o2 : h2o")
    lf, rf, coefs, steps = balanced(eq)
    lines(steps)
    out("Amounts (blank = excess):")
    amounts = []
    for f in lf:
        t = ask(f + "? ")
        if t:
            mol, st = amount_to_mol(t, f)
            lines(st)
            amounts.append((f, mol))
    out("Products:")
    for i in range(len(rf)):
        out(str(i + 1) + " " + rf[i])
    k = ask_int("Which product? ", 1, len(rf))
    prod = rf[k - 1]
    actual = ask_num("Actual g (blank=skip)? ", blank_ok=True)
    res, st = limiting(lf, rf, coefs, amounts, prod, actual)
    lines(st)
    out("Theoretical: " + fnum(res["grams"]) + " g")
    if actual is not None:
        out("% yield = " + fnum(res["percent"]) + " %")
    if ask_yes("Gas volume?"):
        P, pu = ask_qty("P (atm/mmHg/kPa)? ", P_UNITS, "atm")
        T, tu = ask_qty("T (K, or 25 C)? ", T_UNITS, "K")
        V, st = ideal_gas(P, None, res["mol"], T)
        lines(st)


def do_molarity():
    out("M = n/V   x = unknown")
    f = ask_f("Solute formula? ", "nacl")
    M = ask_num("M (mol/L)? ", unknown_ok=True)
    t = ask("Solute g or mol (x)? ")
    V = ask_qty("V (mL/L)? ", V_UNITS, "mL", unknown_ok=True)
    V = None if V == "?" else V[0]
    M = None if M == "?" else M
    n = None
    if t not in ("x", "X", "?"):
        n, st = amount_to_mol(t, f)
        lines(st)
    if [M, n, V].count(None) != 1:
        raise ValueError("Exactly one x")
    mm, unused = molar_mass(f)
    if M is None:
        M = div(n, V)
        out("M = n/V = " + g(n.v, 5) + "/" + g(V.v, 4) + " L")
        out("  = " + fnum(M) + " M")
    elif n is None:
        n = mul(M, V)
        out("n = MV = " + fnum(M) + " x " + g(V.v, 4) + " L")
        out("  = " + fnum(n) + " mol")
        out("  x " + g(mm, 6) + " = " + fnum(mul(n, exact(mm))) + " g")
    else:
        V = div(n, M)
        out("V = n/M = " + g(n.v, 5) + "/" + fnum(M))
        out("  = " + fnum(V) + " L = " + fmt(V.v * 1000, V.sf) + " mL")
    rows, st = ion_molarities(M, f)
    lines(st)


def do_react():
    out("Known amount -> other species")
    eq = ask_f("Equation? ", "h2 + o2 : h2o")
    lf, rf, coefs, steps = balanced(eq)
    lines(steps)
    sp = lf + rf
    for i in range(len(sp)):
        out(str(i + 1) + " " + sp[i])
    a = ask_int("Known species #? ", 1, len(sp))
    out("e.g. 5.0 g, 0.20 mol, or")
    out("25.0 ml 0.100 m")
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


def do_dilution():
    out("M1V1 = M2V2; x = unknown")
    out("Use the same V units.")
    vals = []
    for p in ("M1? ", "V1? ", "M2? ", "V2? "):
        v = ask_num(p, unknown_ok=True)
        vals.append(None if v == "?" else v)
    r, st = dilution(vals[0], vals[1], vals[2], vals[3])
    lines(st)


def do_density():
    out("d = m/V; x = unknown")
    d = ask_num("d (g/mL)? ", unknown_ok=True)
    m = ask_num("m (g)? ", unknown_ok=True)
    v = ask_num("V (mL)? ", unknown_ok=True)
    r, st = density_solve(None if d == "?" else d,
                          None if m == "?" else m,
                          None if v == "?" else v)
    lines(st)


def do_convert():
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
    unit = unit_name(unit)
    to = unit_name(ask("Convert to? "))
    v = convert(n.v, unit, to)
    f1, dim = unit_info(unit)
    if dim == "temp":
        out(fnum(n) + " " + unit + " = " + fdp(v, n.dp) + " " + to)
    else:
        out(fnum(n) + " " + unit + " = " + fmt(v, n.sf) + " " + to)
    if dim != "temp":
        f2, d2 = unit_info(to)
        out("(1 " + unit + " = " + fmt(f1 / f2, 6) + " " + to + ")")


run("STOICH", ["Balance equation", "Check if balanced",
               "Limiting / % yield / gas", "Molarity (any var)",
               "Dilution M1V1=M2V2", "Density d=m/V",
               "Unit / prefix convert", "Moles A -> B, soln, gas"],
    [do_balance, do_check, do_limiting, do_molarity, do_dilution,
     do_density, do_convert, do_react])
