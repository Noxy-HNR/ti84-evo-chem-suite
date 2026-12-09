def do_coffee():
    from ZYHEAT1 import _c_for, _is_water, _mass, _temp
    from ZZELE2 import molar_mass
    from ZZHEA2 import coffee_cup
    from ZZNUM1 import Num, g, parse_num
    from ZZUI import ask, lines, out, split_num_unit
    out("Coffee-cup: dH = -q soln / n")
    name, c = _c_for("Solution c (or water)? ")
    m = _mass("Solution mass g or mL? ", _is_water(name) or name == "water")
    ti = _temp("T initial (C)? ")
    tf = _temp("T final (C)? ")
    t = ask("mol, or g + formula? ")
    num, unit = split_num_unit(t)
    if unit and unit != "mol":
        f = ask("Formula? ")
        mm, unused = molar_mass(f)
        mol = Num(parse_num(num).v / mm, parse_num(num).sf)
        out(num + " g / " + g(mm, 6) + " = " + g(mol.v, 4) + " mol")
    else:
        mol = parse_num(num)
    dh, st = coffee_cup(m, c, ti, tf, mol)
    lines(st)
def do_phase():
    from ZYHEAT1 import _is_water, _mass
    from ZZHEA1 import find
    from ZZHEA2 import phase_change
    from ZZNUM1 import fnum
    from ZZUI import ask, lines, out
    out("q = n dH (melt or boil)")
    sub = ask("Substance? ")
    rows = find(sub)
    if not rows:
        out("Not on sheet")
        return
    r = rows[0]
    out(r["name"] + " " + r["formula"])
    which = ask("1 fus  2 vap? ")
    dh = r["Hfus"] if which == "1" else r["Hvap"]
    if dh is None:
        out("No value on sheet")
        return
    out("dH = " + fnum(dh) + " kJ/mol")
    m = _mass("mass (g)? ", _is_water(sub))
    q, st = phase_change(m, r["formula"], dh)
    lines(st)
def do_lookup():
    from ZZHEA1 import find
    from ZZNUM1 import fnum
    from ZZUI import ask, out
    rows = find(ask("Substance? "))
    if not rows:
        out("Not on sheet")
    for r in rows:
        out(r["name"] + " " + r["formula"])
        for k, u in (("Tm", "C"), ("Tb", "C"), ("c", "J/g C"),
                     ("Hfus", "kJ/mol"), ("Hvap", "kJ/mol")):
            v = r[k]
            out(" " + k + " " + (fnum(v) + " " + u if v is not None else "--"))
