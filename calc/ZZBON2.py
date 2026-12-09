_ORDER_SYM = ('', '-', '=', '#')
def bond_key(text):
    from ZZBON1 import _rank
    from ZZELE1 import zof
    s = text.strip()
    tag = ""
    if "(" in s:
        k = s.index("(")
        tag = s[k:]
        s = s[:k]
    for i in range(1, len(s)):
        o = _order_of(s[i])
        if o:
            a = s[:i]
            b = s[i + 1:]
            if not zof(a) or not zof(b):
                raise ValueError("Bad bond: " + text)
            if _rank(b) < _rank(a) or (_rank(a) == _rank(b) == 99 and b < a):
                a, b = b, a
            return a + _ORDER_SYM[o] + b + tag
    raise ValueError("Bond needs - = or #: " + text)
def bond_default(key):
    from ZZBON1 import BOND_TABLE
    for row in BOND_TABLE:
        k, v = row.split("|")
        if bond_key(k) == key:
            return float(v)
    return None
def _order_of(ch):
    if ch == "-":
        return 1
    if ch == "=":
        return 2
    if ch in "#~%":
        return 3
    return 0
def _lcm(a, b):
    x, y = a, b
    while y:
        x, y = y, x % y
    return a * b // x
def born_haber_terms(metal, mq, nonmetal, nq, diatomic=True):
    l = _lcm(mq, nq)
    a = l // mq
    b = l // nq
    formula = metal + (str(a) if a > 1 else "") + nonmetal + (str(b) if b > 1 else "")
    terms = [("sub", "Sublimation " + metal, a)]
    for i in range(1, mq + 1):
        terms.append(("ie" + str(i), "IE" + str(i) + " " + metal, a))
    if diatomic:
        terms.append(("be", "Bond energy " + nonmetal + "2", b / 2.0))
    else:
        terms.append(("atom", "Atomization " + nonmetal, b))
    terms.append(("ea1", "EA1 " + nonmetal + " (released)", -b))
    for i in range(2, nq + 1):
        terms.append(("ea" + str(i), "EA" + str(i) + " " + nonmetal + " (absorbed)", b))
    terms.append(("lat", "Lattice energy", -1))
    return formula, a, b, terms
def born_haber_solve(terms, values, dhf):
    from ZZBON3 import _coef, _short
    from ZZNUM1 import Num, add, exact, fnum, neg
    from ZZNUM2 import fdp, times
    unknown = None
    for key, label, coef in terms:
        if values.get(key) is None:
            if unknown is not None:
                raise ValueError("Only one unknown")
            unknown = (key, label, coef)
    if dhf is None:
        if unknown is not None:
            raise ValueError("Only one unknown")
        unknown = ("dhf", "dHf", None)
    if unknown is None:
        raise ValueError("Leave one value blank/?")
    steps = []
    parts = []
    for key, label, coef in terms:
        v = values.get(key)
        if v is None:
            continue
        sign_v = abs(v.v) if key[:2] in ("ea", "la") else v.v
        n = Num(sign_v, v.sf, v.dp)
        term = times(n, coef)
        parts.append(term)
        steps.append(_short(label) + ": " + _coef(coef) + fdp(n.v, n.dp) + " = " + fdp(term.v, term.dp))
    known = add(*parts) if parts else exact(0)
    if unknown[0] == "dhf":
        res = known
        steps.append("dHf = sum = " + fdp(res.v, res.dp))
        return "dhf", res, steps
    steps.append("Known sum = " + fdp(known.v, known.dp))
    steps.append("dHf = " + fnum(dhf))
    rest = add(dhf, neg(known))
    val = Num(rest.v / unknown[2], None, rest.dp)
    if unknown[0] == "lat":
        steps.append("U(form) = dHf - sum")
        steps.append("  = " + fdp(rest.v, rest.dp) + " kJ/mol")
        steps.append("Lattice energy = " + fdp(val.v, val.dp))
        steps.append("(sign: + to separate ions,")
        steps.append(" - if defined as formation)")
    else:
        steps.append(_short(unknown[1]) + " = " + fdp(val.v, val.dp))
        if unknown[0][:2] == "ea":
            steps.append("(entered as magnitude)")
    return unknown[0], val, steps
