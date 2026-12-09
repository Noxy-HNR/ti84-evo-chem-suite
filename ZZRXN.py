"""ZZRXN.py -- solubility, activity series, products, net ionic.

Pure logic for RXN. No ti_* imports, no side effects on import.

Solubility follows the course "General solubility rules" sheet; pairs
the course table marks "slight" get a note. The activity series is the
course "Metal activity series" (Li highest ... Au lowest).
"""

from ZZNUM import _gcd
from ZZELEM import (charge_text, parse_formula, strip_state, is_metal, zof,
                    group_z)
from ZZION import (split_ionic, ionic_formula, metal_info, ion_lookup,
                   oxidation_states)
from ZZEQN import balance, parse_equation, _split_species


STRONG_ACIDS = ("HCl", "HBr", "HI", "HNO3", "HClO4", "HClO3", "H2SO4")
STRONG_BASE_CAT = ("Li", "Na", "K", "Rb", "Cs", "Ca", "Sr", "Ba")

ACTIVITY = ("Li", "K", "Ba", "Ca", "Na", "Mg", "Al", "Mn", "Zn", "Cr",
            "Fe", "Cd", "Co", "Ni", "Sn", "Pb", "H", "Cu", "Ag", "Pd",
            "Au")                   # course "Metal activity series"

# charge a metal takes when it is oxidized in a displacement
_DISPLACE_Q = (("Fe", 2), ("Cu", 2), ("Sn", 2), ("Pb", 2), ("Co", 2),
               ("Ni", 2), ("Mn", 2), ("Cr", 3), ("Hg", 2), ("Au", 3),
               ("Pt", 2))


_G1 = ("Li", "Na", "K", "Rb", "Cs", "NH4")
_ACETATE = ("C2H3O2", "CH3COO", "CH3CO2")
# pairs the course solubility TABLE marks "slight" (1-10 g/L)
_SLIGHT = (("Mg", "CO3"), ("Ca", "OH"), ("Ca", "CrO4"), ("Ca", "SO4"),
           ("Sn", "I"), ("Hg", "Br"), ("Pb", "Cl"), ("Pb", "Br"),
           ("Ag", "SO4"), ("Ag", "C2H3O2"), ("Ag", "CH3COO"),
           ("Ag", "CH3CO2"))


def solubility(cat, an, catq=None):
    """Course 'General solubility rules'. Returns (soluble?, reason).

    catq distinguishes Cu+ (CuI insoluble) from Cu2+."""
    ok, why = _rule(cat, an, catq)
    if (cat, an) in _SLIGHT:
        why = why + "; table: slight"
    return ok, why


def _rule(cat, an, catq):
    if cat in _G1:
        return True, "Group 1/NH4+ always soluble"
    if cat == "H":
        return True, "acid (aqueous)"
    if an == "NO3" or an in _ACETATE or an in ("ClO3", "ClO4"):
        return True, an + " always soluble"
    if an in ("Cl", "Br"):
        if cat in ("Ag", "Hg2", "Pb"):
            return False, an + "- of Ag/Hg2/Pb insoluble"
        return True, an + "- soluble (not Ag,Hg2,Pb)"
    if an == "I":
        if cat in ("Ag", "Hg2", "Pb") or (cat == "Cu" and catq == 1):
            return False, "I- of Ag/Cu+/Hg2/Pb insoluble"
        return True, "I- soluble (not Ag,Cu+,Hg2,Pb)"
    if an == "SO4":
        if cat in ("Ag", "Ca", "Hg2", "Pb", "Sr", "Ba"):
            return False, "SO4 of Ag/Ca/Hg2/Pb/Sr/Ba insol."
        return True, "sulfates soluble"
    if an == "CO3":
        return False, "carbonates insoluble"
    if an == "CrO4":
        if cat in ("Ca", "Mg"):
            return True, "CrO4 of Ca/Mg soluble"
        return False, "chromates insoluble"
    if an == "F":
        if cat in ("Ag", "Sn", "Sr", "Zn"):
            return True, "F- of Ag/Sn/Sr/Zn soluble"
        return False, "fluorides insoluble"
    if an == "OH":
        if cat in ("Ba", "Ca", "Sr"):
            return True, "OH- of Ba/Ca/Sr soluble"
        return False, "hydroxides insoluble"
    if an == "PO4":
        return False, "phosphates insoluble"
    if an == "S":
        if cat == "Sr":
            return True, "SrS soluble"
        return False, "sulfides insoluble"
    if an == "HCO3":
        return True, "not on rules sheet: soluble"
    if an in ("SO3", "C2O4", "O", "SiO3", "AsO4"):
        return False, "not on rules sheet: insol."
    return True, "no rule; assumed soluble"


def ions_of(formula):
    sp = split_ionic(formula)
    if not sp:
        return None
    return sp


def _metal_q(sym):
    for s, q in _DISPLACE_Q:
        if s == sym:
            return q
    info = metal_info(sym)
    if info:
        return info[2][0]
    return None


def is_strong_acid(f):
    return strip_state(f)[0] in STRONG_ACIDS


def is_element(f):
    s, st = strip_state(f)
    counts, ch = parse_formula(s)
    return len(counts) == 1 and ch == 0


def state_of(formula):
    """Guess the state of a species in water."""
    s, st = strip_state(formula)
    if st:
        return st
    if s in ("H2O",):
        return "(l)"
    if s in ("CO2", "SO2", "H2S", "NH3", "H2", "O2", "N2", "Cl2", "F2"):
        return "(g)"
    if s == "Br2" or s == "Hg":
        return "(l)"
    if is_element(s):
        return "(s)"
    sp = split_ionic(s)
    if sp:
        if sp["cat"] == "H":
            return "(aq)"
        ok, why = solubility(sp["cat"], sp["an"], sp["catq"])
        return "(aq)" if ok else "(s)"
    return "(aq)"


def predict(a, b):
    """Predict products of a + b. Returns dict with kind, reactants,
    products (formulas) and notes, or kind 'none'."""
    a0, sa = strip_state(a)
    b0, sb = strip_state(b)
    notes = []
    # combustion: CxHy(Oz) + O2 -> CO2 + H2O
    for fuel, ox in ((a0, b0), (b0, a0)):
        if ox == "O2" and fuel != "O2":
            counts, ch = parse_formula(fuel)
            syms = [c[0] for c in counts]
            if "C" in syms and not [x for x in syms if x not in "CHO"]:
                prods = ["CO2"] + (["H2O"] if "H" in syms else [])
                return {"kind": "combustion", "reactants": [fuel, "O2"],
                        "products": prods,
                        "notes": ["Combustion: C -> CO2, H -> H2O"]}
    # single replacement: element + compound
    for el, comp in ((a0, b0), (b0, a0)):
        if is_element(el) and not is_element(comp):
            counts, ch = parse_formula(el)
            metal = counts[0][0]
            if not is_metal(metal):
                return {"kind": "none", "notes": ["Nonmetal displacement", "not handled"]}
            sp = split_ionic(comp)
            if not sp:
                return {"kind": "none", "notes": ["Compound not ionic"]}
            other = sp["cat"]
            if metal not in ACTIVITY or (other not in ACTIVITY and other != "Hg2"):
                return {"kind": "none", "notes": ["Metal not in series"]}
            if other == "Hg2":
                other = "Hg"
            ia = ACTIVITY.index(metal)
            ib = ACTIVITY.index(other)
            notes.append("Activity: " + metal + (" above " if ia < ib else " below ") + other)
            if ia >= ib:
                return {"kind": "none", "notes": notes + ["No reaction"]}
            q = _metal_q(metal)
            salt, nm, st = ionic_formula(metal + "^" + str(q) + "+", sp["an"] + charge_text(sp["anq"]))
            freed = "H2" if other == "H" else other
            return {"kind": "single", "reactants": [el, comp],
                    "products": [salt, freed], "notes": notes}
    # double replacement / acid-base / gas forming
    pa = split_ionic(a0)
    pb = split_ionic(b0)
    if not pa or not pb:
        return {"kind": "none", "notes": ["Need two ionic compounds", "or a metal + compound"]}
    cat1, cat2 = pa["cat"], pb["cat"]
    an1, an2 = pa["an"], pb["an"]
    products = []
    gas = False
    for cat, q, an, aq in ((cat1, pa["catq"], an2, pb["anq"]),
                           (cat2, pb["catq"], an1, pa["anq"])):
        if cat == "H" and an == "OH":
            products.append("H2O")
            notes.append("H+ + OH- -> H2O")
            continue
        if cat == "H" and an in ("CO3", "HCO3"):
            products += ["H2O", "CO2"]
            notes.append("H2CO3 -> H2O + CO2(g)")
            gas = True
            continue
        if cat == "H" and an in ("SO3", "HSO3"):
            products += ["H2O", "SO2"]
            notes.append("H2SO3 -> H2O + SO2(g)")
            gas = True
            continue
        if cat == "H" and an == "S":
            products.append("H2S")
            notes.append("H2S(g) forms")
            gas = True
            continue
        if cat == "NH4" and an == "OH":
            products += ["NH3", "H2O"]
            notes.append("NH4OH -> NH3(g) + H2O")
            gas = True
            continue
        f, nm, st = ionic_formula(cat + charge_text(q), an + charge_text(aq))
        if cat == "H" and an in ("Cl", "Br", "I", "NO3", "ClO4", "ClO3"):
            pass
        products.append(f)
    # does anything drive it?
    driving = gas or ("H2O" in products)
    for f in products:
        if state_of(f) == "(s)":
            driving = True
            notes.append(f + " precipitates")
    weak = []
    for f in products:
        sp = split_ionic(f)
        if sp and sp["cat"] == "H" and f not in STRONG_ACIDS:
            weak.append(f)
    if weak:
        driving = True
        notes.append("weak acid " + ", ".join(weak) + " forms")
    if not driving:
        return {"kind": "none", "reactants": [a0, b0], "products": products,
                "notes": ["All products aqueous:", "no reaction"]}
    # merge duplicate H2O
    merged = []
    for f in products:
        if f not in merged:
            merged.append(f)
    return {"kind": "double", "reactants": [a0, b0], "products": merged,
            "notes": notes}


def _species_ions(formula, coef, state):
    """Total-ionic pieces for one species: list of (text, count)."""
    s = strip_state(formula)[0]
    if state != "(aq)":
        return [(s + state, coef)]
    sp = split_ionic(s)
    if not sp:
        return [(s + "(aq)", coef)]
    if sp["cat"] == "H" and s not in STRONG_ACIDS:
        return [(s + "(aq)", coef)]
    if sp["cat"] == "H" and s == "H2SO4":
        pass
    cat = sp["cat"] + charge_text(sp["catq"])
    an = sp["an"] + charge_text(sp["anq"])
    return [(cat + "(aq)", coef * sp["ncat"]), (an + "(aq)", coef * sp["nan"])]


def _add(lst, text, n):
    for item in lst:
        if item[0] == text:
            item[1] += n
            return
    lst.append([text, n])


def _side_text(items):
    parts = []
    for t, n in items:
        if n:
            parts.append((str(n) if n != 1 else "") + t)
    return " + ".join(parts)


def equations(reactants, products, states=None):
    """Balance and write molecular, total ionic and net ionic forms.

    reactants/products: formulas (states optional). Returns dict of
    lines and the coefficient list."""
    lf = [strip_state(f)[0] for f in reactants]
    rf = [strip_state(f)[0] for f in products]
    coefs = balance(lf, rf)
    st = []
    for f in list(reactants) + list(products):
        st.append(state_of(f))
    mol = []
    k = 0
    for side in (lf, rf):
        parts = []
        for f in side:
            c = coefs[k]
            parts.append((str(c) if c != 1 else "") + f + st[k])
            k += 1
        mol.append(" + ".join(parts))
    left = []
    right = []
    k = 0
    for f in lf:
        for t, n in _species_ions(f, coefs[k], st[k]):
            _add(left, t, n)
        k += 1
    for f in rf:
        for t, n in _species_ions(f, coefs[k], st[k]):
            _add(right, t, n)
        k += 1
    total = _side_text(left) + " -> " + _side_text(right)
    spect = []
    for item in left:
        for other in right:
            if other[0] == item[0]:
                m = min(item[1], other[1])
                if m:
                    item[1] -= m
                    other[1] -= m
                    if item[0] not in spect:
                        spect.append(item[0])
    gg = 0
    for item in left + right:
        gg = _gcd(gg, item[1])
    if gg > 1:
        for item in left + right:
            item[1] //= gg
    if not [i for i in left if i[1]] or not [i for i in right if i[1]]:
        net = "No net reaction"
    else:
        net = _side_text(left) + " -> " + _side_text(right)
    return {"molecular": mol[0] + " -> " + mol[1], "total": total,
            "net": net, "spectators": spect, "coefs": coefs}


def precipitates(formulas):
    """Mix several solutions: which ion pairs are insoluble?"""
    cats = []
    ans = []
    for f in formulas:
        sp = split_ionic(strip_state(f)[0])
        if not sp:
            raise ValueError("Not ionic: " + f)
        c = (sp["cat"], sp["catq"])
        a = (sp["an"], sp["anq"])
        if c not in cats:
            cats.append(c)
        if a not in ans:
            ans.append(a)
    out = []
    for c, cq in cats:
        for a, aq in ans:
            if c == "H":
                continue
            ok, why = solubility(c, a, cq)
            if not ok:
                f, nm, st = ionic_formula(c + charge_text(cq), a + charge_text(aq))
                out.append((f, why))
    return out, cats, ans


def acid_info(formula):
    s = strip_state(formula)[0]
    sp = split_ionic(s)
    if not sp or sp["cat"] != "H":
        return None
    n = sp["ncat"]
    kind = ("mono", "di", "tri")[n - 1] if n <= 3 else str(n)
    return {"protons": n, "kind": kind + "protic",
            "strong": s in STRONG_ACIDS, "anion": sp["an"]}


# ----------------------------------------------------------------------
# Redox and reaction type
# ----------------------------------------------------------------------

_E = ("e", "e-", "e^-", "e^1-", "e1-")


def _no_electrons(text):
    """Remove e- from a half-reaction. -> (text, e on left, e on right)."""
    for arrow in ("->", "=", ">", ":"):   # ":" is easy to type on the Evo
        if arrow in text:
            left, right = text.split(arrow, 1)
            break
    else:
        raise ValueError("Use -> between sides")
    sides = []
    found = []
    for side in (left, right):
        keep = []
        e = False
        for sp in _split_species(side):
            t = sp.replace(" ", "").lstrip("0123456789")
            if t in _E:
                e = True
            else:
                keep.append(sp)
        sides.append(" + ".join(keep))
        found.append(e)
    return sides[0] + " -> " + sides[1], found[0], found[1]


def _num(t):
    if "/" in t:
        a, b = t.split("/")
        return float(a) / float(b)
    return float(t)


def ox_map(formula):
    rows, st = oxidation_states(strip_state(formula)[0])
    out = []
    for sym, val in rows:
        out.append((sym, val, _num(val)))
    return out


def redox(text):
    """Which element is oxidized/reduced and the agents.
    Returns dict: changes [(sym, from, to, 'oxidized'/'reduced', left
    species)], ox_agent, red_agent, rows (text)."""
    clean, el, er = _no_electrons(text)
    left, right = parse_equation(clean)
    lm = [(f, ox_map(f)) for c, f in left]
    rm = [(f, ox_map(f)) for c, f in right]
    rows = []
    for f, m in lm + rm:
        rows.append(strip_state(f)[0] + ": " +
                    " ".join([s + v for s, v, x in m]))
    changes = []
    for fl, ml in lm:
        for sym, vl, xl in ml:
            for fr, mr in rm:
                for sym2, vr, xr in mr:
                    if sym2 == sym and abs(xr - xl) > 1e-9:
                        kind = "oxidized" if xr > xl else "reduced"
                        item = (sym, vl, vr, kind, fl)
                        if item not in changes:
                            changes.append(item)
    ox_agent = []
    red_agent = []
    for sym, a, b, kind, fl in changes:
        if kind == "oxidized" and fl not in red_agent:
            red_agent.append(fl)
        if kind == "reduced" and fl not in ox_agent:
            ox_agent.append(fl)
    note = None
    if el and not er:
        note = "e- on left: reduction half"
    elif er and not el:
        note = "e- on right: oxidation half"
    return {"changes": changes, "ox_agent": ox_agent,
            "red_agent": red_agent, "rows": rows, "note": note}


def _base(f):
    s = strip_state(f)[0]
    if s == "NH3":
        return True
    sp = split_ionic(s)
    return bool(sp) and sp["an"] in ("OH", "CO3", "HCO3")


def classify(text):
    """Reaction types for an equation. -> list of (type, why)."""
    clean, el, er = _no_electrons(text)
    left, right = parse_equation(clean)
    lf = [f for c, f in left]
    rf = [f for c, f in right]
    ls = [strip_state(f)[0] for f in lf]
    rs = [strip_state(f)[0] for f in rf]
    out = []
    if "O2" in ls and "CO2" in rs:
        out.append(("combustion", "fuel + O2 -> CO2 (+ H2O)"))
    acids = [f for f in lf if acid_info(f)]
    bases = [f for f in lf if _base(f)]
    if acids and bases:
        out.append(("acid-base", strip_state(acids[0])[0] + " + " +
                    strip_state(bases[0])[0] + " -> salt + water"))
    ionic_left = len(lf) == 2 and all([split_ionic(s) for s in ls])
    if ionic_left:
        for f in rf:
            s = strip_state(f)[0]
            st = state_of(f)
            if st == "(s)" and split_ionic(s):
                out.append(("precipitation", s + " is insoluble"))
                break
        for gas in ("CO2", "H2S", "NH3", "SO2"):
            if gas in rs:
                out.append(("gas evolution", gas + "(g) forms"))
                break
    try:
        r = redox(text)
        if r["changes"]:
            out.append(("redox", "oxidation numbers change"))
    except ValueError:
        pass
    if len(rf) == 1 and len(lf) > 1:
        out.append(("synthesis", "one product"))
    elif len(lf) == 1 and len(rf) > 1:
        out.append(("decomposition", "one reactant"))
    if not out:
        out.append(("none of the above", ""))
    return out
