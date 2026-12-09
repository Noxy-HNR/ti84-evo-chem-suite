def do_hline():
    from ZZNUM1 import parse_num
    from ZZUI import ask, ask_int, lines, out
    out("H atom lines (Rydberg)")
    out("1 ni, nf -> wavelength")
    out("2 wavelength + one n")
    k = ask("Choice? ")
    if k == "2":
        from ZZRYD1 import solve_for_n
        lam = parse_num(ask("Wavelength (nm)? ")).v
        which = ask("Known: 1 nf  2 ni? ")
        n = ask_int("Its value? ", 1, 99)
        raw, near, st = solve_for_n(lam, n, "ni" if which == "2" else "nf")
        lines(st)
        return
    from ZZRYD1 import from_levels, series_for
    ni = ask_int("ni (start)? ", 1, 99)
    nf = ask_int("nf (end)? ", 1, 99)
    lam, e, st, kind = from_levels(ni, nf)
    lines(st)
    out(kind.upper())
    s = series_for(min(ni, nf))
    if s:
        out("Series: " + s)
