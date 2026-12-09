_IONS = (
    "NH4|1|ammonium", "H3O|1|hydronium", "Hg2|2|mercury(I)",
    "NO3|-1|nitrate", "NO2|-1|nitrite", "SO4|-2|sulfate",
    "SO3|-2|sulfite", "HSO4|-1|hydrogen sulfate",
    "HSO3|-1|hydrogen sulfite", "PO4|-3|phosphate",
    "HPO4|-2|hydrogen phosphate", "H2PO4|-1|dihydrogen phosphate",
    "CO3|-2|carbonate", "HCO3|-1|bicarbonate", "OH|-1|hydroxide",
    "CN|-1|cyanide", "SCN|-1|thiocyanate", "ClO4|-1|perchlorate",
    "ClO3|-1|chlorate", "ClO2|-1|chlorite", "ClO|-1|hypochlorite",
    "BrO3|-1|bromate", "BrO|-1|hypobromite", "IO3|-1|iodate",
    "IO4|-1|periodate", "MnO4|-1|permanganate",
    "CrO4|-2|chromate", "Cr2O7|-2|dichromate",
    "C2H3O2|-1|acetate", "CH3COO|-1|acetate", "CH3CO2|-1|acetate",
    "C2O4|-2|oxalate", "O2|-2|peroxide", "S2O3|-2|thiosulfate",
    "SiO3|-2|silicate", "AsO4|-3|arsenate", "N3|-1|azide",
)
_MONO_ANION = (
    ("H", -1, "hydride"), ("F", -1, "fluoride"), ("Cl", -1, "chloride"),
    ("Br", -1, "bromide"), ("I", -1, "iodide"), ("O", -2, "oxide"),
    ("S", -2, "sulfide"), ("Se", -2, "selenide"), ("N", -3, "nitride"),
    ("P", -3, "phosphide"),
)
_METALS = (
    ("Li", "lithium", (1,)), ("Na", "sodium", (1,)),
    ("K", "potassium", (1,)), ("Rb", "rubidium", (1,)),
    ("Cs", "cesium", (1,)), ("Be", "beryllium", (2,)),
    ("Mg", "magnesium", (2,)), ("Ca", "calcium", (2,)),
    ("Sr", "strontium", (2,)), ("Ba", "barium", (2,)),
    ("Al", "aluminum", (3,)), ("Ga", "gallium", (3,)),
    ("Zn", "zinc", (2,)), ("Cd", "cadmium", (2,)),
    ("Ag", "silver", (1,)), ("Sc", "scandium", (3,)),
    ("Ti", "titanium", (4, 3, 2)), ("V", "vanadium", (3, 2, 4, 5)),
    ("Cr", "chromium", (3, 2, 6)), ("Mn", "manganese", (2, 3, 4, 7)),
    ("Fe", "iron", (3, 2)), ("Co", "cobalt", (2, 3)),
    ("Ni", "nickel", (2, 3)), ("Cu", "copper", (2, 1)),
    ("Sn", "tin", (2, 4)), ("Pb", "lead", (2, 4)),
    ("Hg", "mercury", (2, 1)), ("Au", "gold", (3, 1)),
    ("Pt", "platinum", (2, 4)), ("Bi", "bismuth", (3, 5)),
    ("H", "hydrogen", (1,)),
)
_ROMAN = ("", "I", "II", "III", "IV", "V", "VI", "VII", "VIII")
def ion_lookup(base):
    for row in _IONS:
        f, q, nm = row.split("|")
        if f == base:
            return int(q), nm
    return None
def _name_to_ion(word):
    w = word.strip().lower()
    for row in _IONS:
        f, q, nm = row.split("|")
        if nm == w:
            return f, int(q)
    for sym, q, nm in _MONO_ANION:
        if nm == w:
            return sym, q
    for sym, nm, qs in _METALS:
        if w == nm and len(qs) == 1:
            return sym, qs[0]
        if w[:len(nm) + 1] == nm + "(" and w[-1:] == ")":
            roman = w[len(nm) + 1:-1].upper()
            for k in range(1, len(_ROMAN)):
                if _ROMAN[k] == roman:
                    return sym, k
    return None
def _single_element(base):
    from ZZELE1 import zof
    if len(base) == 1 and base.isupper():
        return zof(base) > 0
    if len(base) == 2 and base[0].isupper() and base[1].islower():
        return zof(base) > 0
    return False
