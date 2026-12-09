import math
R_ATM = 0.0820574
R_J = 8.31446
N_UNITS = "amt"
T_UNITS = "temp"
P_UNITS = "pres"
V_UNITS = "vol"
def _one_unknown(vals):
    if len([v for v in vals if v is None]) != 1:
        raise ValueError("Mark exactly one value x")
def ideal_gas(P, V, n, T):
    from ZZNUM1 import exact, fmt, fnum, g
    from ZZNUM2 import div, mul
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
    from ZZNUM1 import exact, fnum, g
    from ZZNUM2 import div, mul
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
    from ZZNUM1 import exact, fnum
    from ZZNUM2 import div, mul
    d = div(mul(P, M), mul(exact(R_ATM), T))
    return d, ["d = PM/RT = " + fnum(d) + " g/L"]
def combined_gas(P1, V1, T1, P2, V2, T2):
    from ZZNUM1 import exact, fnum
    from ZZNUM2 import div, mul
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
def mb_speeds(M_gmol, T):
    from ZZNUM1 import g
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
R_SI = R_J
def _bisect(target, lo, hi, rising):
    for unused in range(80):
        mid = (lo + hi) / 2.0
        if (_shape(mid) < target) == rising:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0
def mb_fraction(M_gmol, T, frac):
    from ZZNUM1 import g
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
def _shape(x):
    return x * x * math.exp(1.0 - x * x)
