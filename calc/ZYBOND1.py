def _bonds_for(f):
    from ZZBON1 import molecule_bonds, parse_bond_list
    from ZZUI import ask, out
    bl = molecule_bonds(f)
    if bl is not None:
        return bl
    out(f + " not in library.")
    out("Type bonds, e.g. C-H:3 C=O")
    return parse_bond_list(ask("Bonds? "))
def do_enthalpy():
    from ZZBON1 import bond_enthalpy, needed_bonds
    from ZZBON2 import bond_default
    from ZZELE2 import molar_mass
    from ZZEQN3 import balanced
    from ZZNUM1 import Num, exact, fnum, g
    from ZZNUM2 import div, fdp, mul, parse_table, times
    from ZZUI import ask, ask_num, ask_yes, lines, out
    out("Gas-phase equation:")
    eq = ask("Equation? ")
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
        f = ask("Which species? ")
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
    from ZZBON2 import born_haber_solve, born_haber_terms
    from ZZNUM2 import parse_table
    from ZZUI import ask, lines, out
    out("Ionic solid MaXb.")
    metal = ask("Metal symbol? ")
    mq = int(ask("Cation charge (1-3)? ") or "1")
    nonm = ask("Nonmetal symbol? ")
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
    from ZZBON3 import rank_bonds
    from ZZUI import ask, lines, out
    out("e.g. C#O C=O C-O")
    keys = ask("Bonds? ").replace(",", " ").split()
    rows, notes = rank_bonds(keys)
    lines(rows)
    lines(notes)
def do_lookup():
    from ZZBON2 import bond_default, bond_key
    from ZZUI import ask, out
    k = bond_key(ask("Bond? "))
    d = bond_default(k)
    out(k + ": " + (str(int(d)) + " kJ/mol" if d else "not in table"))
    out("(course table; a question")
    out(" may give its own value)")
