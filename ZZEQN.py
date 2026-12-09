"""ZZEQN.py -- equation parser, balancer and balance checker.

Never run this file by itself. No side effects on import.
"""

from ZZNUM import signed, _gcd, _lcm
from ZZELEM import STATES, parse_formula

# ----------------------------------------------------------------------
# Equations
# ----------------------------------------------------------------------

def _state_at(s, i):
    """True if s[i:] starts with a state tag: Co2+(aq) is a charge."""
    for st in STATES:
        if s[i:i + len(st)] == st:
            return True
    return False


def _split_species(side):
    """Split one side on '+' that are not charge signs."""
    out = []
    cur = ""
    i = 0
    s = side.strip()
    while i < len(s):
        c = s[i]
        if c == "+":
            # charge sign if inside a ^ charge
            k = len(cur) - 1
            while k >= 0 and cur[k].isdigit():
                k -= 1
            j = i + 1
            while j < len(s) and s[j] == " ":
                j += 1
            if k >= 0 and cur[k] == "^":
                cur += c
            elif cur.strip() and (j == len(s) or s[j] == "+" or
                                  _state_at(s, i + 1)):
                cur += c
            elif cur.strip() == "":
                pass
            else:
                out.append(cur.strip())
                cur = ""
        else:
            cur += c
        i += 1
    if cur.strip():
        out.append(cur.strip())
    return out


def _lead_coef(sp):
    i = 0
    while i < len(sp) and (sp[i].isdigit() or sp[i] == " "):
        i += 1
    if i == 0:
        return 1, sp
    t = sp[:i].strip()
    return (int(t) if t else 1), sp[i:].strip()


def parse_equation(text):
    """'2Al + 3Co(NO3)2 -> ...' -> (left, right) lists of (coef, formula).

    Coefficients that are not typed are 1. Arrows: -> or = or >.
    """
    s = text.strip()
    for arrow in ("->", "=", ">", ":"):   # ":" is easy to type on the Evo
        if arrow in s:
            left, right = s.split(arrow, 1)
            break
    else:
        raise ValueError("Use -> or = between sides")
    sides = []
    for side in (left, right):
        items = []
        for sp in _split_species(side):
            c, f = _lead_coef(sp)
            if not f:
                raise ValueError("Empty species")
            parse_formula(f)
            items.append((c, f))
        if not items:
            raise ValueError("A side is empty")
        sides.append(items)
    return sides[0], sides[1]


def _element_rows(species):
    """species: list of formulas -> (elements, matrix rows incl. charge)."""
    elements = []
    comps = []
    has_charge = False
    for f in species:
        counts, charge = parse_formula(f)
        comps.append((counts, charge))
        if charge:
            has_charge = True
        for sym, n in counts:
            if sym not in elements:
                elements.append(sym)
    return elements, comps, has_charge


def check_balance(left, right):
    """Return (ok, lines) for given coefficients."""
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


def balance(left_formulas, right_formulas):
    """Return list of integer coefficients (left then right)."""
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
    # integer row reduction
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


def equation_text(left, right, coefs=None):
    """Build 'a A + b B -> c C' text."""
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


def balanced(text):
    """Parse and balance. Returns (left, right, coefs, steps)."""
    left, right = parse_equation(text)
    lf = [f for c, f in left]
    rf = [f for c, f in right]
    steps = []
    typed = [c for c, f in left] + [c for c, f in right]
    ok, unused = check_balance(left, right)
    if ok:
        coefs = typed
    else:
        coefs = balance(lf, rf)
    k = 0
    for c in coefs:
        k = _gcd(k, c)
    if not ok:
        coefs = [c // k for c in coefs]
    steps.append(equation_text(lf, rf, coefs))
    return lf, rf, coefs, steps
