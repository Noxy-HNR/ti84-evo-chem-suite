_ROMAN = ('', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII')
def _ox_simple(counts, charge, notes):
    from ZZELE1 import zof
    from ZZELE2 import group_z
    from ZZELE3 import en_of, is_metal
    from ZZION3 import _typical_negative
    from ZZNUM2 import signed
    known = []
    unknown = []
    syms = [c[0] for c in counts]
    if len(counts) == 1:
        sym, n = counts[0]
        return [(sym, charge, n)]
    only_metals_besides_h = True
    for sym in syms:
        if sym != "H" and not is_metal(sym):
            only_metals_besides_h = False
    for sym, n in counts:
        gr = group_z(zof(sym))
        if sym == "F":
            known.append((sym, n, -1))
        elif gr == 1 and sym != "H":
            known.append((sym, n, 1))
        elif gr == 2:
            known.append((sym, n, 2))
        elif sym == "Al":
            known.append((sym, n, 3))
        elif sym == "H":
            known.append((sym, n, -1 if only_metals_besides_h else 1))
        elif sym == "O" and "F" not in syms:
            known.append((sym, n, -2))
        else:
            unknown.append((sym, n))
    if len(unknown) > 1:
        unknown.sort(key=lambda u: -en_of(u[0]))
        while len(unknown) > 1:
            sym, n = unknown.pop(0)
            q = _typical_negative(sym)
            known.append((sym, n, q))
            notes.append("Assumed " + sym + " " + signed(q))
    out = []
    rest = charge
    for sym, n, q in known:
        rest -= n * q
        out.append((sym, q, 1))
    if unknown:
        sym, n = unknown[0]
        out.append((sym, rest, n))
    elif rest != 0:
        notes.append("Sum check off by " + str(rest))
    return out
def oxidation_states(text):
    from ZZELE2 import counts_of, parse_formula
    from ZZELE3 import charge_text
    from ZZION1 import ion_lookup
    from ZZION3 import _frac_text, split_ionic
    counts, charge = parse_formula(text)
    notes = []
    steps = []
    sp = split_ionic(text) if not charge else None
    if sp and (ion_lookup(sp["an"]) or sp["cat"] == "NH4"):
        steps.append("Ions: " + sp["cat"] + charge_text(sp["catq"]) +
                     " + " + sp["an"] + charge_text(sp["anq"]))
        parts = []
        cc = counts_of(sp["cat"]) if sp["cat"] != "Hg2" else [["Hg", 2]]
        parts += _ox_simple(cc, sp["catq"] if sp["cat"] != "Hg2" else 2, notes)
        parts += _ox_simple(counts_of(sp["an"]), sp["anq"], notes)
    else:
        parts = _ox_simple(counts, charge, notes)
    rows = []
    for sym, num, den in parts:
        rows.append((sym, _frac_text(num, den)))
    seen = []
    for sym, val in rows:
        steps.append(sym + " = " + val)
        seen.append(sym)
    steps.append("Sum of ox. states = " + str(charge))
    for n in notes:
        steps.append(n)
    if "O" in seen and "F" not in seen:
        steps.append("(O = -2; peroxides are -1)")
    return rows, steps
def metal_info(sym):
    from ZZION1 import _METALS
    for row in _METALS:
        if row[0] == sym:
            return row
    return None
def anion_name(base):
    from ZZION1 import _MONO_ANION, ion_lookup
    hit = ion_lookup(base)
    if hit:
        return hit[1]
    for sym, q, nm in _MONO_ANION:
        if sym == base:
            return nm
    return base
def cation_name(base, charge):
    if base == "NH4":
        return "ammonium"
    if base == "Hg2":
        return "mercury(I)"
    if base == "H3O":
        return "hydronium"
    info = metal_info(base)
    if not info:
        return base
    if len(info[2]) > 1:
        return info[1] + "(" + _ROMAN[charge] + ")"
    return info[1]
def _paren(base, n):
    from ZZION1 import _single_element
    if n == 1:
        return base
    if _single_element(base):
        return base + str(n)
    return "(" + base + ")" + str(n)
