"""ZZSTO.py -- stoichiometry, solutions, gases, empirical formulas.

Pure logic for STOICH, GAS and EMPIRIC. No ti_* imports and no side
effects on import. Every function returns (result, steps) where steps
are short lines (32 columns) ready to print.
"""

import math
from ZZFORM import (Num, exact, mul, div, add, scale, fmt, fnum, g,
                     molar_mass, parse_formula, parse_equation, balance,
                     check_balance, equation_text, mass_of, parse_num,
                     _gcd, balanced, unit_info)

from ZZFORM import R_ATM, R_J
R_SI = R_J            # J / (mol K), course value 8.31446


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
    from ZZFORM import split_ionic, charge_text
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


# ----------------------------------------------------------------------
# Gases
# ----------------------------------------------------------------------

# dimensions for ZZUI.ask_qty (any SI prefix is accepted)
P_UNITS = "pres"
V_UNITS = "vol"
T_UNITS = "temp"
N_UNITS = "amt"


def ideal_gas(P, V, n, T):
    """Exactly one argument is None. Units: atm, L, mol, K."""
    _one_unknown((P, V, n, T))
    Rn = exact(R_ATM)
    if P is None:
        r = div(mul(n, Rn, T), V)
        return r, ["P = nRT/V", "  = " + fnum(r) + " atm",
                   "  = " + fmt(r.v * 760, r.sf) + " mmHg"]
    if V is None:
        r = div(mul(n, Rn, T), P)
        return r, ["V = nRT/P", "  = " + g(n.v, 4) + "(0.08206)(" + g(T.v, 5) + ")",
                   "    / " + g(P.v, 4), "  = " + fnum(r) + " L"]
    if n is None:
        r = div(mul(P, V), mul(Rn, T))
        return r, ["n = PV/RT", "  = " + fnum(r) + " mol"]
    r = div(mul(P, V), mul(n, Rn))
    return r, ["T = PV/nR", "  = " + fnum(r) + " K",
               "  = " + fmt(r.v - 273.15, r.sf) + " C"]


def gas_molar_mass(mass, P, V, T):
    n = div(mul(P, V), mul(exact(R_ATM), T))
    M = div(mass, n)
    steps = [
        "n = PV/RT",
        "  = " + g(P.v, 4) + " x " + g(V.v, 4) + " /",
        "    (0.08206 x " + g(T.v, 5) + ")",
        "  = " + g(n.v, 5) + " mol",
        "M = m/n = " + fnum(mass) + "/" + g(n.v, 5),
        "  = " + fnum(M) + " g/mol",
    ]
    return M, steps


def gas_density(P, M, T):
    d = div(mul(P, M), mul(exact(R_ATM), T))
    return d, ["d = PM/RT = " + fnum(d) + " g/L"]


def combined_gas(P1, V1, T1, P2, V2, T2):
    """P1V1/T1 = P2V2/T2. Blank (exact 1) cancels; one value is None."""
    vals = [P1, V1, T1, P2, V2, T2]
    names = ["P1", "V1", "T1", "P2", "V2", "T2"]
    k = vals.index(None)
    for i in range(6):
        if vals[i] is None and i != k:
            raise ValueError("Only one unknown")
    one = exact(1)
    P1, V1, T1, P2, V2, T2 = [v if v is not None else one for v in vals]
    if k == 0:
        r = div(mul(P2, V2, T1), mul(T2, V1))
    elif k == 1:
        r = div(mul(P2, V2, T1), mul(T2, P1))
    elif k == 2:
        r = div(mul(P1, V1, T2), mul(P2, V2))
    elif k == 3:
        r = div(mul(P1, V1, T2), mul(T1, V2))
    elif k == 4:
        r = div(mul(P1, V1, T2), mul(T1, P2))
    else:
        r = div(mul(P2, V2, T1), mul(P1, V1))
    return r, ["P1V1/T1 = P2V2/T2", names[k] + " = " + fnum(r)]


# Maxwell-Boltzmann ----------------------------------------------------

def _shape(x):
    """f(v)/f(vmp) with x = v/vmp."""
    return x * x * math.exp(1.0 - x * x)


def _bisect(target, lo, hi, rising):
    for unused in range(80):
        mid = (lo + hi) / 2.0
        if (_shape(mid) < target) == rising:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def mb_speeds(M_gmol, T):
    """Most probable, mean and rms speeds (m/s) for M in g/mol, T in K."""
    M = M_gmol / 1000.0
    vmp = math.sqrt(2 * R_SI * T / M)
    vavg = math.sqrt(8 * R_SI * T / (math.pi * M))
    vrms = math.sqrt(3 * R_SI * T / M)
    steps = [
        "M = " + g(M, 5) + " kg/mol",
        "vmp = sqrt(2RT/M)",
        "    = " + ("%.1f" % vmp) + " m/s",
        "vavg = sqrt(8RT/piM)",
        "    = " + ("%.1f" % vavg) + " m/s",
        "vrms = sqrt(3RT/M)",
        "    = " + ("%.1f" % vrms) + " m/s",
    ]
    return (vmp, vavg, vrms), steps


def mb_fraction(M_gmol, T, frac):
    """Speeds where f(v) = frac * f(vmp), below and above the peak."""
    if frac <= 0 or frac > 1:
        raise ValueError("Fraction must be 0-1")
    vmp = math.sqrt(2 * R_SI * T / (M_gmol / 1000.0))
    if frac == 1:
        return (vmp, vmp), ["Peak: " + ("%.1f" % vmp) + " m/s"]
    lo = _bisect(frac, 0.0, 1.0, True)
    hi = _bisect(frac, 1.0, 6.0, False)
    steps = [
        "f(v)/f(vmp) = x^2 e^(1-x^2)",
        "  with x = v/vmp; solve = " + g(frac, 3),
        "x = " + ("%.4f" % lo) + " or " + ("%.4f" % hi),
        "vmp = " + ("%.1f" % vmp) + " m/s",
        "lower v = " + ("%.0f" % (lo * vmp)) + " m/s",
        "higher v = " + ("%.0f" % (hi * vmp)) + " m/s",
    ]
    return (lo * vmp, hi * vmp), steps


def mb_ratio(M_gmol, T, v):
    vmp = math.sqrt(2 * R_SI * T / (M_gmol / 1000.0))
    r = _shape(v / vmp)
    return r, ["f(v)/f(vmp) = " + g(r, 4)]


def rms_solve(v, T, M_gmol):
    """v_rms = sqrt(3RT/M); exactly one of v, T, M (g/mol) is None.
    Returns (name, value, steps); also gives average KE."""
    _one_unknown((v, T, M_gmol))
    if v is None:
        M = M_gmol / 1000.0
        r = math.sqrt(3 * R_SI * T / M)
        st = ["v = sqrt(3RT/M)",
              "  = sqrt(3 x 8.31446 x " + g(T, 5) + " / " + g(M, 5) + ")",
              "  = " + ("%.1f" % r) + " m/s"]
        name = "v"
    elif T is None:
        r = v * v * (M_gmol / 1000.0) / (3 * R_SI)
        T = r
        st = ["T = v^2 M / 3R", "  = " + g(r, 5) + " K", "  = " + g(r - 273.15, 5) + " C"]
        name = "T"
    else:
        r = 3 * R_SI * T / (v * v) * 1000.0
        st = ["M = 3RT / v^2", "  = " + g(r, 5) + " g/mol"]
        name = "M"
    if T is not None:
        st.append("KE avg = 3/2 RT = " + g(1.5 * R_SI * T, 4) + " J/mol")
    return name, r, st


def graham(M1, M2):
    r = math.sqrt(M2 / M1)
    return r, ["rate1/rate2 = sqrt(M2/M1)", "  = " + g(r, 4)]


# ----------------------------------------------------------------------
# Empirical formulas
# ----------------------------------------------------------------------

def _whole(ratios):
    """Smallest multiplier 1..8 that makes every ratio near-integer."""
    for k in range(1, 9):
        okk = True
        for r in ratios:
            v = r * k
            if abs(v - round(v)) > 0.1 * max(1, k / 2.0):
                okk = False
                break
        if okk:
            return k, [int(round(r * k)) for r in ratios]
    return 1, [int(round(r)) for r in ratios]


def empirical(pairs):
    """pairs: list of (symbol, grams or percent as float).
    Returns (formula text, steps)."""
    steps = []
    mols = []
    for sym, m in pairs:
        n = m / mass_of(sym)
        mols.append(n)
        steps.append(sym + ": " + g(m, 4) + "/" + g(mass_of(sym), 5) + " = " + g(n, 4))
    small = min(mols)
    ratios = [n / small for n in mols]
    for i in range(len(pairs)):
        steps.append(pairs[i][0] + ": " + g(mols[i], 4) + "/" + g(small, 4) + " = " + ("%.3f" % ratios[i]))
    k, whole = _whole(ratios)
    if k > 1:
        steps.append("Multiply all by " + str(k))
    text = ""
    for i in range(len(pairs)):
        text += pairs[i][0] + (str(whole[i]) if whole[i] != 1 else "")
    steps.append("Empirical: " + text)
    return text, steps


def combustion(sample, co2, h2o, other="O"):
    """CxHy(Oz) from combustion masses (g). O (or `other`) by
    difference. Returns (formula, steps)."""
    mC = co2 * mass_of("C") / (mass_of("C") + 2 * mass_of("O"))
    mH = h2o * 2 * mass_of("H") / (2 * mass_of("H") + mass_of("O"))
    steps = [
        "g C = " + g(co2, 4) + " x 12.011/44.009",
        "    = " + g(mC, 4) + " g",
        "g H = " + g(h2o, 4) + " x 2.016/18.015",
        "    = " + g(mH, 4) + " g",
    ]
    pairs = [("C", mC), ("H", mH)]
    rest = sample - mC - mH
    if other and rest > 0.002 * sample:
        steps.append("g " + other + " = " + g(sample, 4) + " - " + g(mC, 4) + " - " + g(mH, 4))
        steps.append("    = " + g(rest, 4) + " g")
        pairs.append((other, rest))
    text, more = empirical(pairs)
    return text, steps + more


def molecular(empirical_text, molar):
    em, unused = molar_mass(empirical_text)
    k = int(round(molar / em))
    if k < 1:
        k = 1
    counts, ch = parse_formula(empirical_text)
    text = ""
    for sym, n in counts:
        text += sym + (str(n * k) if n * k != 1 else "")
    return text, ["Emp. mass = " + g(em, 5),
                  "n = " + g(molar, 5) + "/" + g(em, 5) + " = " + g(molar / em, 3),
                  "Molecular: " + text]
