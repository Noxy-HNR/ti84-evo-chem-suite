import math
R_J = 8.31446
def crossover(dh, ds):
    from ZZNUM1 import fmt
    from ZZNUM2 import fdp
    if ds.v == 0:
        return None, ["dS = 0: no crossover"]
    T = dh.v * 1000.0 / ds.v
    lines = ["T = dH / dS = " + fdp(dh.v, dh.dp) + "e3 / " + fdp(ds.v, ds.dp)]
    if T <= 0:
        lines.append("T < 0: no crossover")
        return None, lines
    lines.append("  = " + fmt(T, 4) + " K")
    return T, lines
def spontaneity(dh, ds):
    if dh.v < 0 and ds.v > 0:
        return "spontaneous at all T"
    if dh.v > 0 and ds.v < 0:
        return "nonspontaneous at all T"
    if dh.v < 0 and ds.v < 0:
        return "spontaneous at LOW T"
    return "spontaneous at HIGH T"
def k_from_dg(dg, T):
    from ZZNUM1 import fmt, g
    x = -dg.v * 1000.0 / (R_J * T)
    if x > 700:
        return float("1e300"), ["K is huge (> 1e300)"]
    K = math.exp(x)
    return K, ["K = e^(-dG/RT)", "  = e^(" + g(x, 4) + ") = " + fmt(K, 3)]
_PARTS = ("ZZTDAT1", "ZZTDAT2", "ZZTDAT3", "ZZTDAT4")
def rows():
    import sys
    for name in _PARTS:
        data = __import__(name).DATA
        del sys.modules[name]
        for r in data:
            yield r
        data = None
def _comp(formula):
    from ZZELE2 import parse_formula
    counts, charge = parse_formula(formula)
    return sorted([(s, n) for s, n in counts]), charge
def find(text):
    from ZZELE1 import strip_state
    base, state = strip_state(text)
    want = _comp(base)
    st = state[1:-1] if state else ""
    syms = [sym for sym, n in want[0]]
    out = []
    for r in rows():
        f, sfull, h, gg, s = r.split("|")
        if st and sfull.split(";")[0] != st:
            continue
        hit = True
        for sym in syms:
            if sym not in f:
                hit = False
        if not hit or _comp(f) != want:
            continue
        out.append((f + "(" + sfull + ")", _val(h), _val(gg), _val(s)))
    return out
def _val(t):
    from ZZNUM1 import exact, parse_num
    if t == "x":
        return None
    if t == "0":
        return exact(0)
    return parse_num(t)
def reaction(left, right, coefs, values, which):
    from ZZNUM1 import add
    from ZZNUM2 import fdp, times
    steps = []
    parts = []
    nl = len(left)
    for k in range(len(left) + len(right)):
        sp = (left + right)[k]
        v = values[sp]
        c = coefs[k]
        term = times(v, c if k >= nl else -c)
        parts.append(term)
        steps.append(("+" if k >= nl else "-") + " " + str(c) + " x " + fdp(v.v, v.dp) + " " + sp)
    tot = add(*parts)
    steps.append(which + " = " + fdp(tot.v, tot.dp))
    return tot, steps
def gibbs_at(dh, ds, T):
    from ZZNUM1 import Num, g
    from ZZNUM2 import fdp, mul
    tds = mul(T, Num(ds.v / 1000.0, ds.sf))
    dg = Num(dh.v - tds.v, None, min(_dp(dh), _dp(tds)))
    steps = ["dG = dH - T dS",
             "   = " + fdp(dh.v, dh.dp) + " - (" + g(T.v, 5) + ")(" + g(ds.v / 1000.0, 4) + ")",
             "   = " + fdp(dg.v, dg.dp) + " kJ"]
    return dg, steps
def _dp(n):
    return n.dp if n.dp is not None else 6
_DIATOMIC = ("H", "N", "O", "F", "Cl", "Br", "I")
def standard_element(sym):
    from ZZELE2 import parse_formula
    for r in rows():
        f, st, h, gg, s = r.split("|")
        if h != "0":
            continue
        counts, ch = parse_formula(f)
        if ch == 0 and len(counts) == 1 and counts[0][0] == sym:
            return f, st.replace(";", ", "), counts[0][1], True
    if sym in _DIATOMIC:
        return sym + "2", "g", 2, False
    return sym, "s", 1, False
def _gcd(a, b):
    while b:
        a, b = b, a % b
    return a
def frac_text(num, den):
    k = _gcd(abs(num), abs(den)) or 1
    num //= k
    den //= k
    if den == 1:
        return "" if num == 1 else str(num)
    return str(num) + "/" + str(den) + " "
