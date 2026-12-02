"""ZZMEAS.py -- support module for MEASURE: sig-fig arithmetic,
scientific notation, compound units, dosage and isotope averages.

Never run this file by itself. No side effects on import.
"""

from ZZFORM import (Num, parse_num, count_sf, add, mul, div, neg, fnum,
                    fmt, fdp, g, unit_info)


# ----------------------------------------------------------------------
# Sig-fig calculator: + - * / ( ) with the rule applied at each step
# ----------------------------------------------------------------------

def _tokens(text):
    s = text.replace(" ", "").replace("\u1d07", "e")
    s = s.replace("x10^", "e").replace("*10^", "e").replace("X10^", "e")
    toks = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in "+-*/()":
            toks.append(c)
            i += 1
            continue
        if c.isdigit() or c == ".":
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == "."):
                j += 1
            if j < len(s) and s[j] in "eE":
                k = j + 1
                if k < len(s) and s[k] in "+-":
                    k += 1
                if k < len(s) and s[k].isdigit():
                    j = k
                    while j < len(s) and s[j].isdigit():
                        j += 1
            toks.append(s[i:j])
            i = j
            continue
        raise ValueError("Unexpected " + c)
    return toks


class _Calc:
    def __init__(self, text):
        self.t = _tokens(text)
        self.i = 0
        self.steps = []
        if not self.t:
            raise ValueError("Type an expression")

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("Expression ends early")
        self.i += 1
        return tok

    def expr(self):
        a = self.term()
        while self.peek() in ("+", "-"):
            op = self.take()
            b = self.term()
            r = add(a, b if op == "+" else neg(b))
            self.steps.append(fnum(a) + " " + op + " " + fnum(b) + " = " +
                              g(r.v, 8) + " -> " + fdp(r.v, r.dp) +
                              " (" + _places(r.dp) + ")")
            a = r
        return a

    def term(self):
        a = self.factor()
        while self.peek() in ("*", "/"):
            op = self.take()
            b = self.factor()
            r = mul(a, b) if op == "*" else div(a, b)
            self.steps.append(fnum(a) + " " + op + " " + fnum(b) + " = " +
                              g(r.v, 8) + " -> " + fnum(r) + " (" +
                              str(r.sf) + " sf)")
            a = r
        return a

    def factor(self):
        tok = self.take()
        if tok == "-":
            return neg(self.factor())
        if tok == "+":
            return self.factor()
        if tok == "(":
            v = self.expr()
            if self.take() != ")":
                raise ValueError("Missing )")
            return v
        if tok in ")*/":
            raise ValueError("Misplaced " + tok)
        return parse_num(tok)


def _places(dp):
    if dp is None:
        return "exact"
    if dp > 0:
        return str(dp) + " decimal" + ("s" if dp != 1 else "")
    if dp == 0:
        return "ones place"
    return "10^" + str(-dp) + " place"


def sf_calc(text):
    """Evaluate with the sig-fig rule at every step. -> (Num, steps)."""
    c = _Calc(text)
    r = c.expr()
    if c.peek() is not None:
        raise ValueError("Extra input: " + c.peek())
    return r, c.steps


def describe_sf(text):
    """Sig figs and last significant place of a typed number."""
    n = parse_num(text)
    sf, dp = count_sf(text.strip().replace("\u1d07", "e"))
    rows = [text.strip() + ": " + str(sf) + " sig fig" + ("s" if sf != 1 else ""),
            "last sig digit: " + _places(dp)]
    t = text.strip()
    if "." not in t and "e" not in t.lower() and t.rstrip("0") != t:
        rows.append("trailing zeros, no point:")
        rows.append(" not significant")
    return n, rows


def to_sci(n):
    """Num -> mantissa x 10^e text at its sig figs."""
    if n.v == 0:
        return "0"
    sf = n.sf or 4
    t = ("%." + str(sf - 1) + "e") % n.v
    m, e = t.split("e")
    return m + " x 10^" + str(int(e))


def to_decimal(n):
    """Num -> plain decimal at its sig figs."""
    if n.dp is None:
        return fmt(n.v, 6)
    t = fdp(n.v, n.dp)
    if n.dp < 0 or (n.dp == 0 and "." not in t):
        return t + "  (zeros not sig)"
    return t


# ----------------------------------------------------------------------
# Compound units: g/cm3, kg/m^3, km/h, mg/kg, J/(g C), mol/L
# ----------------------------------------------------------------------

# named dimension -> (factor to SI, SI base exponents)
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
    """'cm3' 'cm^3' 's^-2' 's-1' -> (core, power)."""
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
    """Single unit -> (SI factor, [(base, exp)])."""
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
    """'g/cm3' -> (SI factor, dims). '/' starts the denominator; a
    second '/' stays in it (a/b/c = a/(b c)). Spaces, * or . join."""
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
    """How many to_u in one from_u."""
    f1, d1 = compound(from_u)
    f2, d2 = compound(to_u)
    if not _same(d1, d2):
        raise ValueError(dims_text(d1) + " vs " + dims_text(d2))
    return f1 / f2


def _k(k):
    return "%.6g" % k


def convert_compound(n, from_u, to_u):
    """Num in from_u -> (Num in to_u, factor, steps)."""
    k = unit_ratio(from_u, to_u)
    r = Num(n.v * k, n.sf)
    steps = ["1 " + from_u + " = " + _k(k) + " " + to_u,
             fnum(n) + " " + from_u + " x " + _k(k),
             " = " + fnum(r) + " " + to_u]
    return r, k, steps


# ----------------------------------------------------------------------
# Dosage by body weight
# ----------------------------------------------------------------------

def dosage(rate, rate_unit, weight, weight_unit):
    """rate in e.g. mg/kg (or mg/kg/day); weight in e.g. lb.

    Returns (Num amount, amount unit, steps)."""
    if "/" not in rate_unit:
        raise ValueError("Rate needs a /, e.g. mg/kg")
    top, rest = rate_unit.split("/", 1)
    dens = rest.replace("/", " ").split()
    wt = None
    for d in dens:
        try:
            f, dim = unit_info(d)
        except ValueError:
            continue
        if dim == "mass":
            wt = d
            break
    if wt is None:
        raise ValueError("Rate must be per kg/lb/g")
    others = [d for d in dens if d != wt]
    steps = []
    w = weight
    if weight_unit != wt:
        k = unit_ratio(weight_unit, wt)
        w = Num(weight.v * k, weight.sf)
        steps.append(fnum(weight) + " " + weight_unit + " x " +
                     _k(k) + " = " + fnum(w) + " " + wt)
    amt = mul(rate, w)
    unit = top + ("/" + "/".join(others) if others else "")
    steps.append(fnum(rate) + " " + rate_unit + " x " + fnum(w) + " " + wt)
    steps.append(" = " + fnum(amt) + " " + unit)
    return amt, top, unit, steps


def dose_volume(amt, amt_unit, conc, conc_unit):
    """amount (mg) / concentration (mg/mL) -> volume."""
    if "/" not in conc_unit:
        raise ValueError("Conc. needs a /, e.g. mg/mL")
    top, vol_u = conc_unit.split("/", 1)
    a = amt
    steps = []
    if top != amt_unit:
        k = unit_ratio(amt_unit, top)
        a = Num(amt.v * k, amt.sf)
        steps.append(fnum(amt) + " " + amt_unit + " = " + fnum(a) + " " + top)
    v = div(a, conc)
    steps.append(fnum(a) + " " + top + " / " + fnum(conc) + " " + conc_unit)
    steps.append(" = " + fnum(v) + " " + vol_u)
    return v, vol_u, steps


# ----------------------------------------------------------------------
# Isotopes
# ----------------------------------------------------------------------

def isotope_average(rows):
    """rows: [(Num mass, Num percent or None)]. One None = the rest.
    Returns (Num average, steps)."""
    missing = [i for i in range(len(rows)) if rows[i][1] is None]
    if len(missing) > 1:
        raise ValueError("Only one % can be x")
    if not rows:
        raise ValueError("Give at least one isotope")
    steps = []
    rows = list(rows)
    if missing:
        known = [r[1] for r in rows if r[1] is not None]
        rest = add(Num(100), *[neg(k) for k in known]) if known else Num(100)
        rows[missing[0]] = (rows[missing[0]][0], rest)
        steps.append("missing % = 100 - others")
        steps.append(" = " + fdp(rest.v, rest.dp) + " %")
    terms = []
    for m, pct in rows:
        t = mul(m, Num(pct.v / 100.0, pct.sf))
        terms.append(t)
        steps.append(fnum(m) + " x " + fnum(Num(pct.v / 100.0, pct.sf)) +
                     " = " + fnum(t))
    total = 0.0
    for m, pct in rows:
        total += pct.v
    if abs(total - 100.0) > 0.5:
        steps.append("! % add to " + g(total, 5) + ", not 100")
    avg = add(*terms)
    steps.append("sum = " + fdp(avg.v, avg.dp) + " u")
    return avg, steps


def isotope_split(avg, m1, m2):
    """Two isotopes: abundances from the average mass."""
    if m1.v == m2.v:
        raise ValueError("Masses must differ")
    x = (avg.v - m2.v) / (m1.v - m2.v)
    if x < 0 or x > 1:
        raise ValueError("Average is not between masses")
    sf = min([n.sf for n in (avg, m1, m2) if n.sf] or [4])
    steps = ["avg = x m1 + (1-x) m2",
             "x = (avg - m2)/(m1 - m2)",
             "  = " + fmt(x, sf),
             "m1: " + fmt(x * 100, sf) + " %",
             "m2: " + fmt((1 - x) * 100, sf) + " %"]
    return x, steps
