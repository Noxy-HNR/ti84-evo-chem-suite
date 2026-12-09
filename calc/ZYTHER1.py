def _pick(sp):
    from ZZTHE1 import find
    from ZZUI import ask, out
    rows = find(sp)
    if not rows:
        out(sp + ": not in table")
        return None
    if len(rows) == 1:
        return rows[0]
    out(sp + " has " + str(len(rows)) + " entries:")
    for i in range(len(rows)):
        out(str(i + 1) + " " + rows[i][0])
    while True:
        t = ask("Which? ")
        if t.isdigit() and 1 <= int(t) <= len(rows):
            return rows[int(t) - 1]
def _value(sp, row, k, name):
    from ZZNUM2 import parse_table
    from ZZUI import ask
    v = row[k] if row else None
    if v is None:
        t = ask(name + " of " + sp + "? ")
        if not t:
            return None
        return parse_table(t)
    return v
def do_reaction():
    from ZZEQN3 import balanced
    from ZZNUM2 import fdp
    from ZZTHE1 import crossover, k_from_dg, reaction, spontaneity
    from ZZUI import KEEP, ask, ask_yes, lines, out
    out("Include states, e.g.")
    out("CH4(g)+2O2(g)->CO2(g)+2H2O(l)")
    eq = ask("Equation? ")
    lf, rf, coefs, steps = balanced(eq)
    lines(steps)
    rows = {}
    for sp in lf + rf:
        rows[sp] = _pick(sp)
    res = {}
    for k, name, unit in ((1, "dH", "kJ"), (3, "dS", "J/K"), (2, "dG", "kJ")):
        vals = {}
        ok = True
        for sp in lf + rf:
            v = _value(sp, rows[sp], k, name + "f" if k != 3 else "S")
            if v is None:
                ok = False
                break
            vals[sp] = v
        if not ok:
            out(name + ": skipped (missing value)")
            continue
        tot, st = reaction(lf, rf, coefs, vals, name)
        out("-- " + name + " (products - reactants)")
        lines(st)
        out(name + " = " + fdp(tot.v, tot.dp) + " " + unit)
        res[name] = tot
    KEEP.clear()
    KEEP.update(res)
    KEEP["lf"] = lf
    KEEP["rf"] = rf
    KEEP["coefs"] = coefs
    if "dH" in res and "dS" in res:
        out(spontaneity(res["dH"], res["dS"]))
        T, st = crossover(res["dH"], res["dS"])
        lines(st)
    if "dG" in res:
        K, st = k_from_dg(res["dG"], 298.15)
        lines(st)
    if "dH" in res and ask_yes("Heat for a mass?"):
        _heat(res["dH"], lf, rf, coefs)
def _heat(dh, lf, rf, coefs):
    from ZZELE1 import strip_state
    from ZZELE2 import molar_mass
    from ZZNUM1 import Num, exact, fnum, g
    from ZZNUM2 import div, fdp, mul, times
    from ZZUI import ask, ask_num, out
    sp = ask("Which species? ")
    names = [strip_state(f)[0] for f in lf + rf]
    key = strip_state(sp)[0]
    if key not in names:
        out("Not in the equation")
        return
    i = names.index(key)
    m = ask_num("grams? ")
    mm, unused = molar_mass(key)
    mol = div(m, exact(mm))
    per = times(dh, 1.0 / coefs[i])
    q = mul(mol, Num(per.v, None, per.dp))
    out(fnum(m) + " g / " + g(mm, 6) + " = " + g(mol.v, 4) + " mol")
    out("q = " + g(mol.v, 4) + " x " + fdp(per.v, per.dp))
    out("  = " + fnum(q) + " kJ")
def do_gibbs_t():
    from ZZNUM2 import fdp
    from ZZTHE1 import gibbs_at, k_from_dg
    from ZZUI import KEEP, ask_num, ask_qty, lines, out
    if "dH" in KEEP and "dS" in KEEP:
        out("Using last reaction:")
        dh, ds = KEEP["dH"], KEEP["dS"]
        out("dH " + fdp(dh.v, dh.dp) + " kJ, dS " + fdp(ds.v, ds.dp) + " J/K")
    else:
        dh = ask_num("dH (kJ)? ")
        ds = ask_num("dS (J/K)? ")
    T = ask_qty("T (K or C)? ", "temp", "K")[0]
    dg, st = gibbs_at(dh, ds, T)
    lines(st)
    out("Spontaneous" if dg.v < 0 else "Not spontaneous")
    K, st = k_from_dg(dg, T.v)
    lines(st)
def do_lookup():
    from ZZNUM2 import fdp
    from ZZTHE1 import find
    from ZZUI import ask, out
    sp = ask("Species, e.g. CO2(g)? ")
    rows = find(sp)
    if not rows:
        out("Not in table")
    for label, h, gg, s in rows:
        out(label)
        out(" dHf " + (fdp(h.v, h.dp) if h else "---") + " kJ/mol")
        out(" dGf " + (fdp(gg.v, gg.dp) if gg else "---") + " kJ/mol")
        out(" S   " + (fdp(s.v, s.dp) if s else "---") + " J/mol K")
