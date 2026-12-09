C_LIGHT = 299792458.0
H_PLANCK = 6.62607e-34
NA = 6.02214e+23
def trend(syms, kind):
    from ZYQNUM1 import _IE_EXC, _pos
    pos = [(s, _pos(s)) for s in syms]
    def key(item):
        p, gr = item[1]
        return (p, -gr) if kind == "r" else (-p, gr)
    pos.sort(key=key, reverse=True)
    rows = [" > ".join([s for s, pg in pos])]
    for i in range(len(pos) - 1):
        a, (pa, ga) = pos[i]
        b, (pb, gb) = pos[i + 1]
        if pa != pb and ga != gb and (pa > pb) == (ga > gb):
            rows.append("? " + a + " vs " + b + ": trend unclear")
    if kind == "ie":
        for hi, lo in _IE_EXC:
            if hi in syms and lo in syms:
                rows.append("! real IE: " + hi + " > " + lo)
    return rows
def do_en():
    from ZZQN2 import en_order
    from ZZUI import ask, lines, out
    out("1 electronegativity")
    out("2 atomic radius (size)")
    out("3 ionization energy")
    k = ask("Trend? ")
    out("Symbols with spaces:")
    syms = ask("Elements? ").replace(",", " ").split()
    if not syms:
        raise ValueError("Type element symbols")
    if k == "2":
        out("Largest radius first:")
        lines(trend(syms, "r"))
    elif k == "3":
        out("Largest 1st IE first:")
        lines(trend(syms, "ie"))
    else:
        order, rows = en_order(syms)
        lines(rows)
def do_polar():
    from ZZQN2 import bond_type
    from ZZUI import ask, out
    a = ask("Atom 1? ")
    b = ask("Atom 2? ")
    d, kind = bond_type(a, b)
    out("dEN = " + ("%.2f" % d))
    out(kind)
    out("(<0.4 nonpolar, <2.0 polar)")
def _region(nm):
    if nm < 0.01:
        return "gamma ray"
    if nm < 10:
        return "X-ray"
    if nm < 400:
        return "ultraviolet"
    if nm <= 700:
        for top, c in ((450, "violet"), (495, "blue"), (570, "green"),
                       (590, "yellow"), (620, "orange"), (701, "red")):
            if nm < top:
                return "visible (" + c + ")"
    if nm < 1e6:
        return "infrared"
    if nm < 1e9:
        return "microwave"
    return "radio"
def do_photon():
    from ZZNUM1 import fmt, parse_num
    from ZZNUM3 import unit_info
    from ZZUI import ask, out, split_num_unit
    out("One of: 486 nm, 6.2e14 Hz,")
    out("4.1e-19 J, 246 kJ/mol")
    num, unit = split_num_unit(ask("Value + unit? "))
    n = parse_num(num)
    if n.v <= 0:
        raise ValueError("Must be positive")
    u = unit.replace("s-1", "Hz").replace("/s", "Hz")
    if u.lower() in ("kj/mol", "j/mol"):
        per = n.v * (1000.0 if u.lower() == "kj/mol" else 1.0) / NA
        out("E = " + num + " " + unit + " / NA")
        out("  = " + fmt(per, n.sf) + " J/photon")
        E = per
        lam = H_PLANCK * C_LIGHT / E
    else:
        f, dim = unit_info(u)
        if dim == "len":
            lam = n.v * f
        elif dim == "freq":
            lam = C_LIGHT / (n.v * f)
        elif dim == "energy":
            E = n.v * f
            lam = H_PLANCK * C_LIGHT / E
        else:
            raise ValueError("Use m, Hz, J or kJ/mol")
    sf = n.sf
    nu = C_LIGHT / lam
    E = H_PLANCK * nu
    out("lambda = " + fmt(lam * 1e9, sf) + " nm")
    out("       = " + fmt(lam, sf) + " m")
    out("nu = c/lambda = " + fmt(nu, sf) + " Hz")
    out("E = h nu = " + fmt(E, sf) + " J")
    out("  = " + fmt(E * NA / 1000.0, sf) + " kJ/mol")
    out("Region (approx): " + _region(lam * 1e9))
