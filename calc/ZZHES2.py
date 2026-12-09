def solve(target, steps):
    from ZZHES1 import _fdiv, _fmul, _fsub, _vector, ftext, parse_side_eq
    from ZZNUM1 import Num, add
    from ZZNUM2 import fdp
    if not steps:
        raise ValueError("Give the step equations")
    teq = parse_side_eq(target)
    seqs = [parse_side_eq(t) for t, dh in steps]
    every = teq[:]
    for e in seqs:
        every += e
    use_states = all([st for c, f, st in every])
    tv = _vector(teq, use_states)
    svs = [_vector(e, use_states) for e in seqs]
    keys = []
    for v in [tv] + svs:
        for k, c in v:
            if k not in keys:
                keys.append(k)
    def get(v, k):
        for kk, c in v:
            if kk == k:
                return c
        return (0, 1)
    n = len(steps)
    rows = []
    for k in keys:
        rows.append([get(sv, k) for sv in svs] + [get(tv, k)])
    piv_cols = []
    r = 0
    for col in range(n):
        p = None
        for i in range(r, len(rows)):
            if rows[i][col][0] != 0:
                p = i
                break
        if p is None:
            continue
        rows[r], rows[p] = rows[p], rows[r]
        pv = rows[r][col]
        rows[r] = [_fdiv(x, pv) for x in rows[r]]
        for i in range(len(rows)):
            if i != r and rows[i][col][0] != 0:
                f = rows[i][col]
                rows[i] = [_fsub(rows[i][j], _fmul(f, rows[r][j]))
                           for j in range(n + 1)]
        piv_cols.append(col)
        r += 1
    for i in range(r, len(rows)):
        if rows[i][n][0] != 0:
            raise ValueError("Steps can't make the target")
    mult = [(0, 1)] * n
    for i in range(len(piv_cols)):
        mult[piv_cols[i]] = rows[i][n]
    lines = []
    terms = []
    for i in range(n):
        m = mult[i]
        dh = steps[i][1]
        if m[0] == 0:
            lines.append("Step " + str(i + 1) + ": not used")
            continue
        how = "reverse, " if m[0] < 0 else ""
        mag = (abs(m[0]), m[1])
        how += "x" + ftext(mag)
        val = dh.v * m[0] / m[1]
        t = Num(val, None, dh.dp)
        terms.append(t)
        lines.append("Step " + str(i + 1) + ": " + how)
        lines.append("  " + fdp(dh.v, dh.dp) + " x " + ftext(m) +
                     " = " + fdp(val, dh.dp))
    total = add(*terms)
    lines.append("dH = " + fdp(total.v, total.dp) + " kJ")
    if not use_states:
        lines.append("(states ignored: not on all)")
    return mult, total, lines
