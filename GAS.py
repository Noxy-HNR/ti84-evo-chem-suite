"""GAS.py -- ideal gas law, gas molar mass/density, combined gas law,
Maxwell-Boltzmann speeds, Graham's law.

Shell program. Needs ZZELEM, ZZGASL, ZZNUM and ZZUI on the calculator.
Units can follow a number: 760. mmHg, 145 mL, 50.0 C, 101.3 kPa.
Type ? for the unknown, q to return to the menu.
"""

from ZZNUM import fnum, g, exact
from ZZELEM import molar_mass
from ZZUI import out, lines, ask, ask_num, ask_qty, ask_f, run
from ZZGASL import (ideal_gas, gas_molar_mass, gas_density,
                   combined_gas, mb_speeds, mb_fraction, mb_ratio,
                   graham, rms_solve, P_UNITS, V_UNITS, T_UNITS, N_UNITS)


def _p(prompt="P? ", unk=False):
    return ask_qty(prompt, P_UNITS, "atm", unknown_ok=unk)


def _v(prompt="V? ", unk=False):
    return ask_qty(prompt, V_UNITS, "L", unknown_ok=unk)


def _t(prompt="T? ", unk=False):
    return ask_qty(prompt, T_UNITS, "K", unknown_ok=unk)


def _val(x):
    if x == "?" or x is None:
        return None
    return x[0]


def do_ideal():
    out("PV=nRT  x (or ?) = unknown")
    out("P: atm mmHg torr kPa bar")
    P = _val(_p("P? ", True))
    V = _val(_v("V (L or mL)? ", True))
    n = _val(ask_qty("n (mol)? ", N_UNITS, "mol", unknown_ok=True))
    T = _val(_t("T (K or C)? ", True))
    r, st = ideal_gas(P, V, n, T)
    lines(st)


def _mass_of_gas():
    s = ask_f("M g/mol or formula? ", "44.01 or co2")
    try:
        return float(s)
    except ValueError:
        m, unused = molar_mass(s)
        out("M(" + s + ") = " + g(m, 6))
        return m


def do_molar():
    out("M = mRT/PV")
    m = ask_num("mass (g)? ")
    P = _p()[0]
    V = _v("V (L or mL)? ")[0]
    T = _t("T (K or C)? ")[0]
    M, st = gas_molar_mass(m, P, V, T)
    lines(st)


def do_density():
    P = _p()[0]
    M = _mass_of_gas()
    T = _t("T (K or C)? ")[0]
    d, st = gas_density(P, exact(M), T)
    lines(st)


def do_combined():
    out("P1V1/T1=P2V2/T2")
    out("x = unknown, blank = cancels")
    out("Same units on both sides.")
    vals = []
    for p in ("P1? ", "V1? ", "T1 (K)? ", "P2? ", "V2? ", "T2 (K)? "):
        v = ask_num(p, blank_ok=True, unknown_ok=True)
        vals.append(v)
    k = None
    clean = []
    for i in range(6):
        if vals[i] == "?":
            k = i
            clean.append(None)
        elif vals[i] is None:
            clean.append(exact(1))
        else:
            clean.append(vals[i])
    if k is None:
        out("Mark one value with ?")
        return
    r, st = combined_gas(*clean)
    lines(st)


def _mt():
    M = _mass_of_gas()
    T = _t("T (K or C)? ")[0]
    return M, T.v


def do_speeds():
    M, T = _mt()
    r, st = mb_speeds(M, T)
    lines(st)


def do_fraction():
    out("Speed where f(v) is a")
    out("fraction of the peak height")
    M, T = _mt()
    f = ask_num("Fraction (0.5, 0.1)? ")
    r, st = mb_fraction(M, T, f.v)
    lines(st)


def do_ratio():
    M, T = _mt()
    v = ask_num("speed v (m/s)? ")
    r, st = mb_ratio(M, T, v.v)
    lines(st)


def do_rms():
    out("v_rms = sqrt(3RT/M)")
    out("x = unknown")
    t = ask("v_rms (m/s)? ")
    v = None if t in ("x", "X", "?") else float(t)
    T = _val(_t("T (K or C)? ", True))
    t = ask_f("M g/mol, formula or x? ", "44.01 or co2")
    if t in ("x", "X", "?"):
        M = None
    else:
        try:
            M = float(t)
        except ValueError:
            M = molar_mass(t)[0]
            out("M(" + t + ") = " + g(M, 6))
    name, r, st = rms_solve(v, T.v if T is not None else None, M)
    lines(st)


def do_graham():
    out("Gas 1:")
    M1 = _mass_of_gas()
    out("Gas 2:")
    M2 = _mass_of_gas()
    r, st = graham(M1, M2)
    lines(st)
    out("Gas 1 is " + g(r, 4) + "x as fast")


run("GAS", ["PV = nRT (any var)", "Molar mass of gas",
            "Gas density", "Combined gas law",
            "MB speeds vmp/avg/rms", "Speed at % of peak",
            "f(v)/f(peak) at v", "Graham effusion",
            "v_rms <-> T or M"],
    [do_ideal, do_molar, do_density, do_combined, do_speeds,
     do_fraction, do_ratio, do_graham, do_rms])
