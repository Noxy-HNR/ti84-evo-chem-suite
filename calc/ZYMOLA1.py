def do_mass():
    from ZZELE2 import molar_mass
    from ZZUI import ask, lines, out
    f = ask("Formula? ")
    m, steps = molar_mass(f)
    lines(steps)
    out("Answer: " + ("%.2f" % m) + " g/mol")
def do_percent():
    from ZZELE2 import percent_comp
    from ZZUI import ask, out
    f = ask("Formula? ")
    rows, total = percent_comp(f)
    out("M = " + ("%.3f" % total) + " g/mol")
    for sym, pct in rows:
        out(sym + ": " + ("%.2f" % pct) + " %")
def do_convert():
    from ZZELE2 import molar_mass
    from ZZNUM1 import exact, fnum, g
    from ZZNUM2 import div, mul
    from ZZUI import ask, ask_num, out
    f = ask("Formula? ")
    m, unused = molar_mass(f)
    out("M = " + ("%.3f" % m) + " g/mol")
    out("Give grams OR blank:")
    grams = ask_num("grams? ", blank_ok=True)
    if grams is not None:
        mol = div(grams, exact(m))
        out(fnum(grams) + " g / " + g(m, 6))
        out(" = " + fnum(mol) + " mol")
        out(" = " + g(mol.v * 6.02214e23, mol.sf or 4) + " units")
        return
    mol = ask_num("moles? ")
    grams = mul(mol, exact(m))
    out(fnum(mol) + " mol x " + g(m, 6))
    out(" = " + fnum(grams) + " g")
def do_valence():
    from ZZELE2 import total_valence
    from ZZUI import ask, lines, out
    out("Charge: SO4^2-, NH4+")
    f = ask("Formula? ")
    total, steps = total_valence(f)
    lines(steps)
def do_ox():
    from ZZION4 import oxidation_states
    from ZZUI import ask, lines, out
    out("Charge: SO4^2-, NH4+")
    f = ask("Formula? ")
    rows, steps = oxidation_states(f)
    lines(steps)
def do_ionic():
    from ZZION5 import ionic_formula
    from ZZNAM1 import element_pair
    from ZZUI import ask, lines, out
    out("Fe3+ / iron(III), I- / iodide")
    out("or two elements: Mg, N")
    c = ask("Cation? ")
    a = ask("Anion? ")
    if c[-1:] not in "+-" and a[-1:] not in "+-" and "(" not in c + a:
        try:
            formula, name, steps = element_pair(c.strip(), a.strip())
            lines(steps)
            out("Name: " + name)
            return
        except ValueError:
            pass
    formula, name, steps = ionic_formula(c, a)
    lines(steps)
    out("Name: " + name)
def do_name():
    from ZZNAM1 import formula_from_name
    from ZZNAM2 import name_any
    from ZZUI import ask, out
    out("Formula -> name, or a")
    out("covalent name -> formula")
    t = ask("Formula or name? ").strip()
    if " " in t and t == t.lower():
        f = formula_from_name(t)
        out(t + " = " + f)
        out("molecular (covalent)")
        return
    kind, nm = name_any(t)
    out(t + ": " + kind)
    out(nm if nm else "No name rule for this")
