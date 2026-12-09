"""ZZELEM.py -- element data, formula parser, molar mass, percent
composition and valence electrons.

Never run this file by itself. No side effects on import.
"""

from ZZNUM import g, signed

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
        from ZZION import parse_ion   # short form NH4+: load ions only now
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


# ----------------------------------------------------------------------
# Lowercase input (the Evo types lowercase letters): fe2(so4)3 -> Fe2(SO4)3
# ----------------------------------------------------------------------

# symbols never chosen when a common reading exists (no3 is NO3, not No)
_RARE = ("ce pr nd pm sm eu gd tb dy ho er tm yb lu hf ac th pa np pu am "
         "cm bk cf es fm md no lr rf db sg bh hs mt ds rg cn nh fl mc lv "
         "ts og po os nb at fr tc")


def _sym_cost(s, a, k, sym):
    """Cost of reading s[k:k+2] as the 2-letter symbol `sym`; the run
    starts at a. co, cs and sc are split (CO2, CS2, SCN) unless the
    context says cobalt or cesium."""
    rest = s[k + 2:]
    if sym == "co":
        if k == a:
            b = a - 1
            while b >= 0 and s[b].isdigit():
                b -= 1
            if b < 0 or s[b] in " +>=:[*.":
                if (rest[:1] and rest[:1] in "(^") or rest[:2] in ("cl", "br") or rest[:3] == "so4":
                    return 1
                r = rest
                while r[:1].isdigit():
                    r = r[1:]
                if r[:1] == "+" and r[1:2] in ("", " ", "(", ")", "+"):
                    return 1
        return 3
    if sym == "cs":
        return 3 if rest[:1].isdigit() else 1
    if sym == "sc":
        return 3
    if sym in _RARE.split():
        return 10
    return 1


def _segment(s, a, j):
    """Best split of the lowercase letters s[a:j] into symbols, as
    (text, readings) or None. readings counts the plain (non-rare)
    ways to split, so >1 means the input was ambiguous."""
    _load()
    best = [None] * (j - a + 1)     # best[i] for s[a+i:j]: (cost, n, text)
    ways = [0] * (j - a + 1)
    best[j - a] = (0, 0, "")
    ways[j - a] = 1
    for i in range(j - a - 1, -1, -1):
        k = a + i
        for L in (2, 1):
            if i + L > j - a or best[i + L] is None:
                continue
            t = s[k:k + L]
            sym = t[0].upper() + t[1:]
            if sym not in _SYM:
                continue
            c = 1 if L == 1 else _sym_cost(s, a, k, t)
            nb = best[i + L]
            cand = (c + nb[0], 1 + nb[1], sym + nb[2])
            if best[i] is None or cand[:2] < best[i][:2]:
                best[i] = cand
            if c < 10:
                ways[i] += ways[i + L]
    if best[0] is None:
        return None
    return best[0][2], ways[0]


def fix_case(text):
    """Restore capitals in an all-lowercase formula, ion, equation,
    bond list or condensed structure. Text with any capital letter is
    returned as typed (that is how to force a reading). Returns
    (text, ambiguous)."""
    s = text
    for c in s:
        if c.isupper():
            return s, False
    out = ""
    amb = False
    i = 0
    while i < len(s):
        if not s[i].isalpha():
            out += s[i]
            i += 1
            continue
        j = i
        while j < len(s) and s[j].isalpha():
            j += 1
        run = s[i:j]
        if s[i - 1:i] == "(" and s[j:j + 1] == ")" and run in ("aq", "s", "l", "g"):
            out += run
        else:
            r = _segment(s, i, j)
            if r is None:
                out += run
            else:
                out += r[0]
                amb = amb or r[1] > 1
        i = j
    return out, amb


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
