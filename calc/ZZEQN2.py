def balance(left_formulas, right_formulas):
    from ZZEQN1 import _element_rows
    from ZZNUM2 import _gcd, _lcm
    species = list(left_formulas) + list(right_formulas)
    elements, comps, has_charge = _element_rows(species)
    nl = len(left_formulas)
    ns = len(species)
    rows = []
    for sym in elements:
        row = []
        for i in range(ns):
            n = 0
            for s2, k in comps[i][0]:
                if s2 == sym:
                    n = k
            row.append(n if i < nl else -n)
        rows.append(row)
    if has_charge:
        rows.append([comps[i][1] if i < nl else -comps[i][1] for i in range(ns)])
    m = [list(r) for r in rows]
    pivots = []
    r = 0
    for c in range(ns):
        p = None
        for i in range(r, len(m)):
            if m[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        for i in range(len(m)):
            if i != r and m[i][c] != 0:
                a = m[r][c]
                b = m[i][c]
                m[i] = [a * m[i][j] - b * m[r][j] for j in range(ns)]
                k = 0
                for v in m[i]:
                    k = _gcd(k, v)
                if k > 1:
                    m[i] = [v // k for v in m[i]]
        pivots.append(c)
        r += 1
        if r == len(m):
            break
    free = [c for c in range(ns) if c not in pivots]
    if len(free) == 0:
        raise ValueError("Cannot balance: check formulas")
    if len(free) > 1:
        raise ValueError("More than one way to balance")
    f = free[0]
    t = 1
    for i in range(len(pivots)):
        t = _lcm(t, abs(m[i][pivots[i]]))
    x = [0] * ns
    x[f] = t
    for i in range(len(pivots)):
        c = pivots[i]
        x[c] = -m[i][f] * t // m[i][c]
    k = 0
    for v in x:
        k = _gcd(k, v)
    x = [v // k for v in x]
    if x[0] < 0:
        x = [-v for v in x]
    for v in x:
        if v <= 0:
            raise ValueError("Cannot balance: check formulas")
    return x
def check_balance(left, right):
    from ZZEQN1 import _element_rows
    from ZZNUM2 import signed
    species = [f for c, f in left] + [f for c, f in right]
    elements, comps, has_charge = _element_rows(species)
    nl = len(left)
    coefs = [c for c, f in left] + [c for c, f in right]
    lines = []
    ok = True
    for sym in elements:
        a = 0
        b = 0
        for i in range(len(species)):
            for s2, n in comps[i][0]:
                if s2 == sym:
                    if i < nl:
                        a += coefs[i] * n
                    else:
                        b += coefs[i] * n
        mark = "ok" if a == b else "NO"
        if a != b:
            ok = False
        lines.append(sym + ": " + str(a) + " vs " + str(b) + "  " + mark)
    a = sum(coefs[i] * comps[i][1] for i in range(nl))
    b = sum(coefs[i] * comps[i][1] for i in range(nl, len(species)))
    if has_charge or a or b:
        mark = "ok" if a == b else "NO"
        if a != b:
            ok = False
        lines.append("charge: " + signed(a) + " vs " + signed(b) + "  " + mark)
    return ok, lines
def equation_text(left, right, coefs=None):
    out = []
    k = 0
    for side in (left, right):
        parts = []
        for f in side:
            c = coefs[k] if coefs else 1
            k += 1
            parts.append((str(c) if c != 1 else "") + f)
        out.append(" + ".join(parts))
    return out[0] + " -> " + out[1]
