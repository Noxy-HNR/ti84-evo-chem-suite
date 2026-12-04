"""ZZMENU.py -- the ASTART menus: topics, groups and the tool each
choice opens. Data only; ASTART unloads it while a tool runs.

Each choice: program|menu item (0 = graphical, no menu)|label|search words
Never run this file by itself.
"""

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
