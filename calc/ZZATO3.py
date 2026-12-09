def analyze(formula_text):
    from ZZATO1 import form_text, lewis_options
    from ZZATO2 import form_lines, resonance, vsepr
    from ZZNUM2 import signed
    res = lewis_options(formula_text)
    best = res["octet"][0]
    v = vsepr(res, best)
    L = []
    L.append("Valence e- = " + str(res["electrons"]))
    if res["odd"]:
        L.append("ODD e- count: radical,")
        L.append(" octet-rule exception")
    L.append("Center: " + res["center"] + " (least EN)")
    L += form_lines(res, best)
    if best["shell"] > 8:
        L.append("Expanded octet: " + str(best["shell"]) + " e-")
    elif best["shell"] < 8 and not res["odd"] and res["center"] != "H":
        L.append("Incomplete octet: " + str(best["shell"]) + " e-")
    rs = resonance(res, best)
    if len(rs) > 1:
        L.append(str(len(rs)) + " resonance forms")
    L.append(v["axe"] + ": " + v["shape"])
    L.append("e- geometry: " + v["egeom"])
    L.append("angle " + v["angle"] + ", hybrid " + v["hyb"])
    L.append(("POLAR" if v["polar"] else "NONPOLAR") + ", max dEN " + ("%.2f" % v["maxden"]))
    alt = res["min_fc"][0]
    if alt["bonds"] != best["bonds"] and alt["abs"] < best["abs"]:
        L.append("Min-FC form (expanded):")
        L.append(" " + form_text(res, alt) + " sum|FC| " + str(alt["abs"]))
    others = []
    for f in res["octet"]:
        if f is best or f in rs:
            continue
        others.append(f)
    if others:
        L.append("Other octet forms:")
        for f in others[:4]:
            L.append(" " + form_text(res, f) + " FC " + ",".join([signed(x) for x in f["fcs"]]))
    return res, v, L
