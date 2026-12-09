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
    from ZZELE1 import strip_state
    from ZZELE2 import parse_formula
    from ZZEQN1 import _split_species
    for arrow in ("->", "=", ">", ":"):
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
