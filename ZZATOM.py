"""ZZATOM.py -- quantum numbers, configurations, EN, Lewis/VSEPR.

Pure logic for QNUM and SHAPE. No ti_* imports, no side effects.

The Lewis solver here is separate from ZZCHEM.build_lewis (which
LEWIS.py draws). It enumerates every bond-order assignment for one
central atom, so it can show all candidate structures with their
formal charges and handle odd-electron species such as NO and NO2.
"""

from ZZFORM import (parse_formula, en_of, valence_of, zof, sym_of,
                     period_z, group_z, signed, g)

LETTERS = "spdfgh"


# ----------------------------------------------------------------------
# Quantum numbers
# ----------------------------------------------------------------------

def subshell(n, l):
    return str(n) + LETTERS[l]


def check_qn(n, l, ml, ms):
    """Validate one set. ms as float (+0.5/-0.5). -> (ok, lines)."""
    lines = []
    ok = True
    if n < 1:
        ok = False
        lines.append("n must be 1, 2, 3, ...")
    if l < 0 or l > n - 1:
        ok = False
        lines.append("l must be 0.." + str(n - 1) + " for n=" + str(n))
    if l < 0 or abs(ml) > l:
        ok = False
        lines.append("ml must be -" + str(max(l, 0)) + "..+" + str(max(l, 0)))
    if ms not in (0.5, -0.5):
        ok = False
        lines.append("ms must be +1/2 or -1/2")
    if ok and l < len(LETTERS):
        lines.append("Valid: " + subshell(n, l) + " subshell")
        lines.append(LETTERS[l] + " has " + str(2 * l + 1) + " orbitals, " + str(4 * l + 2) + " e-")
    return ok, lines


def parse_subshell(text):
    s = text.strip().lower()
    if len(s) < 2 or not s[:-1].isdigit() or s[-1] not in LETTERS:
        raise ValueError("Type like 4s or 3d")
    n = int(s[:-1])
    l = LETTERS.index(s[-1])
    if l > n - 1:
        raise ValueError(s + " does not exist (l <= n-1)")
    return n, l


def sets_for(n, l):
    """All (n, l, ml, ms) for a subshell."""
    out = []
    for ml in range(-l, l + 1):
        for ms in ("+1/2", "-1/2"):
            out.append((n, l, ml, ms))
    return out


def count_electrons(n=None, l=None, ml=None, ms=None):
    """How many electrons can share the given numbers (None = any).
    n is required."""
    if n is None or n < 1:
        raise ValueError("Give n")
    total = 0
    for ll in range(0, n):
        if l is not None and ll != l:
            continue
        for m in range(-ll, ll + 1):
            if ml is not None and m != ml:
                continue
            total += 1 if ms is not None else 2
    return total


# ----------------------------------------------------------------------
# Configurations
# ----------------------------------------------------------------------

NOBLE = (("He", 2), ("Ne", 10), ("Ar", 18), ("Kr", 36), ("Xe", 54),
         ("Rn", 86))


def parse_config(text):
    """'[Xe]6s2 4f14 5d4' (spaces optional) -> (core e, [(n, l, c)])."""
    s = text.strip().replace("^", "")
    core = 0
    if s[:1] == "[":
        k = s.index("]")
        sym = s[1:k]
        for ns, z in NOBLE:
            if ns.lower() == sym.lower():
                core = z
        if not core:
            raise ValueError("Core must be a noble gas")
        s = s[k + 1:]
    s = s.replace(" ", "").lower()
    items = []
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j].isdigit():
            j += 1
        if j == i or j >= len(s) or s[j] not in LETTERS:
            raise ValueError("Expected like 4f14 at " + s[i:i + 4])
        n = int(s[i:j])
        l = LETTERS.index(s[j])
        j += 1
        cap = 4 * l + 2
        # choose the longest count <= capacity that leaves a valid rest
        best = None
        for width in (2, 1):
            if j + width <= len(s) and s[j:j + width].isdigit():
                c = int(s[j:j + width])
                rest = s[j + width:]
                if c <= cap and (rest == "" or (rest[0].isdigit() and _starts_sub(rest))):
                    best = (c, width)
                    break
        if best is None:
            raise ValueError("Bad count after " + str(n) + LETTERS[l])
        items.append((n, l, best[0]))
        i = j + best[1]
    return core, items


def _starts_sub(rest):
    j = 0
    while j < len(rest) and rest[j].isdigit():
        j += 1
    return j > 0 and j < len(rest) and rest[j] in LETTERS


def config_element(text, ground=None):
    """Electron count -> element. ground(z) may return ZZCHEM's
    configuration list to say whether this is the ground state."""
    core, items = parse_config(text)
    z = core + sum(c for n, l, c in items)
    steps = ["core " + str(core) + " + " + " + ".join([str(c) for n, l, c in items]) + " = " + str(z) + " e-"]
    if z < 1 or z > 118:
        raise ValueError("Electron count out of range")
    steps.append("Neutral atom: Z = " + str(z) + " -> " + sym_of(z))
    if ground:
        g_cfg = ground(z)
        mine = {}
        for ns, z2 in NOBLE:
            pass
        theirs = [(n, l, c) for n, l, c in g_cfg]
        # compare only the subshells written outside the core
        outer = [(n, l, c) for n, l, c in theirs]
        need = {}
        for n, l, c in outer:
            need[(n, l)] = c
        core_cfg = ground(core) if core else []
        for n, l, c in core_cfg:
            need[(n, l)] = need.get((n, l), 0) - c
        have = {}
        for n, l, c in items:
            have[(n, l)] = have.get((n, l), 0) + c
        same = True
        for key in need:
            if need[key] != have.get(key, 0):
                same = False
        for key in have:
            if have[key] != need.get(key, 0):
                same = False
        steps.append("Ground state? " + ("yes" if same else "NO (excited/ion)"))
    return sym_of(z), z, steps


# ----------------------------------------------------------------------
# Electronegativity
# ----------------------------------------------------------------------

def en_order(symbols):
    """Increasing EN. -> (list, lines)."""
    rows = []
    for s in symbols:
        e = en_of(s)
        if not e:
            raise ValueError(s + " has no EN value")
        rows.append((e, s))
    rows.sort()
    lines = [s + " " + ("%.2f" % e) for e, s in rows]
    lines.append("Increasing: " + " < ".join([s for e, s in rows]))
    return [s for e, s in rows], lines


def bond_type(a, b):
    d = abs(en_of(a) - en_of(b))
    if d < 0.4:
        kind = "nonpolar covalent"
    elif d < 2.0:
        kind = "polar covalent"
    else:
        kind = "ionic"
    return d, kind


# ----------------------------------------------------------------------
# Lewis structures and VSEPR (one central atom)
# ----------------------------------------------------------------------

SHAPES = (
    # (bonded, lone) : molecular shape, angle
    ((1, 0), "linear", "180"), ((1, 1), "linear", "180"),
    ((1, 2), "linear", "180"), ((1, 3), "linear", "180"),
    ((2, 0), "linear", "180"), ((3, 0), "trigonal planar", "120"),
    ((2, 1), "bent", "<120"), ((4, 0), "tetrahedral", "109.5"),
    ((3, 1), "trigonal pyramidal", "<109.5"), ((2, 2), "bent", "<109.5"),
    ((5, 0), "trigonal bipyramidal", "90,120"), ((4, 1), "seesaw", "<90,<120"),
    ((3, 2), "T-shaped", "<90"), ((2, 3), "linear", "180"),
    ((6, 0), "octahedral", "90"), ((5, 1), "square pyramidal", "<90"),
    ((4, 2), "square planar", "90"),
)
EGEOM = ("", "", "linear", "trigonal planar", "tetrahedral",
         "trigonal bipyramidal", "octahedral")
HYB = ("", "s", "sp", "sp2", "sp3", "sp3d", "sp3d2")
SYMMETRIC = ((2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (2, 3), (4, 2))


def _max_shell(sym):
    if period_z(zof(sym)) >= 3 and group_z(zof(sym)) >= 13:
        return 14 if sym in ("Xe", "I", "Kr") else 12
    return 8


def _min_shell(sym):
    if sym in ("B", "Al"):
        return 6
    if sym == "Be":
        return 4
    return 8


def lewis_options(formula_text):
    """Enumerate structures. Returns dict with center, ligands,
    electrons, forms (sorted best first). Each form: dict bonds,
    tlone, clone, fcs (center first), score."""
    counts, charge = parse_formula(formula_text)
    atoms = []
    for sym, n in counts:
        for unused in range(n):
            atoms.append(sym)
    if len(atoms) < 2:
        raise ValueError("Need at least 2 atoms")
    if len(atoms) > 7:
        raise ValueError("Max 7 atoms (one center)")
    cands = [s for s in atoms if s != "H"]
    if not cands:
        if atoms == ["H", "H"]:
            cands = ["H"]
        else:
            raise ValueError("H cannot be central")
    center = cands[0]
    for s in cands:
        if en_of(s) and (not en_of(center) or en_of(s) < en_of(center)):
            center = s
    ccount = atoms.count(center)
    if ccount > 1 and len(atoms) > 3 and len(set(atoms)) > 1:
        raise ValueError("2+ central atoms: use SIGMAPI")
    ligands = list(atoms)
    ligands.remove(center)
    electrons = sum([valence_of(s) for s in atoms]) - charge
    if electrons <= 0:
        raise ValueError("No electrons left")
    vc = valence_of(center)
    cmax = _max_shell(center)
    forms = []
    nl = len(ligands)
    orders = [1] * nl

    def walk(i):
        if i == nl:
            _try(list(orders))
            return
        top = 1 if ligands[i] == "H" or center == "H" else 3
        for o in range(1, top + 1):
            orders[i] = o
            walk(i + 1)

    def _try(bo):
        tl = []
        for k in range(nl):
            if ligands[k] == "H":
                tl.append(0)
            else:
                tl.append(8 - 2 * bo[k])
        cl = electrons - 2 * sum(bo) - sum(tl)
        if cl < 0:
            return
        shell = 2 * sum(bo) + cl
        if shell > cmax:
            return
        fcs = [vc - cl - sum(bo)]
        for k in range(nl):
            fcs.append(valence_of(ligands[k]) - tl[k] - bo[k])
        if center == "H" and shell > 2:
            return
        absum = sum([abs(f) for f in fcs])
        en_score = 0.0
        syms = [center] + ligands
        for k in range(len(fcs)):
            en_score += fcs[k] * (en_of(syms[k]) or 2.0)
        forms.append({"bonds": bo, "tlone": tl, "clone": cl,
                      "fcs": fcs, "shell": shell, "abs": absum,
                      "en": en_score})

    walk(0)
    if not forms:
        raise ValueError("No valid Lewis structure")
    odd = electrons % 2 == 1
    need = _min_shell(center) - (1 if odd else 0)
    if center == "H":
        need = 2
    full = [f for f in forms if f["shell"] >= need]
    if not full:
        top = max([f["shell"] for f in forms])
        full = [f for f in forms if f["shell"] == top]
    least = min([sum(f["bonds"]) for f in full])
    octet = [f for f in full if sum(f["bonds"]) == least]
    octet.sort(key=lambda f: (f["abs"], f["en"]))
    best_fc = sorted(full, key=lambda f: (f["abs"], f["en"]))
    return {"center": center, "ligands": ligands, "electrons": electrons,
            "charge": charge, "odd": odd, "octet": octet,
            "min_fc": best_fc, "all": forms}


def _bond_char(o):
    return ("", "-", "=", "#")[o]


def form_lines(res, form):
    c = res["center"]
    lines = [c + " (center) FC " + signed(form["fcs"][0]) + ", " + str(form["clone"]) + " lone e-"]
    for k in range(len(res["ligands"])):
        lig = res["ligands"][k]
        lines.append(" " + _bond_char(form["bonds"][k]) + lig + "  FC " + signed(form["fcs"][k + 1]) +
                     ", " + str(form["tlone"][k] // 2) + " LP")
    return lines


def form_text(res, form):
    parts = []
    for k in range(len(res["ligands"])):
        parts.append(_bond_char(form["bonds"][k]) + res["ligands"][k])
    return res["center"] + "(" + " ".join(parts) + ")"


def resonance(res, form):
    """Equivalent forms: same score, same multiset of (ligand, order)."""
    key = sorted([(res["ligands"][k], form["bonds"][k]) for k in range(len(res["ligands"]))])
    out = []
    for f in res["all"]:
        if f["abs"] == form["abs"] and abs(f["en"] - form["en"]) < 1e-9 and f["shell"] == form["shell"]:
            k2 = sorted([(res["ligands"][k], f["bonds"][k]) for k in range(len(res["ligands"]))])
            if k2 == key and f["bonds"] not in [x["bonds"] for x in out]:
                out.append(f)
    return out


def vsepr(res, form):
    """Shape information for a chosen form."""
    bonded = len(res["ligands"])
    lone_regions = (form["clone"] + 1) // 2
    steric = bonded + lone_regions
    shape = "?"
    angle = "?"
    for key, nm, ang in SHAPES:
        if key == (bonded, lone_regions):
            shape, angle = nm, ang
    if bonded == 1:
        steric_txt = "diatomic"
    else:
        steric_txt = str(steric) + " regions"
    eg = EGEOM[steric] if steric < len(EGEOM) else "?"
    hyb = HYB[steric] if steric < len(HYB) else "?"
    if bonded == 1:
        eg = "-"
        hyb = "-"
    same = len(set(res["ligands"])) == 1
    sym = (bonded, lone_regions) in SYMMETRIC
    dens = [abs(en_of(res["center"]) - (en_of(l) or en_of(res["center"]))) for l in res["ligands"]]
    maxd = max(dens) if dens else 0
    if bonded == 1:
        polar = res["center"] != res["ligands"][0]
    elif sym and same:
        polar = False
    elif maxd == 0 and same:
        polar = lone_regions > 0 and not sym
    else:
        polar = True
    if res["odd"] and bonded >= 2 and (bonded, lone_regions) == (2, 0):
        polar = True
    return {"steric": steric, "lone": lone_regions, "egeom": eg,
            "shape": shape, "angle": angle, "hyb": hyb, "polar": polar,
            "maxden": maxd, "axe": "AX" + str(bonded) + ("E" + str(lone_regions) if lone_regions else "")}


def analyze(formula_text):
    """Full report lines for SHAPE."""
    res = lewis_options(formula_text)
    best = res["octet"][0]
    v = vsepr(res, best)
    L = []
    L.append("Valence e- = " + str(res["electrons"]))
    if res["odd"]:
        L.append("ODD e- count: radical,")
        L.append(" octet-rule exception")
    L.append("Center: " + res["center"] + " (least EN)")
    L += form_lines(res, best)
    if best["shell"] > 8:
        L.append("Expanded octet: " + str(best["shell"]) + " e-")
    elif best["shell"] < 8 and not res["odd"] and res["center"] != "H":
        L.append("Incomplete octet: " + str(best["shell"]) + " e-")
    rs = resonance(res, best)
    if len(rs) > 1:
        L.append(str(len(rs)) + " resonance forms")
    L.append(v["axe"] + ": " + v["shape"])
    L.append("e- geometry: " + v["egeom"])
    L.append("angle " + v["angle"] + ", hybrid " + v["hyb"])
    L.append(("POLAR" if v["polar"] else "NONPOLAR") + ", max dEN " + ("%.2f" % v["maxden"]))
    alt = res["min_fc"][0]
    if alt["bonds"] != best["bonds"] and alt["abs"] < best["abs"]:
        L.append("Min-FC form (expanded):")
        L.append(" " + form_text(res, alt) + " sum|FC| " + str(alt["abs"]))
    others = []
    for f in res["octet"]:
        if f is best or f in rs:
            continue
        others.append(f)
    if others:
        L.append("Other octet forms:")
        for f in others[:4]:
            L.append(" " + form_text(res, f) + " FC " + ",".join([signed(x) for x in f["fcs"]]))
    return res, v, L
