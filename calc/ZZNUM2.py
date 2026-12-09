import math
def fdp(x, dp):
    from ZZNUM1 import fmt
    if dp is None:
        return fmt(x, 4)
    step = 10.0 ** (-dp)
    r = math.floor(abs(x) / step + 0.5 + 1e-9) * step
    if x < 0:
        r = -r
    if dp < 0:
        return str(int(r))
    if dp == 0:
        t = str(int(r))
        return t + "." if t[-1:] == "0" and t != "0" else t
    return ("%." + str(dp) + "f") % r
def parse_table(text):
    from ZZNUM1 import Num, parse_num
    t = text.strip()
    if "." not in t and "e" not in t and "E" not in t and t:
        t = t + "."
    n = parse_num(t)
    if n.v == 0:
        return Num(0)
    return n
def times(n, k):
    from ZZNUM1 import Num
    return Num(n.v * k, None, n.dp)
def _minsf(nums):
    best = None
    for n in nums:
        if n.sf is not None and (best is None or n.sf < best):
            best = n.sf
    return best
def div(a, b):
    from ZZNUM1 import Num
    if b.v == 0:
        raise ValueError("Division by zero.")
    return Num(a.v / b.v, _minsf((a, b)))
def mul(*nums):
    from ZZNUM1 import Num
    v = 1.0
    for n in nums:
        v *= n.v
    return Num(v, _minsf(nums))
def signed(n):
    n = int(n)
    if n > 0:
        return "+" + str(n)
    return str(n)
def _gcd(a, b):
    a = abs(a)
    b = abs(b)
    while b:
        a, b = b, a % b
    return a
def _lcm(a, b):
    return abs(a * b) // _gcd(a, b)
PREFIXES = (
    ("da", 1e1), ("h", 1e2), ("k", 1e3), ("M", 1e6), ("G", 1e9),
    ("T", 1e12), ("P", 1e15), ("E", 1e18), ("Z", 1e21), ("Y", 1e24),
    ("d", 1e-1), ("c", 1e-2), ("m", 1e-3), ("u", 1e-6),
    ("\u00b5", 1e-6), ("\u03bc", 1e-6), ("n", 1e-9), ("p", 1e-12),
    ("f", 1e-15), ("a", 1e-18), ("z", 1e-21), ("y", 1e-24),
)
UNITS = (
    ("lb", "mass", 453.59237, False), ("oz", "mass", 28.350, False),
    ("ton", "mass", 907184.74, False), ("t", "mass", 1e6, False),
    ("Da", "mass", 1.66054e-24, True), ("u", "mass", 1.66054e-24, False),
    ("amu", "mass", 1.66054e-24, False),
    ("in", "len", 0.0254, False), ("ft", "len", 0.3048, False),
    ("yd", "len", 0.9144, False), ("mi", "len", 1609.3, False),
    ("qt", "vol", 1 / 1.0569, False), ("floz", "vol", 0.029574, False),
    ("gal", "vol", 3.7854, False), ("eV", "energy", 1.6022e-19, True),
    ("N", "force", 1.0, True), ("W", "power", 1.0, True),
    ("min", "time", 60.0, False), ("hr", "time", 3600.0, False),
    ("g", "mass", 1.0, True), ("m", "len", 1.0, True),
    ("L", "vol", 1.0, True), ("l", "vol", 1.0, True),
    ("mol", "amt", 1.0, True), ("M", "conc", 1.0, True),
    ("s", "time", 1.0, True), ("J", "energy", 1.0, True),
    ("cal", "energy", 4.184, True), ("Pa", "pres", 1 / 101325.0, True),
    ("bar", "pres", 1 / 1.01325, True), ("atm", "pres", 1.0, False),
    ("mmHg", "pres", 1 / 760.0, False), ("torr", "pres", 1 / 760.0, False),
    ("psi", "pres", 1 / 14.696, False), ("Hz", "freq", 1.0, True),
    ("K", "temp", 1.0, False), ("C", "temp", "C", False),
    ("F", "temp", "F", False),
)
def _split_power(u):
    s = u.replace("^", "")
    if s[-1:] in "23" and len(s) > 1 and not s[-2:-1].isdigit():
        return s[:-1], int(s[-1])
    return s, 1
def _unit_exact(core):
    for sym, dim, f, pre in UNITS:
        if core == sym:
            return f, dim
    for sym, dim, f, pre in UNITS:
        if not pre or len(core) <= len(sym) or core[-len(sym):] != sym:
            continue
        head = core[:-len(sym)]
        for p, pf in PREFIXES:
            if head == p:
                return f * pf, dim
    return None
