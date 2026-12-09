P_UNITS = 'pres'
T_UNITS = 'temp'
V_UNITS = 'vol'
def do_balance():
    from ZZEQN3 import balanced
    from ZZUI import ask, lines
    eq = ask("Equation? ")
    lf, rf, coefs, steps = balanced(eq)
    lines(steps)
def do_check():
    from ZZEQN1 import parse_equation
    from ZZEQN2 import check_balance
    from ZZUI import ask, lines, out
    out("Type coefficients as given.")
    eq = ask("Equation? ")
    left, right = parse_equation(eq)
    ok, rows = check_balance(left, right)
    lines(rows)
    out("BALANCED" if ok else "NOT balanced")
def do_limiting():
    from ZZEQN3 import balanced
    from ZZGAS1 import ideal_gas
    from ZZNUM1 import fnum
    from ZZSTO1 import amount_to_mol
    from ZZSTO2 import limiting
    from ZZUI import ask, ask_int, ask_num, ask_qty, ask_yes, lines, out
    eq = ask("Equation? ")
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
    from ZZELE2 import molar_mass
    from ZZNUM1 import exact, fmt, fnum, g
    from ZZNUM2 import div, mul
    from ZZSTO1 import amount_to_mol
    from ZZSTO2 import ion_molarities
    from ZZUI import ask, ask_num, ask_qty, lines, out
    out("M = n/V   x = unknown")
    f = ask("Solute formula? ")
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
def do_dilution():
    from ZZSTO2 import dilution
    from ZZUI import ask_num, lines, out
    out("M1V1 = M2V2; x = unknown")
    out("Use the same V units.")
    vals = []
    for p in ("M1? ", "V1? ", "M2? ", "V2? "):
        v = ask_num(p, unknown_ok=True)
        vals.append(None if v == "?" else v)
    r, st = dilution(vals[0], vals[1], vals[2], vals[3])
    lines(st)
def do_density():
    from ZZSTO2 import density_solve
    from ZZUI import ask_num, lines, out
    out("d = m/V; x = unknown")
    d = ask_num("d (g/mL)? ", unknown_ok=True)
    m = ask_num("m (g)? ", unknown_ok=True)
    v = ask_num("V (mL)? ", unknown_ok=True)
    r, st = density_solve(None if d == "?" else d,
                          None if m == "?" else m,
                          None if v == "?" else v)
    lines(st)
