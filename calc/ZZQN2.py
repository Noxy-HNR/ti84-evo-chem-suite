def config_element(text, ground=None):
    from ZZELE3 import sym_of
    from ZZQN1 import NOBLE, parse_config
    core, items = parse_config(text)
    z = core + sum(c for n, l, c in items)
    steps = ["core " + str(core) + " + " + " + ".join([str(c) for n, l, c in items]) + " = " + str(z) + " e-"]
    if z < 1 or z > 118:
        raise ValueError("Electron count out of range")
    steps.append("Neutral atom: Z = " + str(z) + " -> " + sym_of(z))
    if ground:
        g_cfg = ground(z)
        mine = {}
        for ns, z2 in NOBLE:
            pass
        theirs = [(n, l, c) for n, l, c in g_cfg]
        outer = [(n, l, c) for n, l, c in theirs]
        need = {}
        for n, l, c in outer:
            need[(n, l)] = c
        core_cfg = ground(core) if core else []
        for n, l, c in core_cfg:
            need[(n, l)] = need.get((n, l), 0) - c
        have = {}
        for n, l, c in items:
            have[(n, l)] = have.get((n, l), 0) + c
        same = True
        for key in need:
            if need[key] != have.get(key, 0):
                same = False
        for key in have:
            if have[key] != need.get(key, 0):
                same = False
        steps.append("Ground state? " + ("yes" if same else "NO (excited/ion)"))
    return sym_of(z), z, steps
def en_order(symbols):
    from ZZELE3 import en_of
    rows = []
    for s in symbols:
        e = en_of(s)
        if not e:
            raise ValueError(s + " has no EN value")
        rows.append((e, s))
    rows.sort()
    lines = [s + " " + ("%.2f" % e) for e, s in rows]
    lines.append("Increasing: " + " < ".join([s for e, s in rows]))
    return [s for e, s in rows], lines
def bond_type(a, b):
    from ZZELE3 import en_of
    d = abs(en_of(a) - en_of(b))
    if d < 0.4:
        kind = "nonpolar covalent"
    elif d < 2.0:
        kind = "polar covalent"
    else:
        kind = "ionic"
    return d, kind
