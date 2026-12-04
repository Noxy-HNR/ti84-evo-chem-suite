"""ZZION.py -- ion table, ionic formulas and names, splitting a salt
into its ions, oxidation states.

Never run this file by itself. No side effects on import.
"""

from ZZNUM import signed, _gcd, _lcm
from ZZELEM import (_read_int, charge_text, counts_of, en_of, group_z,
                    is_metal, parse_formula, split_charge, strip_state,
                    zof)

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
