STRONG_ACIDS = ('HCl', 'HBr', 'HI', 'HNO3', 'HClO4', 'HClO3', 'H2SO4')
def classify(text):
    from ZZELE1 import strip_state
    from ZZEQN1 import parse_equation
    from ZZION3 import split_ionic
    from ZZRXN4 import state_of
    from ZZRXN5 import _base, _no_electrons, acid_info, redox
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
STRONG_BASE_CAT = ("Li", "Na", "K", "Rb", "Cs", "Ca", "Sr", "Ba")
def ions_of(formula):
    from ZZION3 import split_ionic
    sp = split_ionic(formula)
    if not sp:
        return None
    return sp
def is_strong_acid(f):
    from ZZELE1 import strip_state
    return strip_state(f)[0] in STRONG_ACIDS
