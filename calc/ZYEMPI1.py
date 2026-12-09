def do_masses():
    from ZZELE1 import zof
    from ZZEMP1 import empirical, molecular
    from ZZUI import ask, ask_num, lines, out
    out("Element then grams or %.")
    out("Blank element to finish.")
    pairs = []
    while True:
        sym = ask("Element? ")
        if not sym:
            break
        if not zof(sym):
            out("Unknown element " + sym)
            continue
        v = ask_num(sym + " g or %? ")
        pairs.append((sym, v.v))
    if len(pairs) < 2:
        out("Need 2+ elements")
        return
    text, st = empirical(pairs)
    lines(st)
    M = ask_num("Molar mass (blank)? ", blank_ok=True)
    if M is not None:
        f, st = molecular(text, M.v)
        lines(st)
def do_combustion():
    from ZZEMP1 import combustion, molecular
    from ZZUI import ask, ask_num, lines, out
    out("CxHy(Oz) burned in O2.")
    s = ask_num("Sample g? ")
    c = ask_num("CO2 g? ")
    h = ask_num("H2O g? ")
    other = ask("3rd element (O)? ") or "O"
    text, st = combustion(s.v, c.v, h.v, other)
    lines(st)
    M = ask_num("Molar mass (blank)? ", blank_ok=True)
    if M is not None:
        f, st = molecular(text, M.v)
        lines(st)
def do_molecular():
    from ZZEMP1 import molecular
    from ZZUI import ask, ask_num, lines
    text = ask("Empirical formula? ")
    M = ask_num("Molar mass? ")
    f, st = molecular(text, M.v)
    lines(st)
