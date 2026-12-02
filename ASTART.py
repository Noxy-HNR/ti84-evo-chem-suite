"""ASTART.py -- start here. Pick an ALEKS topic (or type a keyword),
then the question type; ASTART opens the right program at the right
menu item. When that program exits (0), you come back here.

Named with an A so it sits at the top of the file list. Uses only
print() and input(); loads nothing until you open a tool.
"""

import sys
import gc

TOPICS = ("Measurement + units", "Atoms, ions, naming",
          "Electrons + bonding", "Reactions + stoich",
          "Gases", "Thermo + heat")

# topic|program|menu item (0 = graphical, no menu)|label|search words
TOOLS = (
    "1|MEASURE|1|Count sig figs|significant digits",
    "1|MEASURE|2|Sig-fig math|add subtract multiply divide",
    "1|MEASURE|3|Sci notation|scientific decimal power ten",
    "1|STOICH|7|Prefix/unit conv.|si prefix nm pm mL",
    "1|STOICH|7|cal <-> J, C <-> K|calories joules kelvin",
    "1|MEASURE|4|g/cm3, km/h units|compound simplify",
    "1|STOICH|6|Density d=m/V|mass volume",
    "1|MEASURE|5|Dosage by weight|mg/kg patient",
    "2|QNUM|5|p+ n e- of atom|protons neutrons electrons ion isotope",
    "2|MEASURE|6|Isotope avg mass|abundance atomic mass",
    "2|PTABLE|0|Periodic table|element symbol name",
    "2|MOLAR|7|Name a compound|ionic covalent binary",
    "2|MOLAR|7|Name -> formula|covalent prefix",
    "2|MOLAR|7|Ionic or molecular|",
    "2|MOLAR|6|Formula from ions|ionic charge",
    "2|MOLAR|6|Two elements' cmpd|main group predict",
    "2|RXN|4|Ions in a compound|polyatomic dissolution",
    "2|EMPIRIC|3|Empirical/molecular|molecular formula",
    "2|MOLAR|1|Atoms in a formula|count formula unit",
    "3|QNUM|1|Quantum numbers ok?|n l ml ms",
    "3|QNUM|2|Sets for subshell|n l 4s 3d",
    "3|QNUM|3|Max e- for n,l..|electrons quantum",
    "3|QNUM|5|Config, box diagram|electron configuration orbital unpaired",
    "3|QNUM|4|Config -> element|electron configuration",
    "3|QNUM|8|Wavelength/freq/E|photon light frequency spectrum",
    "3|RYDBERG|0|H spectrum, Rydberg|line spectrum hydrogen",
    "3|QNUM|6|EN/size/IE order|electronegativity radius ionization trend",
    "3|QNUM|7|Bond polarity dEN|polar ionic covalent",
    "3|MOLAR|4|Valence e- count|lewis electrons",
    "3|SHAPE|1|Lewis FC shape hyb|vsepr formal charge geometry angle octet",
    "3|SHAPE|2|Resonance forms|lewis formal charge expanded",
    "3|SHAPE|3|Which is polar|polarity dipole",
    "3|LEWIS|0|Draw Lewis struct.|picture",
    "3|SIGMAPI|1|sigma/pi, C hybrid|organic condensed hybridization",
    "3|BONDS|3|Bond length/energy|order strength",
    "4|STOICH|1|Balance equation|coefficients",
    "4|STOICH|2|Check if balanced|coefficients",
    "4|RXN|1|Predict products|double single replacement gas neutralization",
    "4|RXN|1|Combustion products|burn o2",
    "4|RXN|2|Net ionic equation|spectator total ionic",
    "4|RXN|3|Precipitate?|mix solutions ppt",
    "4|RXN|4|Soluble? dissolve|solubility rules",
    "4|RXN|6|Acid strong/weak|protic",
    "4|MOLAR|5|Oxidation numbers|oxidation state",
    "4|RXN|7|Redox + agents|oxidized reduced oxidizing reducing",
    "4|RXN|8|Reaction type|precipitation acid base combustion",
    "4|MOLAR|1|Molar mass|molecular weight",
    "4|MOLAR|2|% composition|percent mass",
    "4|MOLAR|3|grams <-> moles|mol",
    "4|STOICH|3|Limiting, % yield|theoretical actual",
    "4|STOICH|8|Mol A -> B, soln|reactant solution volume",
    "4|STOICH|4|Molarity, any var|concentration solute mass volume",
    "4|STOICH|4|Ion molarity|ion concentration",
    "4|STOICH|5|Dilution M1V1|",
    "4|EMPIRIC|1|Empirical formula|percent grams",
    "4|EMPIRIC|2|Combustion analys.|co2 h2o",
    "5|GAS|1|PV = nRT|ideal gas law",
    "5|GAS|2|Gas molar mass|",
    "5|GAS|3|Gas density|",
    "5|GAS|4|Combined gas law|boyle charles",
    "5|STOICH|8|Gas reactant/prod.|stoichiometry volume",
    "5|GASMIX|1|Gas over water|vapor pressure collected",
    "5|GASMIX|2|Mole fraction, Pi|partial pressure sketch",
    "5|GASMIX|3|Partial P -> total|dalton",
    "5|STOICH|7|atm torr kPa|pressure convert",
    "5|GAS|5|Speeds vmp avg rms|maxwell boltzmann",
    "5|GAS|6|Speed distribution|maxwell graph peak",
    "5|GAS|9|v_rms <-> T or M|rms kinetic energy",
    "5|GAS|8|Graham effusion|diffusion rate",
    "6|HEAT|1|q = m c dT|heat specific",
    "6|HEAT|1|Specific heat c|capacity",
    "6|HEAT|2|Metal into water|calorimetry transfer final temperature",
    "6|HEAT|3|Coffee-cup dH|calorimetry solution",
    "6|HEAT|4|Phase change q|melt boil fusion vaporization",
    "6|THERMO|7|q from dH + mass|heat of reaction grams",
    "6|THERMO|1|dH from dHf table|formation enthalpy",
    "6|THERMO|4|dH from given dHf|formation enthalpy",
    "6|THERMO|5|Formation reaction|standard",
    "6|THERMO|6|Hess's law|hess steps",
    "6|BONDS|1|dH bond energies|bond enthalpy",
    "6|BONDS|2|Born-Haber|lattice energy",
    "6|THERMO|1|dS dG spontaneous|entropy gibbs free energy",
    "6|THERMO|2|dG at T, K|equilibrium constant",
    "6|STOICH|7|cal <-> J|calories joules",
)

_n = [0]


def show(text):
    if _n[0] >= 9:
        input("  ...ENTER")
        _n[0] = 0
    print(text)
    _n[0] += 1


def ask(prompt):
    _n[0] = 0
    return input(prompt).strip()


def row(i, t):
    parts = t.split("|")
    num = str(i)
    if len(num) < 2:
        num = " " + num
    code = parts[1] + (parts[2] if parts[2] != "0" else "")
    label = parts[3]
    while len(label) < 19:
        label = label + " "
    return num + " " + label + " " + code


def launch(t):
    parts = t.split("|")
    name = parts[1]
    item = int(parts[2])
    before = list(sys.modules.keys())
    show("Opening " + name + (" item " + str(item) if item else ""))
    show("(0 in its menu = back here)")
    try:
        if item:
            import ZZUI
            ZZUI.JUMP[0] = item
        __import__(name)
    except ImportError as e:
        show("Missing file: " + str(e)[:18])
        show("Send " + name + ".py + its ZZ")
        ask("  ...ENTER")
    except Exception as e:
        show("Error: " + type(e).__name__)
        ask("  ...ENTER")
    for k in list(sys.modules.keys()):
        if k not in before:
            del sys.modules[k]
    gc.collect()


def pick(items, title):
    if not items:
        show("Nothing matches.")
        ask("  ...ENTER")
        return
    while True:
        _n[0] = 0
        show("-- " + title)
        for i in range(len(items)):
            show(row(i + 1, items[i]))
        show(" 0 Back")
        s = ask("Open #? ")
        if s in ("0", "q", "Q", ""):
            return
        if s.isdigit() and 1 <= int(s) <= len(items):
            launch(items[int(s) - 1])


def search():
    w = ask("Keyword? ").lower()
    if not w:
        return
    hits = []
    for t in TOOLS:
        parts = t.split("|")
        if w in (parts[3] + " " + parts[4] + " " + parts[1]).lower():
            hits.append(t)
    pick(hits, "matches: " + w)


def main():
    while True:
        _n[0] = 0
        show("-- START: pick a topic -------")
        for i in range(len(TOPICS)):
            show(str(i + 1) + " " + TOPICS[i])
        show("7 Search a keyword")
        show("0 Exit")
        s = ask("Choice? ")
        if s in ("0", "q", "Q"):
            return
        if s == "7":
            search()
        elif s.isdigit() and 1 <= int(s) <= len(TOPICS):
            k = s
            pick([t for t in TOOLS if t[:2] == k + "|"], TOPICS[int(s) - 1])


main()
