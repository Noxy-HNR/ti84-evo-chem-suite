def to_decimal(n):
    from ZZNUM1 import fmt
    from ZZNUM2 import fdp
    if n.dp is None:
        return fmt(n.v, 6)
    t = fdp(n.v, n.dp)
    if n.dp < 0 or (n.dp == 0 and "." not in t):
        return t + "  (zeros not sig)"
    return t
def convert_compound(n, from_u, to_u):
    from ZZNUM1 import Num, fnum
    k = unit_ratio(from_u, to_u)
    r = Num(n.v * k, n.sf)
    steps = ["1 " + from_u + " = " + _k(k) + " " + to_u,
             fnum(n) + " " + from_u + " x " + _k(k),
             " = " + fnum(r) + " " + to_u]
    return r, k, steps
_SI = (("mass", 1e-3, (("kg", 1),)),
       ("len", 1.0, (("m", 1),)),
       ("vol", 1e-3, (("m", 3),)),
       ("area", 1.0, (("m", 2),)),
       ("amt", 1.0, (("mol", 1),)),
       ("conc", 1000.0, (("mol", 1), ("m", -3))),
       ("time", 1.0, (("s", 1),)),
       ("freq", 1.0, (("s", -1),)),
       ("energy", 1.0, (("kg", 1), ("m", 2), ("s", -2))),
       ("force", 1.0, (("kg", 1), ("m", 1), ("s", -2))),
       ("power", 1.0, (("kg", 1), ("m", 2), ("s", -3))),
       ("pres", 101325.0, (("kg", 1), ("m", -1), ("s", -2))),
       ("temp", 1.0, (("K", 1),)))
_EXTRA = (("h", 3600.0, "time"), ("d", 86400.0, "time"),
          ("day", 86400.0, "time"), ("wk", 604800.0, "time"),
          ("yr", 3.1536e7, "time"))
def _power(tok):
    if "^" in tok:
        core, p = tok.split("^", 1)
        return core, int(p)
    j = len(tok)
    while j > 0 and tok[j - 1].isdigit():
        j -= 1
    if j > 0 and tok[j - 1] == "-" and j < len(tok):
        j -= 1
    if 0 < j < len(tok):
        return tok[:j], int(tok[j:])
    return tok, 1
def _one(core):
    from ZZNUM3 import unit_info
    for name, f, dim in _EXTRA:
        if core == name:
            return f, [("s", 1)]
    if core in ("C", "F", "degC", "degF"):
        return (1.0 if "C" in core else 5.0 / 9.0), [("K", 1)]
    f, dim = unit_info(core)
    for d, sf, base in _SI:
        if d == dim:
            return f * sf, [list(b) for b in base]
    raise ValueError("Can't use " + core + " here")
def _merge(dims, more, p):
    for b, e in more:
        for item in dims:
            if item[0] == b:
                item[1] += e * p
                break
        else:
            dims.append([b, e * p])
def compound(text):
    s = text.strip().replace("(", " ").replace(")", " ")
    s = s.replace("*", " ").replace("\u00b7", " ")
    if not s:
        raise ValueError("No unit")
    parts = s.split("/")
    factor = 1.0
    dims = []
    for k in range(len(parts)):
        sign = 1 if k == 0 else -1
        for tok in parts[k].split():
            core, p = _power(tok)
            if not core:
                raise ValueError("Bad unit: " + tok)
            f, base = _one(core)
            factor *= f ** (p * sign)
            _merge(dims, base, p * sign)
    return factor, [d for d in dims if d[1] != 0]
def _same(a, b):
    def key(d):
        return sorted([x[0] + str(x[1]) for x in d])
    return key(a) == key(b)
def dims_text(dims):
    if not dims:
        return "(no units)"
    top = [b + (str(e) if e != 1 else "") for b, e in dims if e > 0]
    bot = [b + (str(-e) if e != -1 else "") for b, e in dims if e < 0]
    t = " ".join(top) or "1"
    if bot:
        t += "/" + " ".join(bot)
    return t
def unit_ratio(from_u, to_u):
    f1, d1 = compound(from_u)
    f2, d2 = compound(to_u)
    if not _same(d1, d2):
        raise ValueError(dims_text(d1) + " vs " + dims_text(d2))
    return f1 / f2
def _k(k):
    return "%.6g" % k
