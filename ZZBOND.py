"""ZZBOND.py -- bond enthalpies, Born-Haber cycles, sigma/pi counts.

Pure logic for BONDS and SIGMAPI. No ti_* imports, no side effects.

Bond energies are the course's printed table. The BONDS program still
shows each value it needs and lets you type a different one, for
questions that supply their own numbers.
"""

from ZZNUM import (Num, exact, add, scale, times, neg, fnum, fdp, g, fmt,
                   signed)
from ZZELEM import (parse_formula, counts_of, valence_of, zof, group_z,
                    _read_int)

# ----------------------------------------------------------------------
# Bonds
# ----------------------------------------------------------------------

_ORDER_SYM = ("", "-", "=", "#")
_RANK = ("C", "Si", "B", "N", "P", "O", "S", "Se", "H", "F", "Cl",
         "Br", "I")

# key|kJ/mol  (keys are canonical: see bond_key)
BOND_TABLE = (
    # course table (CHEM 1450 sheet), entered as printed; lookups
    # ignore atom order, so H-C and C-H are the same bond
    "H-H|436", "H-F|570", "H-Cl|431", "H-Br|366", "H-I|298",
    "H-C|413", "H-O|463", "H-N|391", "H-P|326", "H-S|354",
    "O-F|190", "O-Cl|267", "O-Br|238", "O-I|234", "O-C|358",
    "O=C|745", "O=C(CO2)|799", "O#C|1077", "O-O|146", "O=O|498",
    "O-N|201", "O=N|607", "O=S|523",
    "F-F|159", "F-Cl|261", "F-Br|280", "F-I|272", "Cl-Cl|243",
    "Cl-Br|219", "Cl-I|211", "Br-Br|194", "Br-I|179", "I-I|152",
    "C-F|485", "C-Cl|328", "C-Br|276", "C-I|253", "C-C|348",
    "C=C|614", "C#C|839", "C-N|293", "C=N|615", "C#N|891",
    "C-P|263", "C-S|259", "C=S|477", "C-Si|447",
    "N#O|1020", "N-N|163", "N=N|418", "N#N|945", "N-P|209",
    "N-F|272", "N-Cl|200", "N-Br|243",
    "S-F|327", "S-Cl|253", "S-Br|218", "S-I|170", "S-S|266",
    "S=S|418",
)

# formula|bonds  (also matched by element counts when unique)
MOLECULES = (
    "H2|H-H", "O2|O=O", "N2|N#N", "F2|F-F", "Cl2|Cl-Cl",
    "Br2|Br-Br", "I2|I-I", "HF|H-F", "HCl|H-Cl", "HBr|H-Br",
    "HI|H-I", "H2O|O-H:2", "H2O2|O-H:2 O-O", "CO2|C=O(CO2):2",
    "CO|C#O", "CH4|C-H:4", "C2H6|C-C C-H:6", "C2H4|C=C C-H:4",
    "C2H2|C#C C-H:2", "C3H8|C-C:2 C-H:8", "C4H10|C-C:3 C-H:10",
    "C3H6|C=C C-C C-H:6", "C8H18|C-C:7 C-H:18",
    "CH3OH|C-H:3 C-O O-H", "C2H5OH|C-C C-H:5 C-O O-H",
    "NH3|N-H:3", "N2H4|N-N N-H:4", "HCN|C-H C#N",
    "CH2O|C-H:2 C=O", "CH3Cl|C-H:3 C-Cl", "CH2Cl2|C-H:2 C-Cl:2",
    "CHCl3|C-H C-Cl:3", "CCl4|C-Cl:4", "CF4|C-F:4", "H2S|S-H:2",
    "ClF|Cl-F", "BrCl|Br-Cl", "ICl|I-Cl", "NF3|N-F:3",
    "NCl3|N-Cl:3", "OF2|O-F:2",
)


def _rank(sym):
    for i in range(len(_RANK)):
        if _RANK[i] == sym:
            return i
    return 99


def _order_of(ch):
    if ch == "-":
        return 1
    if ch == "=":
        return 2
    if ch in "#~%":
        return 3
    return 0


def bond_key(text):
    """'H-C' -> 'C-H', 'O=C' -> 'C=O', 'N~N' -> 'N#N'.
    A '(CO2)' style tag is kept."""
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
    """Table energy for a canonical key (see bond_key), or None."""
    for row in BOND_TABLE:
        k, v = row.split("|")
        if bond_key(k) == key:
            return float(v)
    return None


def parse_bond_list(text):
    """'C-H:4 C=O' or 'C-H4'? -> [(key, count)]. Count after ':'."""
    out = []
    for tok in text.replace(",", " ").split():
        n = 1
        if ":" in tok:
            tok, c = tok.split(":", 1)
            n = int(c)
        key = bond_key(tok)
        found = False
        for item in out:
            if item[0] == key:
                item[1] += n
                found = True
        if not found:
            out.append([key, n])
    return out


def molecule_bonds(formula):
    """Library bonds for a formula, or None. Matches the typed text
    first, then the element counts if only one entry fits."""
    f = formula.strip()
    for row in MOLECULES:
        k, b = row.split("|")
        if k == f:
            return parse_bond_list(b)
    try:
        want = sorted([(s, n) for s, n in counts_of(f)])
    except ValueError:
        return None
    hits = []
    for row in MOLECULES:
        k, b = row.split("|")
        if sorted([(s, n) for s, n in counts_of(k)]) == want:
            hits.append(b)
    if len(hits) == 1:
        return parse_bond_list(hits[0])
    return None


def needed_bonds(species):
    """species: list of (coef, formula, bondlist). -> ordered keys."""
    keys = []
    for c, f, bl in species:
        for k, n in bl:
            if k not in keys:
                keys.append(k)
    return keys


def bond_enthalpy(left, right, energies):
    """left/right: [(coef, formula, bondlist)]; energies: {key: Num}.

    Returns (dH Num, steps). dH = sum(broken) - sum(formed)."""
    steps = []
    totals = []
    for side, label in ((left, "Broken"), (right, "Formed")):
        terms = []
        for c, f, bl in side:
            for k, n in bl:
                e = energies[k]
                terms.append(times(e, c * n))
                steps.append(" " + str(c * n) + " " + k + " x " + fdp(e.v, e.dp) + " = " + fdp(e.v * c * n, e.dp))
        tot = add(*terms) if terms else exact(0)
        totals.append(tot)
        steps.insert(len(steps) - len(terms), label + ":")
        steps.append(" sum = " + fdp(tot.v, tot.dp))
    dh = add(totals[0], neg(totals[1]))
    steps.append("dH = broken - formed")
    steps.append("   = " + fdp(dh.v, dh.dp) + " kJ")
    return dh, steps


# ----------------------------------------------------------------------
# Bond order ranking
# ----------------------------------------------------------------------

def rank_bonds(keys):
    """Rank typed bonds by length and strength. -> (rows, notes)."""
    items = []
    for k in keys:
        key = bond_key(k)
        order = 1
        for ch in key:
            if _order_of(ch):
                order = _order_of(ch)
                break
        e = bond_default(key)
        items.append((key, order, e))
    pairs = []
    for key, o, e in items:
        p = key.replace("=", "-").replace("#", "-").split("(")[0]
        if p not in pairs:
            pairs.append(p)
    notes = []
    if len(pairs) == 1:
        by = sorted(items, key=lambda t: t[1])
        notes.append("Same atoms: higher order =")
        notes.append(" shorter and stronger.")
    else:
        by = sorted(items, key=lambda t: (t[2] or 0))
        notes.append("Different atoms: ranked by")
        notes.append(" table energy (check sheet).")
    rows = ["Longest/weakest first:"]
    for key, o, e in by:
        rows.append(" " + key + "  order " + str(o) + ("  " + str(int(e)) if e else ""))
    rows.append("Shortest/strongest last.")
    return rows, notes


# ----------------------------------------------------------------------
# Born-Haber
# ----------------------------------------------------------------------

def _lcm(a, b):
    x, y = a, b
    while y:
        x, y = y, x % y
    return a * b // x


def born_haber_terms(metal, mq, nonmetal, nq, diatomic=True):
    """Return (formula, a, b, terms). terms: list of (key, label, coef)
    where the cycle is  dHf = sum(coef x value).

    EA1 is entered as a positive number (energy released) and used as
    -EA1. EA2 (for 2- ions) is entered positive and used as +EA2.
    Lattice energy U is entered positive (separation) and used as -U.
    """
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
    """values: {key: Num or None}; dhf: Num or None. Exactly one None.

    Returns (key solved, Num, steps)."""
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


def _coef(c):
    if c == 1:
        return ""
    if c == -1:
        return "-"
    if c == int(c):
        return str(int(c)) + "x"
    return g(c, 3) + "x"


def _short(label):
    return label.replace("(released)", "").replace("(absorbed)", "").strip()


# ----------------------------------------------------------------------
# Sigma / pi
# ----------------------------------------------------------------------

def sigma_pi_formula(formula, rings=0):
    """Count sigma/pi bonds from a molecular formula and ring count.

    Uses degrees of unsaturation: DoU = (2C + 2 + N - H - X) / 2,
    sigma = atoms - 1 + rings, pi = DoU - rings. Assumes a neutral
    molecule with normal valences (C4 N3 O2 H1 X1)."""
    counts, ch = parse_formula(formula)
    C = N = H = X = atoms = 0
    for sym, n in counts:
        atoms += n
        if sym in ("C", "Si"):
            C += n
        elif sym in ("N", "P"):
            N += n
        elif sym == "H":
            H += n
        elif sym in ("F", "Cl", "Br", "I"):
            X += n
    twice = 2 * C + 2 + N - H - X
    if twice < 0 or twice % 2:
        raise ValueError("Formula has odd/negative DoU")
    dou = twice // 2
    pi = dou - rings
    if pi < 0:
        raise ValueError("More rings than DoU allows")
    sigma = atoms - 1 + rings
    steps = [
        "DoU = (2C+2+N-H-X)/2",
        "    = (" + str(2 * C) + "+2+" + str(N) + "-" + str(H) + "-" + str(X) + ")/2 = " + str(dou),
        "atoms = " + str(atoms) + ", rings = " + str(rings),
        "sigma = atoms-1+rings = " + str(sigma),
        "pi = DoU - rings = " + str(pi),
    ]
    return (sigma, pi), steps


_EXPECT = (("C", 4), ("Si", 4), ("N", 3), ("P", 3), ("O", 2), ("S", 2),
           ("B", 3), ("F", 1), ("Cl", 1), ("Br", 1), ("I", 1))


def _expected(sym):
    for s, v in _EXPECT:
        if s == sym:
            return v
    return None


def _match(s, i):
    depth = 0
    j = i
    while j < len(s):
        if s[j] == "(":
            depth += 1
        elif s[j] == ")":
            depth -= 1
            if depth == 0:
                return j
        j += 1
    raise ValueError("Missing )")


def parse_condensed(text):
    """Parse a condensed structure such as HC#CCH2CH2C#CH,
    CH3CH2C#N, (CH3)3COH or CH3C(=O)OH.

    Bonds: - single (default), = double, # (or ~ or %) triple.
    H written right after an atom belongs to it. Parentheses make a
    branch on the previous atom; (group)n repeats it n times; a group
    written first attaches to the next atom.
    Returns (atoms [[sym, nH]], bonds [(i, j, order)])."""
    atoms = []
    bonds = []
    s = text.replace(" ", "")
    if not s:
        raise ValueError("Empty structure")

    def chain(seg, prev):
        bond = 0
        pend_groups = []
        pend_h = 0
        i = 0
        while i < len(seg):
            c = seg[i]
            o = _order_of(c)
            if o:
                bond = o
                i += 1
                continue
            if c == "(":
                j = _match(seg, i)
                inner = seg[i + 1:j]
                n, i = _read_int(seg, j + 1)
                if prev is None:
                    pend_groups.append((inner, n))
                else:
                    for unused in range(n):
                        chain(inner, prev)
                continue
            if c == ")":
                raise ValueError("Unmatched )")
            if not c.isupper():
                raise ValueError("Bad character: " + c)
            j = i + 1
            if j < len(seg) and seg[j].islower():
                j += 1
            sym = seg[i:j]
            if not zof(sym):
                raise ValueError("Unknown element: " + sym)
            n, i = _read_int(seg, j)
            if sym == "H":
                if bond > 1:
                    raise ValueError("H can only bond once")
                if prev is None:
                    pend_h += n
                else:
                    atoms[prev][1] += n
                bond = 0
                continue
            for unused in range(n):
                atoms.append([sym, 0])
                cur = len(atoms) - 1
                if prev is not None:
                    bonds.append((prev, cur, bond or 1))
                bond = 0
                prev = cur
            # hydrogens written right after the atom
            if i < len(seg) and seg[i] == "H":
                k, i = _read_int(seg, i + 1)
                atoms[prev][1] += k
            if pend_h:
                atoms[prev][1] += pend_h
                pend_h = 0
            for inner, m in pend_groups:
                for unused in range(m):
                    chain(inner, prev)
            pend_groups = []
        if pend_groups or pend_h:
            raise ValueError("Group with nothing to attach to")

    chain(s, None)
    if not atoms:
        raise ValueError("No heavy atoms")
    return atoms, bonds


def analyze_condensed(text):
    """Sigma/pi totals and hybridization of each heavy atom."""
    atoms, bonds = parse_condensed(text)
    sigma = len(bonds)
    pi = 0
    for a, b, o in bonds:
        pi += o - 1
    for sym, h in atoms:
        sigma += h
    rows = []
    warn = []
    sp_list = []
    for idx in range(len(atoms)):
        sym, h = atoms[idx]
        nb = 0
        orders = 0
        npi = 0
        for a, b, o in bonds:
            if a == idx or b == idx:
                nb += 1
                orders += o
                npi += o - 1
        total = orders + h
        exp = _expected(sym)
        if exp is not None and total != exp:
            warn.append(sym + str(idx + 1) + " has " + str(total) + " bonds, expect " + str(exp))
        lone = (valence_of(sym) - total) // 2 if exp is not None else 0
        if lone < 0:
            lone = 0
        steric = nb + h + lone
        hyb = {1: "s", 2: "sp", 3: "sp2", 4: "sp3", 5: "sp3d", 6: "sp3d2"}.get(steric, "?")
        if sym == "H":
            hyb = "-"
        label = sym + str(idx + 1) + ("H" + (str(h) if h > 1 else "") if h else "")
        rows.append(pad_to(label, 8) + hyb + ("  " + str(npi) + " pi" if npi else ""))
        if hyb == "sp" and sym == "C":
            sp_list.append(sym + str(idx + 1))
    steps = ["sigma = " + str(sigma) + "   pi = " + str(pi)] + rows
    if sp_list:
        steps.append("sp carbons: " + " ".join(sp_list))
    else:
        steps.append("sp carbons: none")
    for w in warn:
        steps.append("! " + w)
    return {"sigma": sigma, "pi": pi, "atoms": atoms, "bonds": bonds,
            "warn": warn}, steps


def pad_to(t, n):
    while len(t) < n:
        t = t + " "
    return t
