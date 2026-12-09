"""ZZSTO.py -- amounts (g, mol, mL + M), limiting reactant and yield,
molarity, dilution and density. Gas laws are in ZZGASL, empirical
formulas in ZZEMP (split to save calculator memory).

Never run this file by itself. No side effects on import.
"""

from ZZNUM import Num, div, exact, fnum, g, mul, parse_num, scale, unit_info
from ZZELEM import molar_mass

# ----------------------------------------------------------------------
# Amount parsing: "8.8", "8.8 g", "0.2 mol", "275 mL 0.725 M"
# ----------------------------------------------------------------------



def _tokens(text):
    """'275mL 0.725M' -> [('275', 'mL'), ('0.725', 'M')]."""
    out = []
    s = text.replace(",", " ").strip()
    i = 0
    while i < len(s):
        while i < len(s) and s[i] == " ":
            i += 1
        j = i
        while j < len(s) and (s[j].isdigit() or s[j] in ".-+"):
            j += 1
        if j < len(s) and s[j] in "eE" and j + 1 < len(s) and (
                s[j + 1].isdigit() or s[j + 1] in "+-"):
            j += 1
            while j < len(s) and (s[j].isdigit() or s[j] in "+-"):
                j += 1
        num = s[i:j]
        while j < len(s) and s[j] == " ":
            j += 1
        k = j
        while k < len(s) and not (s[k].isdigit() or s[k] in ".") and s[k] != " ":
            k += 1
        unit = s[j:k]
        if not num:
            raise ValueError("Expected a number near " + s[i:i + 6])
        out.append((num, unit))
        i = k
    return out


def amount_to_mol(text, formula):
    """Return (Num mol, steps) from a typed amount of `formula`."""
    toks = _tokens(text)
    mass = None
    mol = None
    vol = None
    molar = None
    mass_note = None
    for num, unit in toks:
        n = parse_num(num)
        if unit.lower() == "mol/l":
            unit = "M"
        f, dim = unit_info(unit) if unit else (1.0, "mass")
        if dim == "len" and unit[-1:] == "m":    # 0.100 m typed for M
            f, dim = unit_info(unit[:-1] + "M")
        if dim == "conc":
            molar = scale(n, f)
        elif dim == "mass":
            mass = scale(n, f)
            if unit and unit != "g":
                mass_note = num + " " + unit
        elif dim == "amt":
            mol = scale(n, f)
        elif dim == "vol":
            vol = scale(n, f)
        else:
            raise ValueError("Use mass, mol, volume or M")
    steps = []
    if mol is not None:
        steps.append(formula + ": " + fnum(mol) + " mol")
        return mol, steps
    if vol is not None and molar is not None:
        mol = mul(vol, molar)
        steps.append(formula + ": " + g(vol.v, 4) + " L x " + fnum(molar) + " M")
        steps.append("  = " + g(mol.v, 5) + " mol")
        return mol, steps
    if mass is not None:
        mm, unused = molar_mass(formula)
        mol = div(mass, exact(mm))
        if mass_note:
            steps.append(mass_note + " = " + fnum(mass) + " g")
        steps.append(formula + ": " + fnum(mass) + " g / " + g(mm, 6))
        steps.append("  = " + g(mol.v, 5) + " mol")
        return mol, steps
    raise ValueError("Give g, mol, or L/mL with M")


# ----------------------------------------------------------------------
# Equations and limiting reagent
# ----------------------------------------------------------------------

def limiting(lf, rf, coefs, amounts, product, actual=None):
    """amounts: list of (formula, Num mol) for reactants given.

    Returns dict with limiting, product mol/g, yield; and steps.
    """
    if not amounts:
        raise ValueError("Give at least one reactant")
    steps = []
    nl = len(lf)
    best = None
    for f, mol in amounts:
        i = lf.index(f)
        ext = div(mol, exact(coefs[i]))
        steps.append(f + ": " + g(mol.v, 4) + "/" + str(coefs[i]) + " = " + g(ext.v, 4))
        if best is None or ext.v < best[1].v:
            best = (f, ext)
    lim, ext = best
    if len(amounts) > 1:
        steps.append("Limiting: " + lim)
    j = rf.index(product) if product in rf else None
    if j is None:
        i = lf.index(product)
        coef = coefs[i]
    else:
        coef = coefs[nl + j]
    pmol = scale(ext, coef)
    mm, unused = molar_mass(product)
    pg = mul(pmol, exact(mm))
    steps.append("mol " + product + " = " + g(ext.v, 4) + " x " + str(coef))
    steps.append("  = " + g(pmol.v, 4) + " mol")
    steps.append("  x " + g(mm, 6) + " = " + g(pg.v, 5) + " g")
    res = {"limiting": lim, "extent": ext, "mol": pmol, "grams": pg}
    for f, mol in amounts:
        if f != lim:
            i = lf.index(f)
            used = scale(ext, coefs[i])
            left_mol = Num(mol.v - used.v, mol.sf)
            lmm, unused = molar_mass(f)
            steps.append(f + " left: " + g(left_mol.v, 4) + " mol")
            steps.append("  = " + g(left_mol.v * lmm, 4) + " g")
    if actual is not None:
        pct = scale(div(actual, pg), 100)
        res["percent"] = pct
        steps.append("% yield = " + fnum(actual) + "/" + g(pg.v, 5))
        steps.append("  x 100 = " + fnum(pct) + " %")
    return res, steps


# ----------------------------------------------------------------------
# Solutions
# ----------------------------------------------------------------------

def molarity(mass_g, formula, vol_l):
    """Molarity of the compound and of each ion it releases."""
    mm, unused = molar_mass(formula)
    mol = div(mass_g, exact(mm))
    m = div(mol, vol_l)
    steps = [
        "n = " + g(mass_g.v, 5) + " g / " + g(mm, 6),
        "  = " + g(mol.v, 5) + " mol",
        "M = " + g(mol.v, 5) + " / " + g(vol_l.v, 4) + " L",
        "  = " + fnum(m) + " M " + formula,
    ]
    return m, steps


def ion_molarities(m, formula):
    """List of (ion text, Num M) using ZZFORM.split_ionic."""
    from ZZELEM import charge_text
    from ZZION import split_ionic
    sp = split_ionic(formula)
    if not sp:
        return [], ["Not split into ions (molecular)"]
    rows = []
    steps = []
    for ion, q, n in ((sp["cat"], sp["catq"], sp["ncat"]),
                      (sp["an"], sp["anq"], sp["nan"])):
        im = scale(m, n)
        rows.append((ion + charge_text(q), im))
        steps.append("[" + ion + charge_text(q) + "] = " + str(n) + " x M = " + fnum(im) + " M")
    return rows, steps


def _one_unknown(vals):
    if len([v for v in vals if v is None]) != 1:
        raise ValueError("Mark exactly one value x")


def dilution(m1, v1, m2, v2):
    """Solve M1V1 = M2V2 for the one None."""
    _one_unknown((m1, v1, m2, v2))
    if m1 is None:
        r = div(mul(m2, v2), v1)
        return r, ["M1 = M2V2/V1 = " + fnum(r)]
    if v1 is None:
        r = div(mul(m2, v2), m1)
        return r, ["V1 = M2V2/M1 = " + fnum(r)]
    if m2 is None:
        r = div(mul(m1, v1), v2)
        return r, ["M2 = M1V1/V2 = " + fnum(r)]
    r = div(mul(m1, v1), m2)
    return r, ["V2 = M1V1/M2 = " + fnum(r)]


def density_solve(d, m, v):
    """d = m/V; exactly one of the three is None."""
    _one_unknown((d, m, v))
    if d is None:
        r = div(m, v)
        return r, ["d = m/V = " + fnum(r)]
    if m is None:
        r = mul(d, v)
        return r, ["m = d x V = " + fnum(r)]
    r = div(m, d)
    return r, ["V = m/d = " + fnum(r)]
