"""ZZNUM.py -- numbers with significant figures, constants, units
and text wrapping. Shared by every exam tool.

Never run this file by itself. No side effects on import. Split from
the old ZZFORM so the calculator compiles smaller files.
"""

import math

# Course constants sheet ("Fundamental constants")
NA = 6.02214e23          # 1/mol
R_ATM = 0.0820574        # L atm / (mol K)
R_J = 8.31446            # J / (mol K)
H_PLANCK = 6.62607e-34   # J s
C_LIGHT = 299792458.0    # m/s (exact)
K_B = 1.38065e-23        # J/K
E_CHARGE = 1.60218e-19   # C
F_CONST = 96485.3        # C/mol
R_Y = 2.17987e-18        # J (Rydberg energy)
KW = 1.01e-14            # ion product of water at 25 C


# ----------------------------------------------------------------------
# Significant figures
# ----------------------------------------------------------------------

class Num:
    """A measured value. sf None means exact (counts, coefficients).

    dp is the decimal place of the last significant digit: 2 for 0.53,
    0 for 760., -1 for 50. It drives the addition rule.
    """

    def __init__(self, v, sf=None, dp=None):
        self.v = float(v)
        self.sf = sf
        self.dp = dp
        if sf is not None and dp is None:
            self.dp = _dp_from_sf(self.v, sf)
        if dp is not None and sf is None:
            self.sf = _sf_from_dp(self.v, dp)


def _mag(v):
    if v == 0:
        return 0
    a = abs(v)
    e = int(math.floor(math.log10(a)))
    # correct log10 rounding (matters if floats are single precision)
    if 10.0 ** (e + 1) <= a:
        e += 1
    elif 10.0 ** e > a:
        e -= 1
    return e


def _dp_from_sf(v, sf):
    return sf - 1 - _mag(v)


def _sf_from_dp(v, dp):
    sf = _mag(v) + 1 + dp
    if sf < 1:
        sf = 1
    return sf


def exact(v):
    return Num(v)


def count_sf(text):
    """Return (sig figs, decimal place) for a typed number string."""
    s = text.strip()
    if s[:1] in "+-":
        s = s[1:]
    exp = 0
    for mark in ("e", "E", "\u1d07"):
        if mark in s:
            s, e = s.split(mark, 1)
            exp = int(e)
            break
    if "." in s:
        whole, frac = s.split(".", 1)
        digits = (whole + frac).lstrip("0")
        sf = len(digits)
        if sf == 0:
            sf = 1
        dp = len(frac) - exp
    else:
        digits = s.lstrip("0")
        stripped = digits.rstrip("0")
        sf = len(stripped)
        if sf == 0:
            sf = 1
        dp = -(len(digits) - len(stripped)) - exp
    return sf, dp


def parse_num(text):
    """Parse a typed number, keeping its significant figures."""
    s = text.strip().replace("\u1d07", "e").replace("E", "e")
    if not s:
        raise ValueError("Enter a number.")
    try:
        v = float(s)
    except ValueError:
        raise ValueError("Not a number: " + text)
    if v != v or abs(v) > 1e300:
        raise ValueError("Number too large: " + text)
    sf, dp = count_sf(s)
    return Num(v, sf, dp)


def parse_table(text):
    """Parse a table value (bond energy, IE, EA): a whole number such
    as 460 is read as known to the ones place, like 460."""
    t = text.strip()
    if "." not in t and "e" not in t and "E" not in t and t:
        t = t + "."
    n = parse_num(t)
    if n.v == 0:
        return Num(0)            # a typed 0 (element dHf) is exact
    return n


def _minsf(nums):
    best = None
    for n in nums:
        if n.sf is not None and (best is None or n.sf < best):
            best = n.sf
    return best


def mul(*nums):
    v = 1.0
    for n in nums:
        v *= n.v
    return Num(v, _minsf(nums))


def div(a, b):
    if b.v == 0:
        raise ValueError("Division by zero.")
    return Num(a.v / b.v, _minsf((a, b)))


def add(*nums):
    """Addition rule: keep the fewest decimal places."""
    v = 0.0
    dp = None
    for n in nums:
        v += n.v
        if n.dp is not None and (dp is None or n.dp < dp):
            dp = n.dp
    if dp is None:
        return Num(v)
    return Num(v, None, dp)


def neg(n):
    return Num(-n.v, n.sf, n.dp)


def scale(n, k):
    """Multiply by an exact factor."""
    return Num(n.v * k, n.sf)


def times(n, k):
    """Exact count x value as repeated addition: keeps the decimal
    place (2 x 812 = 1624, not 1.62e3). Used for bond tallies."""
    return Num(n.v * k, None, n.dp)


def fmt(x, sf=4):
    """Format x to sf significant figures in calculator-friendly text."""
    if sf is None:
        sf = 4
    if sf < 1:
        sf = 1
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    a = abs(x) * (1 + 1e-12)        # round half up, not to float error
    e = _mag(a)
    m = round(a / (10.0 ** e), sf - 1)
    if m >= 10:
        m = m / 10.0
        e += 1
    if e >= 6 or e < -3 or e >= sf:
        digits = ("%." + str(sf - 1) + "f") % m
        return sign + digits + "e" + str(e)
    decimals = sf - 1 - e
    if decimals < 0:
        decimals = 0
    text = ("%." + str(decimals) + "f") % (m * 10.0 ** e)
    if decimals == 0 and e == sf - 1 and text[-1:] == "0":
        text = text + "."
    return sign + text


def fnum(n):
    """Format a Num at its own significant figures."""
    return fmt(n.v, n.sf)


def fdp(x, dp):
    """Format x to a fixed decimal place (addition-rule answers)."""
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


def g(x, n=5):
    """Plain working-digit formatting for intermediate steps."""
    return fmt(x, n)


def signed(n):
    """'+3' / '-2' / '0' without the plus-sign format flag."""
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


# ----------------------------------------------------------------------
# Units with SI prefixes (course prefix table, da through Y / d through y)
# ----------------------------------------------------------------------

PREFIXES = (
    ("da", 1e1), ("h", 1e2), ("k", 1e3), ("M", 1e6), ("G", 1e9),
    ("T", 1e12), ("P", 1e15), ("E", 1e18), ("Z", 1e21), ("Y", 1e24),
    ("d", 1e-1), ("c", 1e-2), ("m", 1e-3), ("u", 1e-6),
    ("\u00b5", 1e-6), ("\u03bc", 1e-6), ("n", 1e-9), ("p", 1e-12),
    ("f", 1e-15), ("a", 1e-18), ("z", 1e-21), ("y", 1e-24),
)

# symbol, dimension, factor to the dimension's base unit, prefixable
# bases: mass g, length m, volume L, amount mol, conc M (mol/L),
# pressure atm, energy J, time s, temperature K
UNITS = (
    # course conversion sheet (non-SI units)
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

DIM_NAMES = (("mass", "g"), ("len", "m"), ("vol", "L"), ("amt", "mol"),
             ("conc", "M"), ("time", "s"), ("energy", "J"),
             ("pres", "atm"), ("freq", "Hz"), ("temp", "K"),
             ("area", "m2"), ("force", "N"), ("power", "W"))


def _split_power(u):
    """'cm^3' / 'cm3' -> ('cm', 3)."""
    s = u.replace("^", "")
    if s[-1:] in "23" and len(s) > 1 and not s[-2:-1].isdigit():
        return s[:-1], int(s[-1])
    return s, 1


def _unit_exact(core):
    """Case-sensitive match of prefix+base. -> (factor, dim) or None."""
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


def unit_info(text):
    """Parse a unit such as nm, kPa, mL, cm3, ug, mmHg, C.

    Returns (factor, dim): value_in_base = value * factor (factor is
    'C' or 'F' for temperatures). Exact case first, so Mg is megagram
    and mg milligram; if nothing matches exactly, a case-insensitive
    match is tried (kpa, ml, mmhg), preferring the smaller prefix."""
    u = text.strip()
    if not u:
        raise ValueError("No unit")
    core, power = _split_power(u)
    hit = _unit_exact(core)
    if hit is None:
        low = core.lower()
        best = None
        for sym, dim, f, pre in UNITS:
            if low == sym.lower():
                best = (f, dim)
                break
        if best is None:
            for sym, dim, f, pre in UNITS:
                if not pre or len(low) <= len(sym) or low[-len(sym):] != sym.lower():
                    continue
                head = low[:-len(sym)]
                for p, pf in PREFIXES:
                    if head == p.lower() and (best is None or pf < best[0] / f):
                        best = (f * pf, dim)
        hit = best
    if hit is None:
        raise ValueError("Unknown unit: " + text)
    f, dim = hit
    if power == 1:
        return f, dim
    if dim != "len":
        raise ValueError("Only lengths take ^2 / ^3")
    if power == 3:
        return (f ** 3) * 1000.0, "vol"      # 1 m3 = 1000 L
    return f ** 2, "area"


def unit_name(text):
    """A typed unit as it is written: kpa -> kPa, ml -> mL, c -> C."""
    u = text.strip()
    core, power = _split_power(u)
    tail = u[len(core):]
    if _unit_exact(core) is not None:
        if core[-1:] == "l" and core[-3:] != "mol":
            return core[:-1] + "L" + tail
        return u
    low = core.lower()
    for sym, dim, f, pre in UNITS:
        if low == sym.lower():
            return sym + tail
    best = None
    for sym, dim, f, pre in UNITS:
        if pre and len(low) > len(sym) and low[-len(sym):] == sym.lower():
            for p, pf in PREFIXES:
                if low[:-len(sym)] == p.lower() and (best is None or pf < best[0]):
                    best = (pf, p + sym)
    return best[1] + tail if best else u


def base_unit(dim):
    for d, u in DIM_NAMES:
        if d == dim:
            return u
    return dim


def convert(value, from_unit, to_unit):
    """Convert a float between two units of the same dimension."""
    f1, d1 = unit_info(from_unit)
    f2, d2 = unit_info(to_unit)
    if d1 != d2:
        raise ValueError(from_unit + " and " + to_unit + " differ")
    if d1 == "temp":
        k = _to_kelvin(value, f1)
        if f2 == "C":
            return k - 273.15
        if f2 == "F":
            return (k - 273.15) * 9.0 / 5.0 + 32
        return k
    return value * f1 / f2


def _to_kelvin(v, f):
    if f == "C":
        return v + 273.15
    if f == "F":
        return (v - 32) * 5.0 / 9.0 + 273.15
    return v


# ----------------------------------------------------------------------
# Text helpers shared by the shell programs
# ----------------------------------------------------------------------

WIDTH = 32


def wrap(text, width=WIDTH):
    """Word-wrap one line to the shell width."""
    out = []
    for raw in text.split("\n"):
        body = raw.lstrip(" ")
        indent = raw[:min(4, len(raw) - len(body))]
        line = indent
        for word in body.split(" "):
            while len(word) > width:
                if line.strip():
                    out.append(line)
                line = ""
                out.append(word[:width])
                word = word[width:]
            if not line.strip():
                line = line + word
            elif len(line) + 1 + len(word) <= width:
                line = line + " " + word
            else:
                out.append(line)
                line = word
        out.append(line)
    return out


def pad(text, n):
    while len(text) < n:
        text = text + " "
    return text
