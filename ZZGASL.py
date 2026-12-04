"""ZZGASL.py -- ideal gas law, gas molar mass and density, combined gas
law, Maxwell-Boltzmann speeds, rms speed and Graham's law.

Never run this file by itself. No side effects on import.
"""

import math
from ZZNUM import R_ATM, R_J, div, exact, fmt, fnum, g, mul

R_SI = R_J            # J / (mol K), course value 8.31446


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




def _one_unknown(vals):
    if len([v for v in vals if v is None]) != 1:
        raise ValueError("Mark exactly one value x")
