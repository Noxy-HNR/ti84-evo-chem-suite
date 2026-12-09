def analyze_condensed(text):
    from ZZBON3 import _expected
    from ZZBON4 import parse_condensed
    from ZZELE2 import valence_of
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
def sigma_pi_formula(formula, rings=0):
    from ZZELE2 import parse_formula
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
