_ACETATE = ('C2H3O2', 'CH3COO', 'CH3CO2')
_G1 = ('Li', 'Na', 'K', 'Rb', 'Cs', 'NH4')
def _rule(cat, an, catq):
    if cat in _G1:
        return True, "Group 1/NH4+ always soluble"
    if cat == "H":
        return True, "acid (aqueous)"
    if an == "NO3" or an in _ACETATE or an in ("ClO3", "ClO4"):
        return True, an + " always soluble"
    if an in ("Cl", "Br"):
        if cat in ("Ag", "Hg2", "Pb"):
            return False, an + "- of Ag/Hg2/Pb insoluble"
        return True, an + "- soluble (not Ag,Hg2,Pb)"
    if an == "I":
        if cat in ("Ag", "Hg2", "Pb") or (cat == "Cu" and catq == 1):
            return False, "I- of Ag/Cu+/Hg2/Pb insoluble"
        return True, "I- soluble (not Ag,Cu+,Hg2,Pb)"
    if an == "SO4":
        if cat in ("Ag", "Ca", "Hg2", "Pb", "Sr", "Ba"):
            return False, "SO4 of Ag/Ca/Hg2/Pb/Sr/Ba insol."
        return True, "sulfates soluble"
    if an == "CO3":
        return False, "carbonates insoluble"
    if an == "CrO4":
        if cat in ("Ca", "Mg"):
            return True, "CrO4 of Ca/Mg soluble"
        return False, "chromates insoluble"
    if an == "F":
        if cat in ("Ag", "Sn", "Sr", "Zn"):
            return True, "F- of Ag/Sn/Sr/Zn soluble"
        return False, "fluorides insoluble"
    if an == "OH":
        if cat in ("Ba", "Ca", "Sr"):
            return True, "OH- of Ba/Ca/Sr soluble"
        return False, "hydroxides insoluble"
    if an == "PO4":
        return False, "phosphates insoluble"
    if an == "S":
        if cat == "Sr":
            return True, "SrS soluble"
        return False, "sulfides insoluble"
    if an == "HCO3":
        return True, "not on rules sheet: soluble"
    if an in ("SO3", "C2O4", "O", "SiO3", "AsO4"):
        return False, "not on rules sheet: insol."
    return True, "no rule; assumed soluble"
STRONG_ACIDS = ("HCl", "HBr", "HI", "HNO3", "HClO4", "HClO3", "H2SO4")
def is_element(f):
    from ZZELE1 import strip_state
    from ZZELE2 import parse_formula
    s, st = strip_state(f)
    counts, ch = parse_formula(s)
    return len(counts) == 1 and ch == 0
def state_of(formula):
    from ZZELE1 import strip_state
    from ZZION3 import split_ionic
    from ZZRXN3 import solubility
    s, st = strip_state(formula)
    if st:
        return st
    if s in ("H2O",):
        return "(l)"
    if s in ("CO2", "SO2", "H2S", "NH3", "H2", "O2", "N2", "Cl2", "F2"):
        return "(g)"
    if s == "Br2" or s == "Hg":
        return "(l)"
    if is_element(s):
        return "(s)"
    sp = split_ionic(s)
    if sp:
        if sp["cat"] == "H":
            return "(aq)"
        ok, why = solubility(sp["cat"], sp["an"], sp["catq"])
        return "(aq)" if ok else "(s)"
    return "(aq)"
ACTIVITY = ("Li", "K", "Ba", "Ca", "Na", "Mg", "Al", "Mn", "Zn", "Cr",
            "Fe", "Cd", "Co", "Ni", "Sn", "Pb", "H", "Cu", "Ag", "Pd",
            "Au")
def precipitates(formulas):
    from ZZELE1 import strip_state
    from ZZELE3 import charge_text
    from ZZION3 import split_ionic
    from ZZION5 import ionic_formula
    from ZZRXN3 import solubility
    cats = []
    ans = []
    for f in formulas:
        sp = split_ionic(strip_state(f)[0])
        if not sp:
            raise ValueError("Not ionic: " + f)
        c = (sp["cat"], sp["catq"])
        a = (sp["an"], sp["anq"])
        if c not in cats:
            cats.append(c)
        if a not in ans:
            ans.append(a)
    out = []
    for c, cq in cats:
        for a, aq in ans:
            if c == "H":
                continue
            ok, why = solubility(c, a, cq)
            if not ok:
                f, nm, st = ionic_formula(c + charge_text(cq), a + charge_text(aq))
                out.append((f, why))
    return out, cats, ans
