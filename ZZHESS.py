"""ZZHESS.py -- support module for THERMO: Hess's law.

Finds the multiple of each given step that adds up to the target
equation (exact fractions, so reversals and x1/2 come out exactly),
then adds the step enthalpies. Never run this file by itself.
"""

from ZZNUM import Num, add, fdp
from ZZELEM import parse_formula, strip_state
from ZZEQN import _split_species


# fractions are (num, den) with den > 0
def _norm(a, b):
    if b < 0:
        a, b = -a, -b
    x, y = abs(a), b
    while y:
        x, y = y, x % y
    k = x or 1
    return (a // k, b // k)


def _fsub(p, q):
    return _norm(p[0] * q[1] - q[0] * p[1], p[1] * q[1])


def _fmul(p, q):
    return _norm(p[0] * q[0], p[1] * q[1])


def _fdiv(p, q):
    return _norm(p[0] * q[1], p[1] * q[0])


def ftext(p):
    if p[1] == 1:
        return str(p[0])
    return str(p[0]) + "/" + str(p[1])


def _coef(sp):
    """'3/2 O2(g)' '1.5O2' '2 H2O' -> ((num, den), species)."""
    i = 0
    while i < len(sp) and (sp[i].isdigit() or sp[i] in "./ "):
        i += 1
    t = sp[:i].replace(" ", "")
    rest = sp[i:].strip()
    if not t:
        return (1, 1), rest
    if "/" in t:
        a, b = t.split("/", 1)
        if not a or not b or int(b) == 0:
            raise ValueError("Bad coefficient " + t)
        return _norm(int(a), int(b)), rest
    if "." in t:
        whole, frac = t.split(".", 1)
        den = 10 ** len(frac)
        return _norm(int(whole or "0") * den + int(frac or "0"), den), rest
    return (int(t), 1), rest


def parse_side_eq(text):
    """-> list of ((num, den), formula, state) with right side positive."""
    for arrow in ("->", "=", ">", ":"):   # ":" is easy to type on the Evo
        if arrow in text:
            left, right = text.split(arrow, 1)
            break
    else:
        raise ValueError("Use -> between sides")
    out = []
    for side, sign in ((left, -1), (right, 1)):
        items = _split_species(side)
        if not items:
            raise ValueError("A side is empty")
        for sp in items:
            c, rest = _coef(sp)
            if not rest:
                raise ValueError("Empty species")
            f, st = strip_state(rest)
            parse_formula(f)
            out.append(((c[0] * sign, c[1]), f, st))
    return out


def _vector(eq, use_states):
    vec = []
    for c, f, st in eq:
        key = f + (st if use_states else "")
        for item in vec:
            if item[0] == key:
                item[1] = _norm(item[1][0] * c[1] + c[0] * item[1][1],
                                item[1][1] * c[1])
                break
        else:
            vec.append([key, c])
    return vec


def solve(target, steps):
    """target: equation text. steps: [(equation text, Num dH)].

    Returns (multipliers [(num, den)], Num dH total, lines)."""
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
    # Gauss-Jordan elimination over fractions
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
