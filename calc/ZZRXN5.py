STRONG_ACIDS = ('HCl', 'HBr', 'HI', 'HNO3', 'HClO4', 'HClO3', 'H2SO4')
def acid_info(formula):
    from ZZELE1 import strip_state
    from ZZION3 import split_ionic
    s = strip_state(formula)[0]
    sp = split_ionic(s)
    if not sp or sp["cat"] != "H":
        return None
    n = sp["ncat"]
    kind = ("mono", "di", "tri")[n - 1] if n <= 3 else str(n)
    return {"protons": n, "kind": kind + "protic",
            "strong": s in STRONG_ACIDS, "anion": sp["an"]}
_E = ("e", "e-", "e^-", "e^1-", "e1-")
def _no_electrons(text):
    from ZZEQN1 import _split_species
    for arrow in ("->", "=", ">", ":"):
        if arrow in text:
            left, right = text.split(arrow, 1)
            break
    else:
        raise ValueError("Use -> between sides")
    sides = []
    found = []
    for side in (left, right):
        keep = []
        e = False
        for sp in _split_species(side):
            t = sp.replace(" ", "").lstrip("0123456789")
            if t in _E:
                e = True
            else:
                keep.append(sp)
        sides.append(" + ".join(keep))
        found.append(e)
    return sides[0] + " -> " + sides[1], found[0], found[1]
def _num(t):
    if "/" in t:
        a, b = t.split("/")
        return float(a) / float(b)
    return float(t)
def ox_map(formula):
    from ZZELE1 import strip_state
    from ZZION4 import oxidation_states
    rows, st = oxidation_states(strip_state(formula)[0])
    out = []
    for sym, val in rows:
        out.append((sym, val, _num(val)))
    return out
def redox(text):
    from ZZELE1 import strip_state
    from ZZEQN1 import parse_equation
    clean, el, er = _no_electrons(text)
    left, right = parse_equation(clean)
    lm = [(f, ox_map(f)) for c, f in left]
    rm = [(f, ox_map(f)) for c, f in right]
    rows = []
    for f, m in lm + rm:
        rows.append(strip_state(f)[0] + ": " +
                    " ".join([s + v for s, v, x in m]))
    changes = []
    for fl, ml in lm:
        for sym, vl, xl in ml:
            for fr, mr in rm:
                for sym2, vr, xr in mr:
                    if sym2 == sym and abs(xr - xl) > 1e-9:
                        kind = "oxidized" if xr > xl else "reduced"
                        item = (sym, vl, vr, kind, fl)
                        if item not in changes:
                            changes.append(item)
    ox_agent = []
    red_agent = []
    for sym, a, b, kind, fl in changes:
        if kind == "oxidized" and fl not in red_agent:
            red_agent.append(fl)
        if kind == "reduced" and fl not in ox_agent:
            ox_agent.append(fl)
    note = None
    if el and not er:
        note = "e- on left: reduction half"
    elif er and not el:
        note = "e- on right: oxidation half"
    return {"changes": changes, "ox_agent": ox_agent,
            "red_agent": red_agent, "rows": rows, "note": note}
def _base(f):
    from ZZELE1 import strip_state
    from ZZION3 import split_ionic
    s = strip_state(f)[0]
    if s == "NH3":
        return True
    sp = split_ionic(s)
    return bool(sp) and sp["an"] in ("OH", "CO3", "HCO3")
