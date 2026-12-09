SHAPES = (
    ((1, 0), "linear", "180"), ((1, 1), "linear", "180"),
    ((1, 2), "linear", "180"), ((1, 3), "linear", "180"),
    ((2, 0), "linear", "180"), ((3, 0), "trigonal planar", "120"),
    ((2, 1), "bent", "<120"), ((4, 0), "tetrahedral", "109.5"),
    ((3, 1), "trigonal pyramidal", "<109.5"), ((2, 2), "bent", "<109.5"),
    ((5, 0), "trigonal bipyramidal", "90,120"), ((4, 1), "seesaw", "<90,<120"),
    ((3, 2), "T-shaped", "<90"), ((2, 3), "linear", "180"),
    ((6, 0), "octahedral", "90"), ((5, 1), "square pyramidal", "<90"),
    ((4, 2), "square planar", "90"),
)
EGEOM = ("", "", "linear", "trigonal planar", "tetrahedral",
         "trigonal bipyramidal", "octahedral")
HYB = ("", "s", "sp", "sp2", "sp3", "sp3d", "sp3d2")
SYMMETRIC = ((2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (2, 3), (4, 2))
def form_lines(res, form):
    from ZZATO1 import _bond_char
    from ZZNUM2 import signed
    c = res["center"]
    lines = [c + " (center) FC " + signed(form["fcs"][0]) + ", " + str(form["clone"]) + " lone e-"]
    for k in range(len(res["ligands"])):
        lig = res["ligands"][k]
        lines.append(" " + _bond_char(form["bonds"][k]) + lig + "  FC " + signed(form["fcs"][k + 1]) +
                     ", " + str(form["tlone"][k] // 2) + " LP")
    return lines
def resonance(res, form):
    key = sorted([(res["ligands"][k], form["bonds"][k]) for k in range(len(res["ligands"]))])
    out = []
    for f in res["all"]:
        if f["abs"] == form["abs"] and abs(f["en"] - form["en"]) < 1e-9 and f["shell"] == form["shell"]:
            k2 = sorted([(res["ligands"][k], f["bonds"][k]) for k in range(len(res["ligands"]))])
            if k2 == key and f["bonds"] not in [x["bonds"] for x in out]:
                out.append(f)
    return out
def vsepr(res, form):
    from ZZELE3 import en_of
    bonded = len(res["ligands"])
    lone_regions = (form["clone"] + 1) // 2
    steric = bonded + lone_regions
    shape = "?"
    angle = "?"
    for key, nm, ang in SHAPES:
        if key == (bonded, lone_regions):
            shape, angle = nm, ang
    if bonded == 1:
        steric_txt = "diatomic"
    else:
        steric_txt = str(steric) + " regions"
    eg = EGEOM[steric] if steric < len(EGEOM) else "?"
    hyb = HYB[steric] if steric < len(HYB) else "?"
    if bonded == 1:
        eg = "-"
        hyb = "-"
    same = len(set(res["ligands"])) == 1
    sym = (bonded, lone_regions) in SYMMETRIC
    dens = [abs(en_of(res["center"]) - (en_of(l) or en_of(res["center"]))) for l in res["ligands"]]
    maxd = max(dens) if dens else 0
    if bonded == 1:
        polar = res["center"] != res["ligands"][0]
    elif sym and same:
        polar = False
    elif maxd == 0 and same:
        polar = lone_regions > 0 and not sym
    else:
        polar = True
    if res["odd"] and bonded >= 2 and (bonded, lone_regions) == (2, 0):
        polar = True
    return {"steric": steric, "lone": lone_regions, "egeom": eg,
            "shape": shape, "angle": angle, "hyb": hyb, "polar": polar,
            "maxden": maxd, "axe": "AX" + str(bonded) + ("E" + str(lone_regions) if lone_regions else "")}
