"""Rebuild CHEATSHEET.html from the ASTART menus.
Run:  python tools/make_sheet.py ASTART.py tools/sheet_template.html CHEATSHEET.html
"""
import ast, sys, html
src = open(sys.argv[1], encoding="utf-8").read()
tree = ast.parse(src)
vals = {}
for n in tree.body:
    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id in ("TOPICS", "TOOLS"):
        vals[n.targets[0].id] = ast.literal_eval(n.value)
topics, tools = vals["TOPICS"], vals["TOOLS"]
full = ["Measurement &amp; Matter", "Atoms, Ions &amp; Molecules", "Electronic Structure &amp; Bonding",
        "Chemical Reactions", "States of Matter (gases)", "Thermochemistry"]
blocks = []
for i, t in enumerate(topics):
    rows = []
    for line in tools:
        p = line.split("|")
        if p[0] != str(i + 1):
            continue
        item = p[2]
        key = '<span class="prog">%s</span>' % p[1] + ('<span class="item">%s</span>' % item if item != "0" else '<span class="item g">gfx</span>')
        rows.append('<li><span class="q">%s</span><span class="k">%s</span></li>' % (html.escape(p[3]), key))
    blocks.append('<section class="topic t%d"><h2><span class="num">%d</span>%s</h2><ol>%s</ol></section>'
                  % (i + 1, i + 1, full[i], "".join(rows)))
progs = [("ASTART", "Start here: pick a topic or search, it opens the tool"),
         ("MEASURE", "sig figs, sci notation, units, dosage, isotopes"),
         ("MOLAR", "molar mass, % comp, g/mol, valence e-, ox. numbers, naming"),
         ("STOICH", "balance, limiting/% yield, molarity, dilution, density, units"),
         ("EMPIRIC", "empirical, combustion analysis, molecular formula"),
         ("RXN", "products, net ionic, solubility, acids, redox, reaction type"),
         ("QNUM", "quantum numbers, configs, isotopes, trends, photons"),
         ("SHAPE", "Lewis, formal charge, resonance, VSEPR, polarity"),
         ("SIGMAPI", "sigma/pi count and hybridization from a structure"),
         ("BONDS", "bond-energy dH, Born-Haber, bond length/strength"),
         ("GAS", "PV=nRT, molar mass/density, combined, speeds, Graham"),
         ("GASMIX", "gas over water, mole fraction, partial pressure"),
         ("HEAT", "q=mc&Delta;T, metal into water, coffee cup, phase change"),
         ("THERMO", "&Delta;H/&Delta;S/&Delta;G from table, formation, Hess, q from mass"),
         ("PTABLE", "graphical periodic table"), ("RYDBERG", "graphical hydrogen spectrum"),
         ("LEWIS", "graphical Lewis structure drawing")]
plist = "".join('<li><span class="prog">%s</span><span>%s</span></li>' % (a, b) for a, b in progs)
page = open(sys.argv[2], encoding="utf-8").read().replace("{{BLOCKS}}", "".join(blocks)).replace("{{PROGS}}", plist).replace("{{N}}", str(len(tools)))
open(sys.argv[3], "w", encoding="utf-8").write(page)
