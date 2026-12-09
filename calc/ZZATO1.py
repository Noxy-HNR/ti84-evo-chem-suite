def _max_shell(sym):
    from ZZELE1 import zof
    from ZZELE2 import group_z, period_z
    if period_z(zof(sym)) >= 3 and group_z(zof(sym)) >= 13:
        return 14 if sym in ("Xe", "I", "Kr") else 12
    return 8
def _min_shell(sym):
    if sym in ("B", "Al"):
        return 6
    if sym == "Be":
        return 4
    return 8
def lewis_options(formula_text):
    from ZZELE2 import parse_formula, valence_of
    from ZZELE3 import en_of
    counts, charge = parse_formula(formula_text)
    atoms = []
    for sym, n in counts:
        for unused in range(n):
            atoms.append(sym)
    if len(atoms) < 2:
        raise ValueError("Need at least 2 atoms")
    if len(atoms) > 7:
        raise ValueError("Max 7 atoms (one center)")
    cands = [s for s in atoms if s != "H"]
    if not cands:
        if atoms == ["H", "H"]:
            cands = ["H"]
        else:
            raise ValueError("H cannot be central")
    center = cands[0]
    for s in cands:
        if en_of(s) and (not en_of(center) or en_of(s) < en_of(center)):
            center = s
    ccount = atoms.count(center)
    if ccount > 1 and len(atoms) > 3 and len(set(atoms)) > 1:
        raise ValueError("2+ central atoms: use SIGMAPI")
    ligands = list(atoms)
    ligands.remove(center)
    electrons = sum([valence_of(s) for s in atoms]) - charge
    if electrons <= 0:
        raise ValueError("No electrons left")
    vc = valence_of(center)
    cmax = _max_shell(center)
    forms = []
    nl = len(ligands)
    orders = [1] * nl
    def walk(i):
        if i == nl:
            _try(list(orders))
            return
        top = 1 if ligands[i] == "H" or center == "H" else 3
        for o in range(1, top + 1):
            orders[i] = o
            walk(i + 1)
    def _try(bo):
        tl = []
        for k in range(nl):
            if ligands[k] == "H":
                tl.append(0)
            else:
                tl.append(8 - 2 * bo[k])
        cl = electrons - 2 * sum(bo) - sum(tl)
        if cl < 0:
            return
        shell = 2 * sum(bo) + cl
        if shell > cmax:
            return
        fcs = [vc - cl - sum(bo)]
        for k in range(nl):
            fcs.append(valence_of(ligands[k]) - tl[k] - bo[k])
        if center == "H" and shell > 2:
            return
        absum = sum([abs(f) for f in fcs])
        en_score = 0.0
        syms = [center] + ligands
        for k in range(len(fcs)):
            en_score += fcs[k] * (en_of(syms[k]) or 2.0)
        forms.append({"bonds": bo, "tlone": tl, "clone": cl,
                      "fcs": fcs, "shell": shell, "abs": absum,
                      "en": en_score})
    walk(0)
    if not forms:
        raise ValueError("No valid Lewis structure")
    odd = electrons % 2 == 1
    need = _min_shell(center) - (1 if odd else 0)
    if center == "H":
        need = 2
    full = [f for f in forms if f["shell"] >= need]
    if not full:
        top = max([f["shell"] for f in forms])
        full = [f for f in forms if f["shell"] == top]
    least = min([sum(f["bonds"]) for f in full])
    octet = [f for f in full if sum(f["bonds"]) == least]
    octet.sort(key=lambda f: (f["abs"], f["en"]))
    best_fc = sorted(full, key=lambda f: (f["abs"], f["en"]))
    return {"center": center, "ligands": ligands, "electrons": electrons,
            "charge": charge, "odd": odd, "octet": octet,
            "min_fc": best_fc, "all": forms}
def _bond_char(o):
    return ("", "-", "=", "#")[o]
def form_text(res, form):
    parts = []
    for k in range(len(res["ligands"])):
        parts.append(_bond_char(form["bonds"][k]) + res["ligands"][k])
    return res["center"] + "(" + " ".join(parts) + ")"
