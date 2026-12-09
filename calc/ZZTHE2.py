def formation(text):
    from ZZELE1 import strip_state
    from ZZELE2 import parse_formula
    from ZZTHE1 import frac_text, standard_element
    base, state = strip_state(text)
    counts, ch = parse_formula(base)
    if ch:
        raise ValueError("Formation is for neutral compounds")
    parts = []
    notes = []
    for sym, n in counts:
        f, st, atoms, known = standard_element(sym)
        parts.append(frac_text(n, atoms) + f + "(" + st + ")")
        if not known:
            notes.append(f + "(" + st + ") assumed")
    eq = " + ".join(parts) + " -> " + base + (state or "")
    if not state:
        notes.append("add the compound's state")
    return eq, notes
