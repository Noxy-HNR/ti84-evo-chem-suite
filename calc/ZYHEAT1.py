def do_q():
    from ZZHEA1 import solve_q
    from ZZUI import ask_num, lines, out
    out("q = m c dT   x = unknown")
    q = ask_num("q (J)? ", unknown_ok=True)
    name, c = _c_for("Substance or c? ")
    m = _mass("mass (g)? ", _is_water(name))
    dt = ask_num("dT (C)? ", unknown_ok=True)
    k, r, st = solve_q(None if q == "?" else q, m, c,
                       None if dt == "?" else dt)
    lines(st)
def _c_for(prompt):
    from ZZHEA1 import find
    from ZZNUM1 import fnum, parse_num
    from ZZUI import ask, ask_num, out
    while True:
        t = ask(prompt)
        if t in ("x", "X", "?"):
            return "x", None
        if _is_water(t):
            out("c water = 4.184 J/g C")
            return "water", parse_num("4.184")
        try:
            return t, parse_num(t)
        except ValueError:
            pass
        rows = [r for r in find(t) if r["c"] is not None]
        if len(rows) == 1:
            out("c " + rows[0]["name"] + " = " + fnum(rows[0]["c"]) + " J/g C")
            return t, rows[0]["c"]
        if len(rows) > 1:
            for i in range(len(rows)):
                out(str(i + 1) + " " + rows[i]["name"] + " " + fnum(rows[i]["c"]))
            k = ask("Which? ")
            if k.isdigit() and 1 <= int(k) <= len(rows):
                return t, rows[int(k) - 1]["c"]
            continue
        out(t + " not on sheet; type its c")
        cv = ask_num("c (J/g C)? ", unknown_ok=True)
        return t, (None if cv == "?" else cv)
def _is_water(name):
    return name.strip().lower() in ("water", "h2o", "w")
def _mass(prompt, water):
    from ZZNUM1 import Num, fnum, parse_num
    from ZZNUM3 import unit_info
    from ZZUI import ask, out, split_num_unit
    while True:
        t = ask(prompt)
        if t in ("x", "X", "?"):
            return None
        num, unit = split_num_unit(t)
        try:
            n = parse_num(num)
            if not unit:
                return n
            f, dim = unit_info(unit)
        except ValueError as e:
            out(str(e))
            continue
        if dim == "mass":
            return Num(n.v * f, n.sf)
        if dim == "vol" and water:
            ml = Num(n.v * f * 1000.0, n.sf)
            out(" water: " + fnum(ml) + " mL x 1.00 g/mL")
            return ml
        out("Give grams (mL only for water)")
def do_transfer():
    from ZZHEA2 import transfer, transfer_dt
    from ZZUI import lines, out
    out("Hot object 1 into object 2.")
    out("x = unknown. For object 2,")
    out("T 'd3' = it rose 3 C.")
    out("-- Object 1 (e.g. metal)")
    n1, c1 = _c_for("Substance or c? ")
    m1 = _mass("mass (g)? ", _is_water(n1))
    t1 = _temp("T initial (C)? ")
    out("-- Object 2 (e.g. water)")
    n2, c2 = _c_for("Substance or c? ")
    m2 = _mass("mass g or mL? ", _is_water(n2))
    t2 = _temp("T initial or dN? ", True)
    tf = _temp("T final (C)? ")
    if isinstance(t2, tuple):
        d1, t1o, tfo, st = transfer_dt(m1, c1, t1, m2, c2, t2[1], tf)
        lines(st)
        return
    k, r, st = transfer(m1, c1, t1, m2, c2, t2, tf)
    lines(st)
def _temp(prompt, allow_d=False):
    from ZZNUM1 import add, exact, parse_num
    from ZZUI import ask, out, split_num_unit
    while True:
        t = ask(prompt)
        if t in ("x", "X", "?"):
            return None
        if allow_d and t[:1] in ("d", "D"):
            try:
                return ("d", parse_num(t[1:]))
            except ValueError as e:
                out(str(e))
                continue
        num, unit = split_num_unit(t)
        try:
            n = parse_num(num)
        except ValueError as e:
            out(str(e))
            continue
        if unit in ("K", "k"):
            return add(n, exact(-273.15))
        return n
