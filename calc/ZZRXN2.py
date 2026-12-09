ACTIVITY = ('Li', 'K', 'Ba', 'Ca', 'Na', 'Mg', 'Al', 'Mn', 'Zn', 'Cr', 'Fe', 'Cd', 'Co', 'Ni', 'Sn', 'Pb', 'H', 'Cu', 'Ag', 'Pd', 'Au')
STRONG_ACIDS = ('HCl', 'HBr', 'HI', 'HNO3', 'HClO4', 'HClO3', 'H2SO4')
def predict(a, b):
    from ZZELE1 import strip_state
    from ZZELE2 import parse_formula
    from ZZELE3 import charge_text, is_metal
    from ZZION3 import split_ionic
    from ZZION5 import ionic_formula
    from ZZRXN1 import _metal_q
    from ZZRXN4 import is_element, state_of
    a0, sa = strip_state(a)
    b0, sb = strip_state(b)
    notes = []
    for fuel, ox in ((a0, b0), (b0, a0)):
        if ox == "O2" and fuel != "O2":
            counts, ch = parse_formula(fuel)
            syms = [c[0] for c in counts]
            if "C" in syms and not [x for x in syms if x not in "CHO"]:
                prods = ["CO2"] + (["H2O"] if "H" in syms else [])
                return {"kind": "combustion", "reactants": [fuel, "O2"],
                        "products": prods,
                        "notes": ["Combustion: C -> CO2, H -> H2O"]}
    for el, comp in ((a0, b0), (b0, a0)):
        if is_element(el) and not is_element(comp):
            counts, ch = parse_formula(el)
            metal = counts[0][0]
            if not is_metal(metal):
                return {"kind": "none", "notes": ["Nonmetal displacement", "not handled"]}
            sp = split_ionic(comp)
            if not sp:
                return {"kind": "none", "notes": ["Compound not ionic"]}
            other = sp["cat"]
            if metal not in ACTIVITY or (other not in ACTIVITY and other != "Hg2"):
                return {"kind": "none", "notes": ["Metal not in series"]}
            if other == "Hg2":
                other = "Hg"
            ia = ACTIVITY.index(metal)
            ib = ACTIVITY.index(other)
            notes.append("Activity: " + metal + (" above " if ia < ib else " below ") + other)
            if ia >= ib:
                return {"kind": "none", "notes": notes + ["No reaction"]}
            q = _metal_q(metal)
            salt, nm, st = ionic_formula(metal + "^" + str(q) + "+", sp["an"] + charge_text(sp["anq"]))
            freed = "H2" if other == "H" else other
            return {"kind": "single", "reactants": [el, comp],
                    "products": [salt, freed], "notes": notes}
    pa = split_ionic(a0)
    pb = split_ionic(b0)
    if not pa or not pb:
        return {"kind": "none", "notes": ["Need two ionic compounds", "or a metal + compound"]}
    cat1, cat2 = pa["cat"], pb["cat"]
    an1, an2 = pa["an"], pb["an"]
    products = []
    gas = False
    for cat, q, an, aq in ((cat1, pa["catq"], an2, pb["anq"]),
                           (cat2, pb["catq"], an1, pa["anq"])):
        if cat == "H" and an == "OH":
            products.append("H2O")
            notes.append("H+ + OH- -> H2O")
            continue
        if cat == "H" and an in ("CO3", "HCO3"):
            products += ["H2O", "CO2"]
            notes.append("H2CO3 -> H2O + CO2(g)")
            gas = True
            continue
        if cat == "H" and an in ("SO3", "HSO3"):
            products += ["H2O", "SO2"]
            notes.append("H2SO3 -> H2O + SO2(g)")
            gas = True
            continue
        if cat == "H" and an == "S":
            products.append("H2S")
            notes.append("H2S(g) forms")
            gas = True
            continue
        if cat == "NH4" and an == "OH":
            products += ["NH3", "H2O"]
            notes.append("NH4OH -> NH3(g) + H2O")
            gas = True
            continue
        f, nm, st = ionic_formula(cat + charge_text(q), an + charge_text(aq))
        if cat == "H" and an in ("Cl", "Br", "I", "NO3", "ClO4", "ClO3"):
            pass
        products.append(f)
    driving = gas or ("H2O" in products)
    for f in products:
        if state_of(f) == "(s)":
            driving = True
            notes.append(f + " precipitates")
    weak = []
    for f in products:
        sp = split_ionic(f)
        if sp and sp["cat"] == "H" and f not in STRONG_ACIDS:
            weak.append(f)
    if weak:
        driving = True
        notes.append("weak acid " + ", ".join(weak) + " forms")
    if not driving:
        return {"kind": "none", "reactants": [a0, b0], "products": products,
                "notes": ["All products aqueous:", "no reaction"]}
    merged = []
    for f in products:
        if f not in merged:
            merged.append(f)
    return {"kind": "double", "reactants": [a0, b0], "products": merged,
            "notes": notes}
