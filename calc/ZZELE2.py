def _parse_group(s, i, closer):
    from ZZELE1 import _addc, _read_int, zof
    counts = []
    while i < len(s):
        c = s[i]
        if c == closer:
            return counts, i + 1
        if c in "([":
            inner, i = _parse_group(s, i + 1, ")" if c == "(" else "]")
            n, i = _read_int(s, i)
            for sym, k in inner:
                _addc(counts, sym, k * n)
        elif c.isupper():
            j = i + 1
            if j < len(s) and s[j].islower():
                j += 1
            sym = s[i:j]
            if not zof(sym):
                if j - i == 2 and zof(s[i]):
                    j = i + 1
                    sym = s[i]
                else:
                    raise ValueError("Unknown element: " + sym)
            n, i = _read_int(s, j)
            _addc(counts, sym, n)
        elif c == " ":
            i += 1
        else:
            raise ValueError("Bad character: " + c)
    if closer:
        raise ValueError("Missing " + closer)
    return counts, i
def parse_formula(text):
    from ZZELE1 import _addc, _read_int, split_charge, strip_state
    s, state = strip_state(text)
    s, charge = split_charge(s)
    if not s:
        raise ValueError("Empty formula.")
    pieces = []
    for sep in ("*", "\u00b7", "."):
        if sep in s:
            pieces = s.split(sep)
            break
    if not pieces:
        pieces = [s]
    total = []
    for piece in pieces:
        p = piece.strip()
        mult, k = _read_int(p, 0)
        counts, end = _parse_group(p[k:], 0, "")
        for sym, n in counts:
            _addc(total, sym, n * mult)
    return total, charge
def mass_of(sym):
    from ZZELE1 import _MASS, zof
    z = zof(sym)
    if not z:
        raise ValueError("Unknown element: " + sym)
    return _MASS[z - 1]
def molar_mass(text):
    from ZZNUM1 import g
    counts, charge = parse_formula(text)
    total = 0.0
    steps = []
    for sym, n in counts:
        m = mass_of(sym)
        part = m * n
        total += part
        steps.append(sym + " " + str(n) + " x " + g(m, 6) + " = " + g(part, 6))
    steps.append("M = " + ("%.3f" % total) + " g/mol")
    return total, steps
def counts_of(text):
    return parse_formula(text)[0]
def percent_comp(text):
    counts, charge = parse_formula(text)
    total, unused = molar_mass(text)
    rows = []
    for sym, n in counts:
        rows.append((sym, 100.0 * mass_of(sym) * n / total))
    return rows, total
def total_valence(text):
    from ZZNUM2 import signed
    counts, charge = parse_formula(text)
    total = 0
    steps = []
    for sym, n in counts:
        v = valence_of(sym)
        total += v * n
        steps.append(sym + ": " + str(n) + " x " + str(v) + " = " + str(v * n))
    if charge:
        total -= charge
        steps.append("charge " + signed(charge) + ": " + signed(-charge) + " e-")
    steps.append("Total = " + str(total) + " valence e-")
    return total, steps
_PSTART = (1, 3, 11, 19, 37, 55, 87, 119)
def period_z(z):
    for p in range(7):
        if z < _PSTART[p + 1]:
            return p + 1
    return 7
def group_z(z):
    if z == 1:
        return 1
    if z == 2:
        return 18
    p = period_z(z)
    k = z - _PSTART[p - 1]
    if p <= 3:
        return k + 1 if k < 2 else k + 11
    if p <= 5:
        return k + 1
    if k < 2:
        return k + 1
    if k < 16:
        return 0
    return k - 13
def valence_of(sym):
    from ZZELE1 import zof
    z = zof(sym)
    if not z:
        raise ValueError("Unknown element: " + sym)
    if z == 2:
        return 2
    gr = group_z(z)
    if gr == 0:
        return 3
    return gr if gr <= 12 else gr - 10
