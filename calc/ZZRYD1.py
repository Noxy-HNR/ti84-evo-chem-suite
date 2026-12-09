RB = 1.097e-2
PLANCK = 6.62607e-34
LIGHT = 299792458.0
HC_NM = PLANCK * LIGHT * 1e9
def sci(x, digits=4):
    if x == 0:
        return "0"
    s = "{:.{d}e}".format(x, d=digits - 1)
    mant, exp = s.split("e")
    exp = int(exp)
    if -4 < exp < 5:
        dec = digits - 1 - exp
        if dec <= 0:
            return "{:.0f}".format(float(mant) * (10 ** exp))
        out = "{:.{d}f}".format(x, d=dec)
        if "." in out:
            out = out.rstrip("0").rstrip(".")
        return out
    if "." in mant:
        mant = mant.rstrip("0").rstrip(".")
    return mant + "e" + str(exp)
def photon_energy(lam_nm):
    return HC_NM / lam_nm
def energy_steps(lam_nm):
    e = photon_energy(lam_nm)
    return [
        "E = hc / L",
        "E = (6.626e-34)(2.998e8)",
        "     / (" + sci(lam_nm) + " x 1e-9 m)",
        "E = " + sci(e) + " J",
    ], e
def from_levels(ni, nf):
    if ni < 1 or nf < 1:
        raise ValueError("n must be 1 or more.")
    if ni == nf:
        raise ValueError("ni and nf must differ.")
    inv = RB * (1.0 / (nf * nf) - 1.0 / (ni * ni))
    kind = "emission" if inv > 0 else "absorption"
    lam = 1.0 / abs(inv)
    steps = [
        "1/L = Rb (1/nf^2 - 1/ni^2)",
        "1/L = 1.097e-2 (1/" + str(nf) + "^2",
        "       - 1/" + str(ni) + "^2)",
        "1/L = 1.097e-2 x",
        "   (" + sci(1.0 / (nf * nf), 3)
        + " - " + sci(1.0 / (ni * ni), 3) + ")",
        "1/L = " + sci(inv) + " /nm",
    ]
    if kind == "absorption":
        steps.append("negative -> absorption")
    steps.append("L = 1 / " + sci(abs(inv)))
    steps.append("L = " + sci(lam) + " nm")
    esteps, e = energy_steps(lam)
    steps.extend(esteps)
    return lam, e, steps, kind
def _nearest_int(x):
    return int(x + 0.5)
def solve_for_n(lam_nm, known_n, known_is):
    if lam_nm <= 0:
        raise ValueError("Wavelength must be positive.")
    if known_n < 1:
        raise ValueError("n must be 1 or more.")
    inv = 1.0 / (RB * lam_nm)
    k2 = 1.0 / (known_n * known_n)
    steps = [
        "1/L = Rb (1/nf^2 - 1/ni^2)",
        "1/(Rb L) = 1/nf^2 - 1/ni^2",
        "1/(1.097e-2 x " + sci(lam_nm) + ")",
        "   = " + sci(inv),
    ]
    if known_is == "nf":
        target = k2 - inv
        steps.append("1/ni^2 = 1/" + str(known_n) + "^2 - " + sci(inv))
        label = "ni"
    else:
        target = k2 + inv
        steps.append("1/nf^2 = " + sci(inv) + " + 1/" + str(known_n) + "^2")
        label = "nf"
    steps.append("1/" + label + "^2 = " + sci(target))
    if target <= 0:
        steps.append("No level fits that L.")
        return None, None, steps
    raw = (1.0 / target) ** 0.5
    near = _nearest_int(raw)
    steps.append(label + " = sqrt(1 / " + sci(target) + ")")
    steps.append(label + " = " + sci(raw))
    steps.append("nearest whole n = " + str(near))
    return raw, near, steps
SERIES = (
    (1, "Lyman", "UV"),
    (2, "Balmer", "visible"),
    (3, "Paschen", "IR"),
    (4, "Brackett", "IR"),
    (5, "Pfund", "IR"),
)
def series_for(nf):
    for (n, nm, where) in SERIES:
        if n == nf:
            return nm + " (" + where + ")"
    return None
AVOGADRO = 6.02214e23
def energy_to_wavelength(e_j):
    if e_j <= 0:
        raise ValueError("Energy must be positive.")
    return HC_NM / e_j
