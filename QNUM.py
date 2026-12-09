"""QNUM.py -- quantum numbers, configuration -> element, atom facts,
electronegativity order and bond polarity.

Shell program. Needs ZZCHEM, ZZELEM, ZZNUM, ZZQN and ZZUI on the
calculator. Type q at any prompt to return to the menu.
"""

from ZZNUM import parse_num, unit_info, fmt, NA, H_PLANCK, C_LIGHT
from ZZELEM import zof, sym_of, en_of
from ZZUI import out, lines, ask, ask_int, split_num_unit, run
from ZZQN import (check_qn, parse_subshell, sets_for,
                      count_electrons, config_element, en_order,
                      bond_type, LETTERS)
from ZZCHEM import (block_of, box_row_text, config_string,
                    electron_configuration, group_label, group_of,
                    hund_fill, ion_configuration, is_exception, name,
                    period_of, unpaired, valence_electrons)


def _ms(text):
    t = text.replace(" ", "")
    if t in ("+1/2", "1/2", "+.5", ".5", "0.5", "+0.5", "+"):
        return 0.5
    if t in ("-1/2", "-.5", "-0.5", "-"):
        return -0.5
    return 9


def do_check():
    n = ask_int("n? ")
    l = ask_int("l? ")
    ml = ask_int("ml? ")
    ms = _ms(ask("ms (+1/2 or -1/2)? "))
    ok, rows = check_qn(n, l, ml, ms)
    out("VALID" if ok else "NOT allowed")
    lines(rows)


def do_sets():
    n, l = parse_subshell(ask("Subshell (4s, 3d)? "))
    out("n=" + str(n) + " l=" + str(l) + " ml=-" + str(l) + "..+" + str(l))
    for s in sets_for(n, l):
        out("(" + str(s[0]) + ", " + str(s[1]) + ", " + str(s[2]) + ", " + s[3] + ")")


def do_count():
    out("Blank = any value")
    n = ask_int("n? ", 1, 9)
    l = ask_int("l? ", 0, 8, blank_ok=True)
    ml = ask_int("ml? ", -8, 8, blank_ok=True)
    t = ask("ms? ")
    ms = _ms(t) if t else None
    if ms == 9:
        out("ms must be +1/2 or -1/2")
        return
    c = count_electrons(n, l, ml, ms)
    out("Max electrons: " + str(c))


def do_config():
    out("e.g. [Xe]6s2 4f14 5d4")
    sym, z, st = config_element(ask("Config? "), electron_configuration)
    lines(st)
    out(sym + " = " + name(z))


def _mass_no(t):
    """'37Cl' 'Cl-37' '56Fe3+' -> (A or None, rest)."""
    i = 0
    while i < len(t) and t[i].isdigit():
        i += 1
    if i:
        return int(t[:i]), t[i:]
    if "-" in t:
        head, tail = t.rsplit("-", 1)
        if tail.isdigit() and head:
            return int(tail), head
    return None, t


def _boxes(shells):
    """Box rows for the outer s/p and any partly filled d/f."""
    top = max([n for n, l, c in shells])
    rows = []
    unp = 0
    for n, l, c in shells:
        if n == top or c < 2 * (2 * l + 1):
            b = hund_fill(l, c)
            unp += unpaired(b)
            rows.append(str(n) + LETTERS[l] + " " + box_row_text(b))
    rows.append("unpaired e-: " + str(unp) +
                (" (para)" if unp else " (dia)"))
    return rows


def do_atom():
    out("Te, Fe3+, 37Cl, Cl-37, 2H")
    t = ask("Atom? ").replace(" ", "")
    if not t:
        out("Type a symbol, e.g. Te")
        return
    A, t = _mass_no(t)
    q = 0
    if t[-1:] in "+-":
        from ZZION import parse_ion     # load ions only for a charge
        base, q = parse_ion(t)
    else:
        base = t
    z = zof(base)
    if not z:
        out("Unknown element")
        return
    out(name(z) + " Z=" + str(z))
    out("protons " + str(z) + ", electrons " + str(z - q))
    if A is not None:
        if A < z:
            out("Mass number < Z ?")
        else:
            out("neutrons = " + str(A) + " - " + str(z) + " = " + str(A - z))
    out("valence e- " + str(valence_electrons(z)) + " (neutral)")
    out("shells (period) " + str(period_of(z)))
    out("group " + group_label(z) + ", " + block_of(z) + "-block")
    shells = ion_configuration(z, q) if q else electron_configuration(z)
    out(config_string(shells))
    if is_exception(z) and not q:
        out("! breaks Aufbau")
    if shells:
        lines(_boxes(shells))


def _pos(sym):
    z = zof(sym)
    if not z:
        raise ValueError("Unknown element " + sym)
    gr = group_of(z) or 3
    return period_of(z), gr


# real first-IE exceptions to the across-a-period trend
_IE_EXC = (("Be", "B"), ("Mg", "Al"), ("N", "O"), ("P", "S"),
           ("As", "Se"), ("Zn", "Ga"))


def trend(syms, kind):
    """kind 'r' (atomic radius) or 'ie'. Largest first."""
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


def do_polar():
    a = ask("Atom 1? ")
    b = ask("Atom 2? ")
    d, kind = bond_type(a, b)
    out("dEN = " + ("%.2f" % d))
    out(kind)
    out("(<0.4 nonpolar, <2.0 polar)")


def do_hline():
    out("H atom lines (Rydberg)")
    out("1 ni, nf -> wavelength")
    out("2 wavelength + one n")
    k = ask("Choice? ")
    if k == "2":
        from ZZRYD import solve_for_n
        lam = parse_num(ask("Wavelength (nm)? ")).v
        which = ask("Known: 1 nf  2 ni? ")
        n = ask_int("Its value? ", 1, 99)
        raw, near, st = solve_for_n(lam, n, "ni" if which == "2" else "nf")
        lines(st)
        return
    from ZZRYD import from_levels, series_for
    ni = ask_int("ni (start)? ", 1, 99)
    nf = ask_int("nf (end)? ", 1, 99)
    lam, e, st, kind = from_levels(ni, nf)
    lines(st)
    out(kind.upper())
    s = series_for(min(ni, nf))
    if s:
        out("Series: " + s)


run("QNUM", ["Check n,l,ml,ms", "All sets for subshell",
             "Max e- for n,l,ml,ms", "Config -> element",
             "Atom/ion/isotope facts", "Trend: EN, size, IE",
             "Bond polarity dEN", "Photon: lambda nu E",
             "H atom line (Rydberg)"],
    [do_check, do_sets, do_count, do_config, do_atom, do_en, do_polar,
     do_photon, do_hline])
