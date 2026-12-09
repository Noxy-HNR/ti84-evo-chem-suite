ELEMENTS = (
    "H|Hydrogen|1.008", "He|Helium|4.0026", "Li|Lithium|6.94",
    "Be|Beryllium|9.0122", "B|Boron|10.81", "C|Carbon|12.011",
    "N|Nitrogen|14.007", "O|Oxygen|15.999", "F|Fluorine|18.998",
    "Ne|Neon|20.18", "Na|Sodium|22.99", "Mg|Magnesium|24.305",
    "Al|Aluminum|26.982", "Si|Silicon|28.085", "P|Phosphorus|30.974",
    "S|Sulfur|32.06", "Cl|Chlorine|35.45", "Ar|Argon|39.948",
    "K|Potassium|39.098", "Ca|Calcium|40.078", "Sc|Scandium|44.956",
    "Ti|Titanium|47.867", "V|Vanadium|50.942", "Cr|Chromium|51.996",
    "Mn|Manganese|54.938", "Fe|Iron|55.845", "Co|Cobalt|58.933",
    "Ni|Nickel|58.693", "Cu|Copper|63.546", "Zn|Zinc|65.38",
    "Ga|Gallium|69.723", "Ge|Germanium|72.63", "As|Arsenic|74.922",
    "Se|Selenium|78.971", "Br|Bromine|79.904", "Kr|Krypton|83.798",
    "Rb|Rubidium|85.468", "Sr|Strontium|87.62", "Y|Yttrium|88.906",
    "Zr|Zirconium|91.224", "Nb|Niobium|92.906", "Mo|Molybdenum|95.95",
    "Tc|Technetium|98.0", "Ru|Ruthenium|101.07", "Rh|Rhodium|102.91",
    "Pd|Palladium|106.42", "Ag|Silver|107.87", "Cd|Cadmium|112.41",
    "In|Indium|114.82", "Sn|Tin|118.71", "Sb|Antimony|121.76",
    "Te|Tellurium|127.6", "I|Iodine|126.9", "Xe|Xenon|131.29",
    "Cs|Cesium|132.91", "Ba|Barium|137.33", "La|Lanthanum|138.91",
    "Ce|Cerium|140.12", "Pr|Praseodymium|140.91", "Nd|Neodymium|144.24",
    "Pm|Promethium|145.0", "Sm|Samarium|150.36", "Eu|Europium|151.96",
    "Gd|Gadolinium|157.25", "Tb|Terbium|158.93", "Dy|Dysprosium|162.5",
    "Ho|Holmium|164.93", "Er|Erbium|167.26", "Tm|Thulium|168.93",
    "Yb|Ytterbium|173.05", "Lu|Lutetium|174.97", "Hf|Hafnium|178.49",
    "Ta|Tantalum|180.95", "W|Tungsten|183.84", "Re|Rhenium|186.21",
    "Os|Osmium|190.23", "Ir|Iridium|192.22", "Pt|Platinum|195.08",
    "Au|Gold|196.97", "Hg|Mercury|200.59", "Tl|Thallium|204.38",
    "Pb|Lead|207.2", "Bi|Bismuth|208.98", "Po|Polonium|209.0",
    "At|Astatine|210.0", "Rn|Radon|222.0", "Fr|Francium|223.0",
    "Ra|Radium|226.0", "Ac|Actinium|227.0", "Th|Thorium|232.04",
    "Pa|Protactinium|231.04", "U|Uranium|238.03", "Np|Neptunium|237.0",
    "Pu|Plutonium|244.0", "Am|Americium|243.0", "Cm|Curium|247.0",
    "Bk|Berkelium|247.0", "Cf|Californium|251.0", "Es|Einsteinium|252.0",
    "Fm|Fermium|257.0", "Md|Mendelevium|258.0", "No|Nobelium|259.0",
    "Lr|Lawrencium|262.0", "Rf|Rutherfordium|267.0", "Db|Dubnium|270.0",
    "Sg|Seaborgium|269.0", "Bh|Bohrium|270.0", "Hs|Hassium|270.0",
    "Mt|Meitnerium|278.0", "Ds|Darmstadtium|281.0", "Rg|Roentgenium|282.0",
    "Cn|Copernicium|285.0", "Nh|Nihonium|286.0", "Fl|Flerovium|289.0",
    "Mc|Moscovium|290.0", "Lv|Livermorium|293.0", "Ts|Tennessine|294.0",
    "Og|Oganesson|294.0",
)
def _rec(z):
    return ELEMENTS[z - 1].split("|")
def name(z):
    return _rec(z)[1]
def _madelung():
    out = []
    for s in range(1, 12):
        for n in range(1, s + 1):
            l = s - n
            if 0 <= l < n:
                out.append((n, l))
    return tuple(out)
ORDER = _madelung()
EXCEPTIONS = {
    24:  {(4, 0): 1, (3, 2): 5},
    29:  {(4, 0): 1, (3, 2): 10},
    41:  {(5, 0): 1, (4, 2): 4},
    42:  {(5, 0): 1, (4, 2): 5},
    44:  {(5, 0): 1, (4, 2): 7},
    45:  {(5, 0): 1, (4, 2): 8},
    46:  {(5, 0): 0, (4, 2): 10},
    47:  {(5, 0): 1, (4, 2): 10},
    57:  {(4, 3): 0, (5, 2): 1},
    58:  {(4, 3): 1, (5, 2): 1},
    64:  {(4, 3): 7, (5, 2): 1},
    78:  {(6, 0): 1, (5, 2): 9},
    79:  {(6, 0): 1, (5, 2): 10},
    89:  {(5, 3): 0, (6, 2): 1},
    90:  {(5, 3): 0, (6, 2): 2},
    91:  {(5, 3): 2, (6, 2): 1},
    92:  {(5, 3): 3, (6, 2): 1},
    93:  {(5, 3): 4, (6, 2): 1},
    96:  {(5, 3): 7, (6, 2): 1},
}
def capacity(l):
    return 4 * l + 2
