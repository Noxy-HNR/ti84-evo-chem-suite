STRONG_ACIDS = ('HCl', 'HBr', 'HI', 'HNO3', 'HClO4', 'HClO3', 'H2SO4')
def _species_ions(formula, coef, state):
    from ZZELE1 import strip_state
    from ZZELE3 import charge_text
    from ZZION3 import split_ionic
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
    from ZZELE1 import strip_state
    from ZZEQN2 import balance
    from ZZNUM2 import _gcd
    from ZZRXN4 import state_of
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
_G1 = ("Li", "Na", "K", "Rb", "Cs", "NH4")
_ACETATE = ("C2H3O2", "CH3COO", "CH3CO2")
_SLIGHT = (("Mg", "CO3"), ("Ca", "OH"), ("Ca", "CrO4"), ("Ca", "SO4"),
           ("Sn", "I"), ("Hg", "Br"), ("Pb", "Cl"), ("Pb", "Br"),
           ("Ag", "SO4"), ("Ag", "C2H3O2"), ("Ag", "CH3COO"),
           ("Ag", "CH3CO2"))
def solubility(cat, an, catq=None):
    from ZZRXN4 import _rule
    ok, why = _rule(cat, an, catq)
    if (cat, an) in _SLIGHT:
        why = why + "; table: slight"
    return ok, why
