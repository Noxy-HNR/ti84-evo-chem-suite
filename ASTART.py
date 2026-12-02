"""ASTART.py -- start here. Pick a topic, then (for big topics) a
group, then the kind of question. ASTART opens the right program at the
right step; when you finish that one problem you come back here.

Every list fits one screen (7 choices at most). Option 7 on the first
screen searches by a word such as redox, dilution or Hess.

Named with an A so it sits at the top of the file list. Uses only
print() and input(); loads nothing until you open a tool.
"""

import sys
import gc

# Each choice: program|menu item (0 = graphical, no menu)|label|search words
TOPICS = (
    ("Measurement + units", (
        ("", (
            "MEASURE|1|Count sig figs|significant digits",
            "MEASURE|2|Math with sig figs|add subtract multiply divide calculator",
            "MEASURE|3|Sci notation <-> decimal|scientific power of ten exponent",
            "STOICH|7|Convert units, prefixes|si prefix nm pm mL cal joule kelvin celsius atm torr kpa mmhg",
            "MEASURE|4|Units like g/cm3, km/h|compound simplify density speed",
            "STOICH|6|Density  d = m/V|mass volume",
            "MEASURE|5|Dosage by body weight|mg/kg patient medicine dose lb",
        )),
    )),
    ("Atoms, ions, naming", (
        ("", (
            "QNUM|5|Protons, neutrons, e-|electrons isotope ion atom mass number",
            "MEASURE|6|Isotope average mass|abundance atomic mass percent",
            "MOLAR|7|Name <-> formula|naming ionic covalent molecular binary prefix",
            "MOLAR|6|Formula from ions|ionic charge two elements compound predict",
            "RXN|4|Ions a compound makes|polyatomic dissolve dissolution ions",
            "EMPIRIC|3|Molecular from empirical|molecular formula",
            "PTABLE|0|Periodic table (picture)|element symbol name group",
        )),
    )),
    ("Electrons + bonding", (
        ("Electrons + light", (
            "QNUM|1|Are n l ml ms allowed?|quantum numbers",
            "QNUM|2|All sets for a subshell|quantum numbers 4s 3d",
            "QNUM|3|Max e- for given n, l|quantum numbers electrons",
            "QNUM|5|Config + box diagram|electron configuration orbital unpaired paramagnetic",
            "QNUM|4|Config -> which element|electron configuration",
            "QNUM|8|Wavelength, freq, energy|photon light frequency spectrum nm hz",
            "RYDBERG|0|Hydrogen lines (Rydberg)|line spectrum hydrogen emission",
        )),
        ("Trends + polarity", (
            "QNUM|6|Order EN, size, or IE|electronegativity radius ionization trend periodic",
            "QNUM|7|Bond polarity (dEN)|polar ionic covalent bond",
        )),
        ("Lewis + shapes", (
            "MOLAR|4|Count valence electrons|lewis",
            "SHAPE|1|Lewis, FC, shape, hybrid|vsepr formal charge geometry angle octet hybridization",
            "SHAPE|2|Resonance + other forms|lewis formal charge expanded octet",
            "SHAPE|3|Which molecule is polar|polarity dipole",
            "SIGMAPI|1|Sigma/pi + C hybrid|organic condensed hybridization",
            "BONDS|3|Bond length / strength|order energy",
            "LEWIS|0|Draw Lewis (picture)|structure",
        )),
    )),
    ("Reactions + stoich", (
        ("Equations + products", (
            "STOICH|1|Balance an equation|coefficients",
            "STOICH|2|Is it balanced?|coefficients check",
            "RXN|1|Predict products|double single replacement combustion neutralization gas",
            "RXN|2|Net ionic equation|spectator total ionic",
            "RXN|3|Precipitate when mixed?|mix solutions ppt",
            "RXN|4|Soluble or not?|solubility rules dissolve",
            "RXN|8|Type of reaction|precipitation acid base combustion redox",
        )),
        ("Acids + redox", (
            "RXN|6|Acid: strong? protic?|monoprotic diprotic weak",
            "MOLAR|5|Oxidation numbers|oxidation state",
            "RXN|7|Redox: what's oxidized|reduced oxidizing reducing agent",
        )),
        ("Moles + yield", (
            "MOLAR|1|Molar mass|molecular weight atoms formula unit",
            "MOLAR|2|Percent composition|mass percent",
            "MOLAR|3|Grams <-> moles|mol particles",
            "STOICH|3|Limiting reactant, yield|theoretical actual percent",
            "STOICH|8|Amount of A -> B|mole ratio reactant product",
            "EMPIRIC|1|Empirical formula|percent grams",
            "EMPIRIC|2|Combustion analysis|co2 h2o",
        )),
        ("Solutions", (
            "STOICH|4|Molarity (any variable)|concentration solute mass volume ion",
            "STOICH|8|Reactant in solution|volume ml molarity titration",
            "STOICH|5|Dilution M1V1 = M2V2|dilute",
        )),
    )),
    ("Gases", (
        ("Gas laws", (
            "GAS|1|PV = nRT (any variable)|ideal gas law",
            "GAS|2|Molar mass of a gas|",
            "GAS|3|Density of a gas|",
            "GAS|4|Combined gas law|boyle charles",
            "STOICH|8|Gas made or used|stoichiometry volume reactant product",
            "STOICH|7|atm, torr, kPa convert|pressure units mmhg",
        )),
        ("Mixtures + speeds", (
            "GASMIX|1|Gas collected over water|vapor pressure",
            "GASMIX|2|Mole fraction, partial P|partial pressure sketch dalton",
            "GASMIX|3|Partial P -> total P|dalton",
            "GAS|5|Speeds: most prob/avg/rms|maxwell boltzmann",
            "GAS|6|Speed distribution graph|maxwell peak fraction",
            "GAS|9|rms speed <-> T or M|kinetic energy",
            "GAS|8|Graham's law (effusion)|diffusion rate",
        )),
    )),
    ("Thermo + heat", (
        ("Heat + calorimetry", (
            "HEAT|1|q = m c dT|heat specific heat capacity",
            "HEAT|2|Hot metal into water|calorimetry transfer final temperature",
            "HEAT|3|Coffee-cup dH|calorimetry solution",
            "HEAT|4|Melting / boiling heat|phase change fusion vaporization",
            "HEAT|5|Specific heat table|lookup",
            "STOICH|7|Calories <-> joules|cal j kj units",
        )),
        ("Enthalpy (dH)", (
            "THERMO|7|Heat from dH + grams|heat of reaction mass",
            "THERMO|1|dH from the table|formation enthalpy dhf",
            "THERMO|4|dH from given dHf|formation enthalpy",
            "THERMO|5|Formation reaction|standard",
            "THERMO|6|Hess's law|hess steps",
            "BONDS|1|dH from bond energies|bond enthalpy",
            "BONDS|2|Born-Haber (lattice)|lattice energy",
        )),
        ("Entropy + free energy", (
            "THERMO|1|dS, dG, spontaneous?|entropy gibbs free energy",
            "THERMO|2|dG at a temperature, K|equilibrium constant",
            "THERMO|3|Look up dHf dGf S|table",
        )),
    )),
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


def head(title):
    t = "-- " + title + " "
    while len(t) < 32:
        t = t + "-"
    show(t[:32])


def launch(entry):
    parts = entry.split("|")
    name = parts[0]
    item = int(parts[1])
    before = list(sys.modules.keys())
    try:
        if item:
            import ZZUI
            ZZUI.JUMP[0] = item
            ZZUI.ONCE[0] = True
        __import__(name)
    except ImportError as e:
        show("Can't open " + name + ".")
        show("Send " + name + ".py and its")
        show("ZZ files, or run " + name)
        show("yourself: item " + str(item))
        ask("  ...ENTER")
    except Exception as e:
        show("Error: " + type(e).__name__)
        ask("  ...ENTER")
    z = sys.modules.get("ZZUI")
    if z:
        z.JUMP[0] = 0
        z.ONCE[0] = False
    for k in list(sys.modules.keys()):
        if k not in before:
            del sys.modules[k]
    gc.collect()


def choose(title, labels):
    """One screen: up to 7 labels. Returns 1.. or 0 for back."""
    while True:
        _n[0] = 0
        head(title)
        for i in range(len(labels)):
            show(str(i + 1) + " " + labels[i])
        show("0 Back")
        s = ask("Pick #? ")
        if s in ("0", "q", "Q", ""):
            return 0
        if s.isdigit() and 1 <= int(s) <= len(labels):
            return int(s)


def entries(title, items):
    """Pick from a list of entries. Long lists come in pages of 6
    with 8 = more, so every page fits one screen."""
    size = 7 if len(items) <= 7 else 6
    page = 0
    while True:
        chunk = items[page * size:page * size + size]
        labels = [e.split("|")[2] for e in chunk]
        more = len(items) > page * size + size
        _n[0] = 0
        head(title)
        for i in range(len(labels)):
            show(str(i + 1) + " " + labels[i])
        if more:
            show("8 More...")
        show("0 Back")
        s = ask("Pick #? ")
        if s in ("0", "q", "Q", ""):
            if page:
                page -= 1
                continue
            return
        if s == "8" and more:
            page += 1
        elif s.isdigit() and 1 <= int(s) <= len(labels):
            launch(chunk[int(s) - 1])


def topic(t):
    name, groups = t
    if len(groups) == 1:
        entries(name, groups[0][1])
        return
    while True:
        g = choose(name, [gr[0] for gr in groups])
        if not g:
            return
        entries(groups[g - 1][0], groups[g - 1][1])


def search():
    w = ask("Word? ").lower()
    if not w:
        return
    first = []
    rest = []
    for name, groups in TOPICS:
        for gname, items in groups:
            for e in items:
                p = e.split("|")
                if e in first or e in rest:
                    continue
                if w in p[2].lower():
                    first.append(e)      # word is in the name: list first
                elif w in (p[3] + " " + p[0]).lower():
                    rest.append(e)
    hits = first + rest
    if not hits:
        show("Nothing for '" + w + "'.")
        show("Try a shorter word.")
        ask("  ...ENTER")
        return
    entries("Found: " + w, hits)


def main():
    while True:
        _n[0] = 0
        head("CHEM: pick a topic")
        for i in range(len(TOPICS)):
            show(str(i + 1) + " " + TOPICS[i][0])
        show("7 Search by a word")
        show("0 Exit")
        s = ask("Choice? ")
        if s in ("0", "q", "Q"):
            return
        if s == "7":
            search()
        elif s.isdigit() and 1 <= int(s) <= len(TOPICS):
            topic(TOPICS[int(s) - 1])


main()
