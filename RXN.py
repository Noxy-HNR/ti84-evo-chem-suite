"""RXN.py -- predict products, precipitates, net ionic equations,
activity series, acid facts.

Shell program. Needs ZZELEM, ZZEQN, ZZION, ZZNUM, ZZRXN and ZZUI on the
calculator.
Type q at any prompt to return to the menu.
Add (s) to force a solid reactant: FeSO3(s)
"""

from ZZELEM import charge_text
from ZZION import split_ionic
from ZZEQN import parse_equation, balanced
from ZZUI import out, lines, ask, ask_f, run
from ZZRXN import (predict, equations, precipitates, solubility,
                     ACTIVITY, acid_info, state_of, redox, classify)


def _show(eq):
    out("Molecular:")
    out(eq["molecular"])
    out("Total ionic:")
    out(eq["total"])
    out("NET ionic:")
    out(eq["net"])
    if eq["spectators"]:
        out("Spectators: " + " ".join(eq["spectators"]))


def do_predict():
    a = ask_f("Reactant 1? ", "zn, then hcl")
    b = ask_f("Reactant 2? ")
    p = predict(a, b)
    lines(p["notes"])
    if p["kind"] == "none":
        return
    if p["kind"] == "combustion":
        lf, rf, coefs, st = balanced(" + ".join(p["reactants"]) + " -> " +
                                     " + ".join(p["products"]))
        lines(st)
        return
    eq = equations(p["reactants"], p["products"])
    _show(eq)


def do_given():
    out("Products you already know:")
    eq = ask_f("Equation? ", "agno3 + nacl : agcl + nano3")
    left, right = parse_equation(eq)
    r = equations([f for c, f in left], [f for c, f in right])
    _show(r)


def do_mix():
    out("Solutions mixed; blank ends")
    out("e.g. agno3, then nacl")
    fs = []
    while True:
        f = ask_f("Solution " + str(len(fs) + 1) + "? ")
        if not f:
            break
        fs.append(f)
    hits, cats, ans = precipitates(fs)
    if not hits:
        out("No precipitate forms.")
    for f, why in hits:
        out("PPT: " + f)
        out("  " + why)


def dissolution(f):
    """Fe2(SO4)3 -> 2Fe^3+(aq) + 3SO4^2-(aq); molecular X(s) -> X(aq)."""
    sp = split_ionic(f)
    if not sp:
        return f + "(s) -> " + f + "(aq)"
    parts = []
    for ion, q, n in ((sp["cat"], sp["catq"], sp["ncat"]),
                      (sp["an"], sp["anq"], sp["nan"])):
        parts.append((str(n) if n > 1 else "") + ion + charge_text(q) + "(aq)")
    return f + "(s) -> " + " + ".join(parts)


def do_soluble():
    f = ask_f("Compound? ", "pbcl2, nh4no3")
    sp = split_ionic(f)
    if not sp:
        out("Not recognised as ionic.")
        return
    ok, why = solubility(sp["cat"], sp["an"], sp["catq"])
    out(f + ": " + ("SOLUBLE" if ok else "INSOLUBLE"))
    out(why)
    if ok:
        out("Dissolves:")
        out(dissolution(f))


def do_activity():
    out("Most active first:")
    out(" ".join(ACTIVITY[:11]))
    out(" ".join(ACTIVITY[11:]))
    out("A metal displaces any ion")
    out("listed after it.")


def do_acid():
    f = ask_f("Acid formula? ", "h2so4, hc2h3o2")
    info = acid_info(f)
    if not info:
        out("Not an H+ acid formula.")
        return
    out(f + ": " + info["kind"])
    out(("STRONG" if info["strong"] else "weak") + " acid")
    out("Anion: " + info["anion"])


def do_redox():
    out("Equation or half-reaction")
    out("e.g. zn + cuso4 : znso4 + cu")
    r = redox(ask_f("Equation? "))
    lines(r["rows"])
    if r["note"]:
        out(r["note"])
    if not r["changes"]:
        out("No ox. number changes:")
        out("NOT a redox reaction")
        return
    for sym, a, b, kind, f in r["changes"]:
        out(sym + ": " + a + " -> " + b + " " + kind.upper())
    if r["red_agent"]:
        out("Reducing agent: " + ", ".join(r["red_agent"]))
    if r["ox_agent"]:
        out("Oxidizing agent: " + ", ".join(r["ox_agent"]))


def do_type():
    out("Add states if known: (s)(aq)")
    for kind, why in classify(ask_f("Equation? ", "2h2 + o2 : 2h2o")):
        out(kind.upper())
        if why:
            out("  " + why)


run("RXN", ["Predict products", "Ionic eqns, given products",
            "Mix solutions: ppt?", "Solubility of a compound",
            "Activity series", "Acid: protic / strong",
            "Redox: ox/red + agents", "Reaction type"],
    [do_predict, do_given, do_mix, do_soluble, do_activity, do_acid,
     do_redox, do_type])
