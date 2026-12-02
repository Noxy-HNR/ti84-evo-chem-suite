"""ZZFORM.py -- shared formula logic for the exam-tool programs.

Pure Python, no ti_* imports, no side effects on import (on the
calculator, importing a program RUNS it). Used by MOLAR, STOICH, GAS,
EMPIRIC, BONDS, RXN, SIGMAPI and SHAPE.

Contents
  * significant figures: parse_num, Num, mul/div/add, fmt
  * element data: symbol -> Z, mass, Pauling EN, valence electrons
  * formula parser: parentheses, brackets, hydrates, charges, states
  * molar mass, percent composition, total valence electrons
  * ion table, ionic formulas, splitting a salt into its ions
  * oxidation states
  * equation parser, balancer and balance checker

Style notes for the TI Python build (same as ZZCHEM):
  * no f-strings; no str.ljust/rjust/title; no startswith(tuple)
  * output lines are kept to 32 characters or fewer
  * element data stays packed in one string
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


# ----------------------------------------------------------------------
# Element data: symbol, IUPAC conventional mass, Pauling EN (0 = none)
# Masses match ZZCHEM.ELEMENTS (checked by the desktop tests).
# ----------------------------------------------------------------------

_EL = (
    "H 1.008 2.20 He 4.0026 0 Li 6.94 0.98 Be 9.0122 1.57 B 10.81 "
    "2.04 C 12.011 2.55 N 14.007 3.04 O 15.999 3.44 F 18.998 3.98 "
    "Ne 20.18 0 Na 22.99 0.93 Mg 24.305 1.31 Al 26.982 1.61 Si "
    "28.085 1.90 P 30.974 2.19 S 32.06 2.58 Cl 35.45 3.16 Ar 39.948 "
    "0 K 39.098 0.82 Ca 40.078 1.00 Sc 44.956 1.36 Ti 47.867 1.54 V "
    "50.942 1.63 Cr 51.996 1.66 Mn 54.938 1.55 Fe 55.845 1.83 Co "
    "58.933 1.88 Ni 58.693 1.91 Cu 63.546 1.90 Zn 65.38 1.65 Ga "
    "69.723 1.81 Ge 72.63 2.01 As 74.922 2.18 Se 78.971 2.55 Br "
    "79.904 2.96 Kr 83.798 3.00 Rb 85.468 0.82 Sr 87.62 0.95 Y "
    "88.906 1.22 Zr 91.224 1.33 Nb 92.906 1.6 Mo 95.95 2.16 Tc 98.0 "
    "1.9 Ru 101.07 2.2 Rh 102.91 2.28 Pd 106.42 2.20 Ag 107.87 1.93 "
    "Cd 112.41 1.69 In 114.82 1.78 Sn 118.71 1.96 Sb 121.76 2.05 Te "
    "127.6 2.1 I 126.9 2.66 Xe 131.29 2.60 Cs 132.91 0.79 Ba 137.33 "
    "0.89 La 138.91 1.10 Ce 140.12 1.12 Pr 140.91 1.13 Nd 144.24 "
    "1.14 Pm 145.0 0 Sm 150.36 1.17 Eu 151.96 0 Gd 157.25 1.20 Tb "
    "158.93 0 Dy 162.5 1.22 Ho 164.93 1.23 Er 167.26 1.24 Tm 168.93 "
    "1.25 Yb 173.05 0 Lu 174.97 1.27 Hf 178.49 1.3 Ta 180.95 1.5 W "
    "183.84 2.36 Re 186.21 1.9 Os 190.23 2.2 Ir 192.22 2.20 Pt "
    "195.08 2.28 Au 196.97 2.54 Hg 200.59 2.00 Tl 204.38 1.62 Pb "
    "207.2 1.87 Bi 208.98 2.02 Po 209.0 2.0 At 210.0 2.2 Rn 222.0 "
    "2.2 Fr 223.0 0.7 Ra 226.0 0.9 Ac 227.0 1.1 Th 232.04 1.3 Pa "
    "231.04 1.5 U 238.03 1.38 Np 237.0 1.36 Pu 244.0 1.28 Am 243.0 "
    "1.13 Cm 247.0 1.28 Bk 247.0 0 Cf 251.0 0 Es 252.0 0 Fm 257.0 0 "
    "Md 258.0 0 No 259.0 0 Lr 262.0 0 Rf 267.0 0 Db 270.0 0 Sg "
    "269.0 0 Bh 270.0 0 Hs 270.0 0 Mt 278.0 0 Ds 281.0 0 Rg 282.0 0 "
    "Cn 285.0 0 Nh 286.0 0 Fl 289.0 0 Mc 290.0 0 Lv 293.0 0 Ts "
    "294.0 0 Og 294.0 0 "
)

_SYM = []
_MASS = []
_EN = []


def _load():
    if _SYM:
        return
    w = _EL.split()
    i = 0
    while i < len(w):
        _SYM.append(w[i])
        _MASS.append(float(w[i + 1]))
        _EN.append(float(w[i + 2]))
        i += 3


def zof(sym):
    """Atomic number of a symbol, or 0 if unknown."""
    _load()
    for i in range(len(_SYM)):
        if _SYM[i] == sym:
            return i + 1
    return 0


def sym_of(z):
    _load()
    return _SYM[z - 1]


def mass_of(sym):
    z = zof(sym)
    if not z:
        raise ValueError("Unknown element: " + sym)
    return _MASS[z - 1]


def en_of(sym):
    """Pauling electronegativity, or 0 when none is defined."""
    z = zof(sym)
    if not z:
        raise ValueError("Unknown element: " + sym)
    return _EN[z - 1]


_PSTART = (1, 3, 11, 19, 37, 55, 87, 119)


def period_z(z):
    for p in range(7):
        if z < _PSTART[p + 1]:
            return p + 1
    return 7


def group_z(z):
    """IUPAC group 1-18, or 0 for the lanthanides/actinides (f block)."""
    if z == 1:
        return 1
    if z == 2:
        return 18
    p = period_z(z)
    k = z - _PSTART[p - 1]          # 0-based position in the period
    if p <= 3:
        return k + 1 if k < 2 else k + 11
    if p <= 5:
        return k + 1
    # periods 6 and 7 hold 14 f-block elements after group 2
    if k < 2:
        return k + 1
    if k < 16:
        return 0
    return k - 13


def valence_of(sym):
    """Valence electrons: group number (main group: last digit)."""
    z = zof(sym)
    if not z:
        raise ValueError("Unknown element: " + sym)
    if z == 2:
        return 2
    gr = group_z(z)
    if gr == 0:
        return 3
    return gr if gr <= 12 else gr - 10


def is_metal(sym):
    z = zof(sym)
    if z in (1, 2, 5, 6, 7, 8, 9, 10, 14, 15, 16, 17, 18, 32, 33, 34,
             35, 36, 51, 52, 53, 54, 85, 86):
        return False
    return z > 0


# ----------------------------------------------------------------------
# Formula parser
# ----------------------------------------------------------------------

STATES = ("(aq)", "(s)", "(l)", "(g)")


def strip_state(text):
    s = text.strip()
    for st in STATES:
        if s[-len(st):] == st:
            return s[:-len(st)].strip(), st
    return s, ""


def split_charge(text):
    """'SO4^2-' -> ('SO4', -2). Charges need '^' unless only a sign."""
    s = text.strip()
    if "^" in s:
        base, ch = s.split("^", 1)
        ch = ch.strip()
        if not ch:
            raise ValueError("Charge missing after ^")
        if ch[0] in "+-":
            sign = ch[0]
            mag = ch[1:]
        else:
            sign = ch[-1]
            mag = ch[:-1]
        if sign not in "+-":
            raise ValueError("Charge needs + or -")
        n = int(mag) if mag else 1
        return base.strip(), (n if sign == "+" else -n)
    if s[-1:] in "+-" and len(s) > 1:
        return parse_ion(s)
    return s, 0


def _addc(counts, sym, n):
    for item in counts:
        if item[0] == sym:
            item[1] += n
            return
    counts.append([sym, n])


def _read_int(s, i):
    j = i
    while j < len(s) and s[j].isdigit():
        j += 1
    if j == i:
        return 1, i
    return int(s[i:j]), j


def _parse_group(s, i, closer):
    counts = []
    while i < len(s):
        c = s[i]
        if c == closer:
            return counts, i + 1
        if c in "([":
            inner, i = _parse_group(s, i + 1, ")" if c == "(" else "]")
            n, i = _read_int(s, i)
            for sym, k in inner:
                _addc(counts, sym, k * n)
        elif c.isupper():
            j = i + 1
            if j < len(s) and s[j].islower():
                j += 1
            sym = s[i:j]
            if not zof(sym):
                if j - i == 2 and zof(s[i]):
                    j = i + 1
                    sym = s[i]
                else:
                    raise ValueError("Unknown element: " + sym)
            n, i = _read_int(s, j)
            _addc(counts, sym, n)
        elif c == " ":
            i += 1
        else:
            raise ValueError("Bad character: " + c)
    if closer:
        raise ValueError("Missing " + closer)
    return counts, i


def parse_formula(text):
    """Return ([[symbol, count], ...], charge) in order of appearance.

    Accepts Fe2(CO3)3, (CH3)3COH, [Cu(NH3)4]^2+, CuSO4*5H2O,
    CuSO4.5H2O, SO4^2-, NH4+, and a trailing state like (aq).
    """
    s, state = strip_state(text)
    s, charge = split_charge(s)
    if not s:
        raise ValueError("Empty formula.")
    pieces = []
    for sep in ("*", "\u00b7", "."):
        if sep in s:
            pieces = s.split(sep)
            break
    if not pieces:
        pieces = [s]
    total = []
    for piece in pieces:
        p = piece.strip()
        mult, k = _read_int(p, 0)
        counts, end = _parse_group(p[k:], 0, "")
        for sym, n in counts:
            _addc(total, sym, n * mult)
    return total, charge


def counts_of(text):
    return parse_formula(text)[0]


def formula_text(counts, charge=0):
    out = ""
    for sym, n in counts:
        out += sym + (str(n) if n != 1 else "")
    return out + charge_text(charge)


def charge_text(charge):
    if charge == 0:
        return ""
    mag = abs(charge)
    return "^" + (str(mag) if mag != 1 else "") + ("+" if charge > 0 else "-")


def molar_mass(text):
    """Return (g/mol, steps)."""
    counts, charge = parse_formula(text)
    total = 0.0
    steps = []
    for sym, n in counts:
        m = mass_of(sym)
        part = m * n
        total += part
        steps.append(sym + " " + str(n) + " x " + g(m, 6) + " = " + g(part, 6))
    steps.append("M = " + ("%.3f" % total) + " g/mol")
    return total, steps


def percent_comp(text):
    counts, charge = parse_formula(text)
    total, unused = molar_mass(text)
    rows = []
    for sym, n in counts:
        rows.append((sym, 100.0 * mass_of(sym) * n / total))
    return rows, total


def total_valence(text):
    """Total valence electrons, charge included. Returns (total, steps)."""
    counts, charge = parse_formula(text)
    total = 0
    steps = []
    for sym, n in counts:
        v = valence_of(sym)
        total += v * n
        steps.append(sym + ": " + str(n) + " x " + str(v) + " = " + str(v * n))
    if charge:
        total -= charge
        steps.append("charge " + signed(charge) + ": " + signed(-charge) + " e-")
    steps.append("Total = " + str(total) + " valence e-")
    return total, steps


# ----------------------------------------------------------------------
# Ions
# ----------------------------------------------------------------------

# formula|charge|name ; alternate spellings share a name
_IONS = (
    "NH4|1|ammonium", "H3O|1|hydronium", "Hg2|2|mercury(I)",
    "NO3|-1|nitrate", "NO2|-1|nitrite", "SO4|-2|sulfate",
    "SO3|-2|sulfite", "HSO4|-1|hydrogen sulfate",
    "HSO3|-1|hydrogen sulfite", "PO4|-3|phosphate",
    "HPO4|-2|hydrogen phosphate", "H2PO4|-1|dihydrogen phosphate",
    "CO3|-2|carbonate", "HCO3|-1|bicarbonate", "OH|-1|hydroxide",
    "CN|-1|cyanide", "SCN|-1|thiocyanate", "ClO4|-1|perchlorate",
    "ClO3|-1|chlorate", "ClO2|-1|chlorite", "ClO|-1|hypochlorite",
    "BrO3|-1|bromate", "BrO|-1|hypobromite", "IO3|-1|iodate",
    "IO4|-1|periodate", "MnO4|-1|permanganate",
    "CrO4|-2|chromate", "Cr2O7|-2|dichromate",
    "C2H3O2|-1|acetate", "CH3COO|-1|acetate", "CH3CO2|-1|acetate",
    "C2O4|-2|oxalate", "O2|-2|peroxide", "S2O3|-2|thiosulfate",
    "SiO3|-2|silicate", "AsO4|-3|arsenate", "N3|-1|azide",
)

_MONO_ANION = (
    ("H", -1, "hydride"), ("F", -1, "fluoride"), ("Cl", -1, "chloride"),
    ("Br", -1, "bromide"), ("I", -1, "iodide"), ("O", -2, "oxide"),
    ("S", -2, "sulfide"), ("Se", -2, "selenide"), ("N", -3, "nitride"),
    ("P", -3, "phosphide"),
)

# common metal cations: symbol, name, charges (first = usual)
_METALS = (
    ("Li", "lithium", (1,)), ("Na", "sodium", (1,)),
    ("K", "potassium", (1,)), ("Rb", "rubidium", (1,)),
    ("Cs", "cesium", (1,)), ("Be", "beryllium", (2,)),
    ("Mg", "magnesium", (2,)), ("Ca", "calcium", (2,)),
    ("Sr", "strontium", (2,)), ("Ba", "barium", (2,)),
    ("Al", "aluminum", (3,)), ("Ga", "gallium", (3,)),
    ("Zn", "zinc", (2,)), ("Cd", "cadmium", (2,)),
    ("Ag", "silver", (1,)), ("Sc", "scandium", (3,)),
    ("Ti", "titanium", (4, 3, 2)), ("V", "vanadium", (3, 2, 4, 5)),
    ("Cr", "chromium", (3, 2, 6)), ("Mn", "manganese", (2, 3, 4, 7)),
    ("Fe", "iron", (3, 2)), ("Co", "cobalt", (2, 3)),
    ("Ni", "nickel", (2, 3)), ("Cu", "copper", (2, 1)),
    ("Sn", "tin", (2, 4)), ("Pb", "lead", (2, 4)),
    ("Hg", "mercury", (2, 1)), ("Au", "gold", (3, 1)),
    ("Pt", "platinum", (2, 4)), ("Bi", "bismuth", (3, 5)),
    ("H", "hydrogen", (1,)),
)

_ROMAN = ("", "I", "II", "III", "IV", "V", "VI", "VII", "VIII")


def ion_lookup(base):
    """Known polyatomic ion -> (charge, name) or None."""
    for row in _IONS:
        f, q, nm = row.split("|")
        if f == base:
            return int(q), nm
    return None


def metal_info(sym):
    for row in _METALS:
        if row[0] == sym:
            return row
    return None


def anion_name(base):
    hit = ion_lookup(base)
    if hit:
        return hit[1]
    for sym, q, nm in _MONO_ANION:
        if sym == base:
            return nm
    return base


def cation_name(base, charge):
    if base == "NH4":
        return "ammonium"
    if base == "Hg2":
        return "mercury(I)"
    if base == "H3O":
        return "hydronium"
    info = metal_info(base)
    if not info:
        return base
    if len(info[2]) > 1:
        return info[1] + "(" + _ROMAN[charge] + ")"
    return info[1]


def _name_to_ion(word):
    w = word.strip().lower()
    for row in _IONS:
        f, q, nm = row.split("|")
        if nm == w:
            return f, int(q)
    for sym, q, nm in _MONO_ANION:
        if nm == w:
            return sym, q
    for sym, nm, qs in _METALS:
        if w == nm and len(qs) == 1:
            return sym, qs[0]
        if w[:len(nm) + 1] == nm + "(" and w[-1:] == ")":
            roman = w[len(nm) + 1:-1].upper()
            for k in range(1, len(_ROMAN)):
                if _ROMAN[k] == roman:
                    return sym, k
    return None


def _single_element(base):
    if len(base) == 1 and base.isupper():
        return zof(base) > 0
    if len(base) == 2 and base[0].isupper() and base[1].islower():
        return zof(base) > 0
    return False


def parse_ion(text):
    """'Fe3+', 'Fe^3+', 'SO4^2-', 'SO42-', 'iodide', 'iron(III)'
    -> (base formula, charge)."""
    s = text.strip()
    if not s:
        raise ValueError("Enter an ion, e.g. Fe^3+")
    hit = _name_to_ion(s)
    if hit:
        return hit
    s = s.replace(" ", "^", 1) if " " in s else s
    if "^" in s:
        return split_charge(s)
    if s[-1:] not in "+-":
        raise ValueError("Give a charge, e.g. Fe^3+")
    sign = 1 if s[-1] == "+" else -1
    body = s[:-1]
    # body may end in a magnitude digit: Fe3 -> Fe 3+, SO42 -> SO4 2-
    if body[-1:].isdigit():
        base = body[:-1]
        mag = int(body[-1])
        known = ion_lookup(base)
        if _single_element(base) or (known and known[0] == sign * mag):
            return base, sign * mag
        if base == "Hg2" and sign * mag == 2:
            return base, 2
    known = ion_lookup(body)
    if known:
        return body, known[0]
    return body, sign


def _paren(base, n):
    if n == 1:
        return base
    if _single_element(base):
        return base + str(n)
    return "(" + base + ")" + str(n)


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


def ionic_formula(cation, anion):
    """Combine two ions. Returns (formula, name, steps)."""
    cb, cq = parse_ion(cation)
    ab, aq = parse_ion(anion)
    if cq <= 0 or aq >= 0:
        raise ValueError("Need a cation (+) and anion (-)")
    l = _lcm(cq, -aq)
    nc = l // cq
    na = l // -aq
    if cb == "Hg2":
        formula = "Hg2" + _paren(ab, na)
    else:
        formula = _paren(cb, nc) + _paren(ab, na)
    name = cation_name(cb, cq) + " " + anion_name(ab)
    steps = [
        "Cation " + cb + charge_text(cq) + ", anion " + ab + charge_text(aq),
        "LCM of charges = " + str(l),
        str(nc) + " x (" + signed(cq) + ") + " + str(na) + " x (" + str(aq) + ") = 0",
        "Formula: " + formula,
    ]
    return formula, name, steps


def _top_units(s):
    """Split a formula at the top level into units: 'Ca3(PO4)2' ->
    [('Ca', 3, False), ('PO4', 2, True)]."""
    units = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in "([":
            closer = ")" if c == "(" else "]"
            depth = 1
            j = i + 1
            while j < len(s) and depth:
                if s[j] == c:
                    depth += 1
                elif s[j] == closer:
                    depth -= 1
                j += 1
            inner = s[i + 1:j - 1]
            n, i = _read_int(s, j)
            units.append((inner, n, True))
        elif c.isupper():
            j = i + 1
            if j < len(s) and s[j].islower():
                j += 1
            sym = s[i:j]
            n, i = _read_int(s, j)
            units.append((sym, n, False))
        else:
            raise ValueError("Bad character: " + c)
    return units


_ACID_ALIASES = (("CH3COOH", "CH3COO"), ("HC2H3O2", "C2H3O2"),
                 ("CH3CO2H", "CH3CO2"))


def split_ionic(text):
    """Split a salt/acid/base into ions.

    Returns dict with cat, catq, ncat, an, anq, nan, or None if the
    formula is not a recognisable ionic compound.
    """
    s, state = strip_state(text)
    s, ch = split_charge(s)
    if ch:
        return None
    for full, an in _ACID_ALIASES:
        if s == full:
            return {"cat": "H", "catq": 1, "ncat": 1, "an": an,
                    "anq": -1, "nan": 1}
    try:
        units = _top_units(s)
    except ValueError:
        return None
    if len(units) < 2:
        return None
    # cation: NH4 / (NH4)n / Hg2 / metal / H
    if s[:3] == "NH4" and len(s) > 3:
        cat, ncat = "NH4", 1
        try:
            rest_units = _top_units(s[3:])
        except ValueError:
            return None
    elif units[0][2] and units[0][0] == "NH4":
        cat, ncat = "NH4", units[0][1]
        rest_units = units[1:]
    elif units[0][2]:
        return None
    else:
        cat, ncat = units[0][0], units[0][1]
        rest_units = units[1:]
    if not rest_units:
        return None
    if cat == "Hg" and ncat == 2:
        cat, ncat = "Hg2", 1
    if cat != "NH4" and cat != "Hg2" and cat != "H" and not is_metal(cat):
        return None
    # anion: one parenthesised group, a polyatomic string, or E_n
    an, nan, anq = None, 1, None
    if len(rest_units) == 1 and rest_units[0][2]:
        an, nan = rest_units[0][0], rest_units[0][1]
        hit = ion_lookup(an)
        if not hit:
            return None
        anq = hit[0]
    else:
        joined = ""
        for u in rest_units:
            if u[2]:
                return None
            joined += u[0] + (str(u[1]) if u[1] != 1 else "")
        hit = ion_lookup(joined)
        if hit:
            an, anq = joined, hit[0]
        elif len(rest_units) == 1:
            for sym, q, nm in _MONO_ANION:
                if sym == rest_units[0][0] and sym != "H":
                    an, nan, anq = sym, rest_units[0][1], q
        if an is None:
            return None
    total = -anq * nan
    if total % ncat:
        return None
    catq = total // ncat
    if cat == "H" and (catq != 1 or an == "O"):
        return None
    if catq <= 0:
        return None
    return {"cat": cat, "catq": catq, "ncat": ncat, "an": an,
            "anq": anq, "nan": nan}


def ionic_name(text):
    sp = split_ionic(text)
    if not sp:
        return None
    if sp["cat"] == "H":
        return "acid: H+ + " + anion_name(sp["an"])
    return cation_name(sp["cat"], sp["catq"]) + " " + anion_name(sp["an"])


# ----------------------------------------------------------------------
# Oxidation states
# ----------------------------------------------------------------------

def _frac_text(num, den):
    if den < 0:
        num, den = -num, -den
    k = _gcd(num, den) or 1
    num //= k
    den //= k
    s = signed(num)
    if num == 0:
        s = "0"
    if den != 1:
        s = s + "/" + str(den)
    return s


def _typical_negative(sym):
    gr = group_z(zof(sym))
    if gr == 17:
        return -1
    if gr == 16:
        return -2
    if gr == 15:
        return -3
    if gr == 14:
        return -4
    return -1


def _ox_simple(counts, charge, notes):
    """counts [[sym, n]], returns [(sym, num, den)]."""
    known = []
    unknown = []
    syms = [c[0] for c in counts]
    if len(counts) == 1:
        sym, n = counts[0]
        return [(sym, charge, n)]
    only_metals_besides_h = True
    for sym in syms:
        if sym != "H" and not is_metal(sym):
            only_metals_besides_h = False
    for sym, n in counts:
        gr = group_z(zof(sym))
        if sym == "F":
            known.append((sym, n, -1))
        elif gr == 1 and sym != "H":
            known.append((sym, n, 1))
        elif gr == 2:
            known.append((sym, n, 2))
        elif sym == "Al":
            known.append((sym, n, 3))
        elif sym == "H":
            known.append((sym, n, -1 if only_metals_besides_h else 1))
        elif sym == "O" and "F" not in syms:
            known.append((sym, n, -2))
        else:
            unknown.append((sym, n))
    if len(unknown) > 1:
        unknown.sort(key=lambda u: -en_of(u[0]))
        while len(unknown) > 1:
            sym, n = unknown.pop(0)
            q = _typical_negative(sym)
            known.append((sym, n, q))
            notes.append("Assumed " + sym + " " + signed(q))
    out = []
    rest = charge
    for sym, n, q in known:
        rest -= n * q
        out.append((sym, q, 1))
    if unknown:
        sym, n = unknown[0]
        out.append((sym, rest, n))
    elif rest != 0:
        notes.append("Sum check off by " + str(rest))
    return out


def oxidation_states(text):
    """Return (rows, steps). rows = [(sym, 'text')] in formula order."""
    counts, charge = parse_formula(text)
    notes = []
    steps = []
    sp = split_ionic(text) if not charge else None
    if sp and (ion_lookup(sp["an"]) or sp["cat"] == "NH4"):
        steps.append("Ions: " + sp["cat"] + charge_text(sp["catq"]) +
                     " + " + sp["an"] + charge_text(sp["anq"]))
        parts = []
        cc = counts_of(sp["cat"]) if sp["cat"] != "Hg2" else [["Hg", 2]]
        parts += _ox_simple(cc, sp["catq"] if sp["cat"] != "Hg2" else 2, notes)
        parts += _ox_simple(counts_of(sp["an"]), sp["anq"], notes)
    else:
        parts = _ox_simple(counts, charge, notes)
    rows = []
    for sym, num, den in parts:
        rows.append((sym, _frac_text(num, den)))
    seen = []
    for sym, val in rows:
        steps.append(sym + " = " + val)
        seen.append(sym)
    steps.append("Sum of ox. states = " + str(charge))
    for n in notes:
        steps.append(n)
    if "O" in seen and "F" not in seen:
        steps.append("(O = -2; peroxides are -1)")
    return rows, steps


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
    for arrow in ("->", "=", ">"):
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
