def split_ionic(text):
    from ZZELE1 import split_charge, strip_state
    from ZZELE3 import is_metal
    from ZZION1 import _MONO_ANION, ion_lookup
    from ZZION2 import _ACID_ALIASES, _top_units
    s, state = strip_state(text)
    s, ch = split_charge(s)
    if ch:
        return None
    for full, an in _ACID_ALIASES:
        if s == full:
            return {"cat": "H", "catq": 1, "ncat": 1, "an": an,
                    "anq": -1, "nan": 1}
    try:
        units = _top_units(s)
    except ValueError:
        return None
    if len(units) < 2:
        return None
    if s[:3] == "NH4" and len(s) > 3:
        cat, ncat = "NH4", 1
        try:
            rest_units = _top_units(s[3:])
        except ValueError:
            return None
    elif units[0][2] and units[0][0] == "NH4":
        cat, ncat = "NH4", units[0][1]
        rest_units = units[1:]
    elif units[0][2]:
        return None
    else:
        cat, ncat = units[0][0], units[0][1]
        rest_units = units[1:]
    if not rest_units:
        return None
    if cat == "Hg" and ncat == 2:
        cat, ncat = "Hg2", 1
    if cat != "NH4" and cat != "Hg2" and cat != "H" and not is_metal(cat):
        return None
    an, nan, anq = None, 1, None
    if len(rest_units) == 1 and rest_units[0][2]:
        an, nan = rest_units[0][0], rest_units[0][1]
        hit = ion_lookup(an)
        if not hit:
            return None
        anq = hit[0]
    else:
        joined = ""
        for u in rest_units:
            if u[2]:
                return None
            joined += u[0] + (str(u[1]) if u[1] != 1 else "")
        hit = ion_lookup(joined)
        if hit:
            an, anq = joined, hit[0]
        elif len(rest_units) == 1:
            for sym, q, nm in _MONO_ANION:
                if sym == rest_units[0][0] and sym != "H":
                    an, nan, anq = sym, rest_units[0][1], q
        if an is None:
            return None
    total = -anq * nan
    if total % ncat:
        return None
    catq = total // ncat
    if cat == "H" and (catq != 1 or an == "O"):
        return None
    if catq <= 0:
        return None
    return {"cat": cat, "catq": catq, "ncat": ncat, "an": an,
            "anq": anq, "nan": nan}
def _frac_text(num, den):
    from ZZNUM2 import _gcd, signed
    if den < 0:
        num, den = -num, -den
    k = _gcd(num, den) or 1
    num //= k
    den //= k
    s = signed(num)
    if num == 0:
        s = "0"
    if den != 1:
        s = s + "/" + str(den)
    return s
def _typical_negative(sym):
    from ZZELE1 import zof
    from ZZELE2 import group_z
    gr = group_z(zof(sym))
    if gr == 17:
        return -1
    if gr == 16:
        return -2
    if gr == 15:
        return -3
    if gr == 14:
        return -4
    return -1
