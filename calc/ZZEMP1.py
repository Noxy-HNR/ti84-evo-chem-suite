def _whole(ratios):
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
    from ZZELE2 import mass_of
    from ZZNUM1 import g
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
def molecular(empirical_text, molar):
    from ZZELE2 import molar_mass, parse_formula
    from ZZNUM1 import g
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
def combustion(sample, co2, h2o, other="O"):
    from ZZELE2 import mass_of
    from ZZNUM1 import g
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
