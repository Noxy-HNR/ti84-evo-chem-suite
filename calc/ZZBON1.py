MOLECULES = (
    "H2|H-H", "O2|O=O", "N2|N#N", "F2|F-F", "Cl2|Cl-Cl",
    "Br2|Br-Br", "I2|I-I", "HF|H-F", "HCl|H-Cl", "HBr|H-Br",
    "HI|H-I", "H2O|O-H:2", "H2O2|O-H:2 O-O", "CO2|C=O(CO2):2",
    "CO|C#O", "CH4|C-H:4", "C2H6|C-C C-H:6", "C2H4|C=C C-H:4",
    "C2H2|C#C C-H:2", "C3H8|C-C:2 C-H:8", "C4H10|C-C:3 C-H:10",
    "C3H6|C=C C-C C-H:6", "C8H18|C-C:7 C-H:18",
    "CH3OH|C-H:3 C-O O-H", "C2H5OH|C-C C-H:5 C-O O-H",
    "NH3|N-H:3", "N2H4|N-N N-H:4", "HCN|C-H C#N",
    "CH2O|C-H:2 C=O", "CH3Cl|C-H:3 C-Cl", "CH2Cl2|C-H:2 C-Cl:2",
    "CHCl3|C-H C-Cl:3", "CCl4|C-Cl:4", "CF4|C-F:4", "H2S|S-H:2",
    "ClF|Cl-F", "BrCl|Br-Cl", "ICl|I-Cl", "NF3|N-F:3",
    "NCl3|N-Cl:3", "OF2|O-F:2",
)
def parse_bond_list(text):
    from ZZBON2 import bond_key
    out = []
    for tok in text.replace(",", " ").split():
        n = 1
        if ":" in tok:
            tok, c = tok.split(":", 1)
            n = int(c)
        key = bond_key(tok)
        found = False
        for item in out:
            if item[0] == key:
                item[1] += n
                found = True
        if not found:
            out.append([key, n])
    return out
def molecule_bonds(formula):
    from ZZELE2 import counts_of
    f = formula.strip()
    for row in MOLECULES:
        k, b = row.split("|")
        if k == f:
            return parse_bond_list(b)
    try:
        want = sorted([(s, n) for s, n in counts_of(f)])
    except ValueError:
        return None
    hits = []
    for row in MOLECULES:
        k, b = row.split("|")
        if sorted([(s, n) for s, n in counts_of(k)]) == want:
            hits.append(b)
    if len(hits) == 1:
        return parse_bond_list(hits[0])
    return None
def needed_bonds(species):
    keys = []
    for c, f, bl in species:
        for k, n in bl:
            if k not in keys:
                keys.append(k)
    return keys
def bond_enthalpy(left, right, energies):
    from ZZNUM1 import add, exact, neg
    from ZZNUM2 import fdp, times
    steps = []
    totals = []
    for side, label in ((left, "Broken"), (right, "Formed")):
        terms = []
        for c, f, bl in side:
            for k, n in bl:
                e = energies[k]
                terms.append(times(e, c * n))
                steps.append(" " + str(c * n) + " " + k + " x " + fdp(e.v, e.dp) + " = " + fdp(e.v * c * n, e.dp))
        tot = add(*terms) if terms else exact(0)
        totals.append(tot)
        steps.insert(len(steps) - len(terms), label + ":")
        steps.append(" sum = " + fdp(tot.v, tot.dp))
    dh = add(totals[0], neg(totals[1]))
    steps.append("dH = broken - formed")
    steps.append("   = " + fdp(dh.v, dh.dp) + " kJ")
    return dh, steps
_ORDER_SYM = ("", "-", "=", "#")
_RANK = ("C", "Si", "B", "N", "P", "O", "S", "Se", "H", "F", "Cl",
         "Br", "I")
BOND_TABLE = (
    "H-H|436", "H-F|570", "H-Cl|431", "H-Br|366", "H-I|298",
    "H-C|413", "H-O|463", "H-N|391", "H-P|326", "H-S|354",
    "O-F|190", "O-Cl|267", "O-Br|238", "O-I|234", "O-C|358",
    "O=C|745", "O=C(CO2)|799", "O#C|1077", "O-O|146", "O=O|498",
    "O-N|201", "O=N|607", "O=S|523",
    "F-F|159", "F-Cl|261", "F-Br|280", "F-I|272", "Cl-Cl|243",
    "Cl-Br|219", "Cl-I|211", "Br-Br|194", "Br-I|179", "I-I|152",
    "C-F|485", "C-Cl|328", "C-Br|276", "C-I|253", "C-C|348",
    "C=C|614", "C#C|839", "C-N|293", "C=N|615", "C#N|891",
    "C-P|263", "C-S|259", "C=S|477", "C-Si|447",
    "N#O|1020", "N-N|163", "N=N|418", "N#N|945", "N-P|209",
    "N-F|272", "N-Cl|200", "N-Br|243",
    "S-F|327", "S-Cl|253", "S-Br|218", "S-I|170", "S-S|266",
    "S=S|418",
)
def _rank(sym):
    for i in range(len(_RANK)):
        if _RANK[i] == sym:
            return i
    return 99
