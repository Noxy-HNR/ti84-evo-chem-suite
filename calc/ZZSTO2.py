def limiting(lf, rf, coefs, amounts, product, actual=None):
    from ZZELE2 import molar_mass
    from ZZNUM1 import Num, exact, fnum, g
    from ZZNUM2 import div, mul
    from ZZNUM3 import scale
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
def ion_molarities(m, formula):
    from ZZNUM1 import fnum
    from ZZNUM3 import scale
    from ZZELE3 import charge_text
    from ZZION3 import split_ionic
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
def dilution(m1, v1, m2, v2):
    from ZZNUM1 import fnum
    from ZZNUM2 import div, mul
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
def _one_unknown(vals):
    if len([v for v in vals if v is None]) != 1:
        raise ValueError("Mark exactly one value x")
def density_solve(d, m, v):
    from ZZNUM1 import fnum
    from ZZNUM2 import div, mul
    _one_unknown((d, m, v))
    if d is None:
        r = div(m, v)
        return r, ["d = m/V = " + fnum(r)]
    if m is None:
        r = mul(d, v)
        return r, ["m = d x V = " + fnum(r)]
    r = div(m, d)
    return r, ["V = m/d = " + fnum(r)]
def molarity(mass_g, formula, vol_l):
    from ZZELE2 import molar_mass
    from ZZNUM1 import exact, fnum, g
    from ZZNUM2 import div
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
