LETTERS = 'spdfgh'
def do_check():
    from ZZQN1 import check_qn
    from ZZUI import ask, ask_int, lines, out
    n = ask_int("n? ")
    l = ask_int("l? ")
    ml = ask_int("ml? ")
    ms = _ms(ask("ms (+1/2 or -1/2)? "))
    ok, rows = check_qn(n, l, ml, ms)
    out("VALID" if ok else "NOT allowed")
    lines(rows)
def _ms(text):
    t = text.replace(" ", "")
    if t in ("+1/2", "1/2", "+.5", ".5", "0.5", "+0.5", "+"):
        return 0.5
    if t in ("-1/2", "-.5", "-0.5", "-"):
        return -0.5
    return 9
def do_sets():
    from ZZQN1 import parse_subshell, sets_for
    from ZZUI import ask, out
    n, l = parse_subshell(ask("Subshell (4s, 3d)? "))
    out("n=" + str(n) + " l=" + str(l) + " ml=-" + str(l) + "..+" + str(l))
    for s in sets_for(n, l):
        out("(" + str(s[0]) + ", " + str(s[1]) + ", " + str(s[2]) + ", " + s[3] + ")")
def do_count():
    from ZZQN1 import count_electrons
    from ZZUI import ask, ask_int, out
    out("Blank = any value")
    n = ask_int("n? ", 1, 9)
    l = ask_int("l? ", 0, 8, blank_ok=True)
    ml = ask_int("ml? ", -8, 8, blank_ok=True)
    t = ask("ms? ")
    ms = _ms(t) if t else None
    if ms == 9:
        out("ms must be +1/2 or -1/2")
        return
    c = count_electrons(n, l, ml, ms)
    out("Max electrons: " + str(c))
def do_config():
    from ZZCHE1 import name
    from ZZCHE2 import electron_configuration
    from ZZQN2 import config_element
    from ZZUI import ask, lines, out
    out("e.g. [Xe]6s2 4f14 5d4")
    sym, z, st = config_element(ask("Config? "), electron_configuration)
    lines(st)
    out(sym + " = " + name(z))
def _mass_no(t):
    i = 0
    while i < len(t) and t[i].isdigit():
        i += 1
    if i:
        return int(t[:i]), t[i:]
    if "-" in t:
        head, tail = t.rsplit("-", 1)
        if tail.isdigit() and head:
            return int(tail), head
    return None, t
def _boxes(shells):
    from ZZCHE2 import hund_fill, unpaired
    from ZZCHE3 import box_row_text
    top = max([n for n, l, c in shells])
    rows = []
    unp = 0
    for n, l, c in shells:
        if n == top or c < 2 * (2 * l + 1):
            b = hund_fill(l, c)
            unp += unpaired(b)
            rows.append(str(n) + LETTERS[l] + " " + box_row_text(b))
    rows.append("unpaired e-: " + str(unp) +
                (" (para)" if unp else " (dia)"))
    return rows
def do_atom():
    from ZZCHE1 import name
    from ZZCHE2 import block_of, config_string, electron_configuration, group_label, ion_configuration, is_exception, valence_electrons
    from ZZCHE3 import period_of
    from ZZELE1 import zof
    from ZZUI import ask, lines, out
    out("Te, Fe3+, 37Cl, Cl-37, 2H")
    t = ask("Atom? ").replace(" ", "")
    if not t:
        out("Type a symbol, e.g. Te")
        return
    A, t = _mass_no(t)
    q = 0
    if t[-1:] in "+-":
        from ZZION2 import parse_ion
        base, q = parse_ion(t)
    else:
        base = t
    z = zof(base)
    if not z:
        out("Unknown element")
        return
    out(name(z) + " Z=" + str(z))
    out("protons " + str(z) + ", electrons " + str(z - q))
    if A is not None:
        if A < z:
            out("Mass number < Z ?")
        else:
            out("neutrons = " + str(A) + " - " + str(z) + " = " + str(A - z))
    out("valence e- " + str(valence_electrons(z)) + " (neutral)")
    out("shells (period) " + str(period_of(z)))
    out("group " + group_label(z) + ", " + block_of(z) + "-block")
    shells = ion_configuration(z, q) if q else electron_configuration(z)
    out(config_string(shells))
    if is_exception(z) and not q:
        out("! breaks Aufbau")
    if shells:
        lines(_boxes(shells))
def _pos(sym):
    from ZZCHE3 import group_of, period_of
    from ZZELE1 import zof
    z = zof(sym)
    if not z:
        raise ValueError("Unknown element " + sym)
    gr = group_of(z) or 3
    return period_of(z), gr
_IE_EXC = (("Be", "B"), ("Mg", "Al"), ("N", "O"), ("P", "S"),
           ("As", "Se"), ("Zn", "Ga"))
