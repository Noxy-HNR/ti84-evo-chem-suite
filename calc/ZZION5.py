def ionic_formula(cation, anion):
    from ZZELE3 import charge_text
    from ZZION2 import parse_ion
    from ZZION4 import _paren, anion_name, cation_name
    from ZZNUM2 import _lcm, signed
    cb, cq = parse_ion(cation)
    ab, aq = parse_ion(anion)
    if cq <= 0 or aq >= 0:
        raise ValueError("Need a cation (+) and anion (-)")
    l = _lcm(cq, -aq)
    nc = l // cq
    na = l // -aq
    if cb == "Hg2":
        formula = "Hg2" + _paren(ab, na)
    else:
        formula = _paren(cb, nc) + _paren(ab, na)
    name = cation_name(cb, cq) + " " + anion_name(ab)
    steps = [
        "Cation " + cb + charge_text(cq) + ", anion " + ab + charge_text(aq),
        "LCM of charges = " + str(l),
        str(nc) + " x (" + signed(cq) + ") + " + str(na) + " x (" + str(aq) + ") = 0",
        "Formula: " + formula,
    ]
    return formula, name, steps
def ionic_name(text):
    from ZZION3 import split_ionic
    from ZZION4 import anion_name, cation_name
    sp = split_ionic(text)
    if not sp:
        return None
    if sp["cat"] == "H":
        return "acid: H+ + " + anion_name(sp["an"])
    return cation_name(sp["cat"], sp["catq"]) + " " + anion_name(sp["an"])
