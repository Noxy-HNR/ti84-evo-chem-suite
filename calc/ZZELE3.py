def is_metal(sym):
    from ZZELE1 import zof
    z = zof(sym)
    if z in (1, 2, 5, 6, 7, 8, 9, 10, 14, 15, 16, 17, 18, 32, 33, 34,
             35, 36, 51, 52, 53, 54, 85, 86):
        return False
    return z > 0
def charge_text(charge):
    if charge == 0:
        return ""
    mag = abs(charge)
    return "^" + (str(mag) if mag != 1 else "") + ("+" if charge > 0 else "-")
def en_of(sym):
    from ZZELE1 import _EN, zof
    z = zof(sym)
    if not z:
        raise ValueError("Unknown element: " + sym)
    return _EN[z - 1]
def sym_of(z):
    from ZZELE1 import _SYM, _load
    _load()
    return _SYM[z - 1]
def formula_text(counts, charge=0):
    out = ""
    for sym, n in counts:
        out += sym + (str(n) if n != 1 else "")
    return out + charge_text(charge)
