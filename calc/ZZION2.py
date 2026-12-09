def parse_ion(text):
    from ZZELE1 import split_charge
    from ZZION1 import _name_to_ion, _single_element, ion_lookup
    s = text.strip()
    if not s:
        raise ValueError("Enter an ion, e.g. Fe^3+")
    hit = _name_to_ion(s)
    if hit:
        return hit
    s = s.replace(" ", "^", 1) if " " in s else s
    if "^" in s:
        return split_charge(s)
    if s[-1:] not in "+-":
        raise ValueError("Give a charge, e.g. Fe^3+")
    sign = 1 if s[-1] == "+" else -1
    body = s[:-1]
    if body[-1:].isdigit():
        base = body[:-1]
        mag = int(body[-1])
        known = ion_lookup(base)
        if _single_element(base) or (known and known[0] == sign * mag):
            return base, sign * mag
        if base == "Hg2" and sign * mag == 2:
            return base, 2
    known = ion_lookup(body)
    if known:
        return body, known[0]
    return body, sign
def _top_units(s):
    from ZZELE1 import _read_int
    units = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in "([":
            closer = ")" if c == "(" else "]"
            depth = 1
            j = i + 1
            while j < len(s) and depth:
                if s[j] == c:
                    depth += 1
                elif s[j] == closer:
                    depth -= 1
                j += 1
            inner = s[i + 1:j - 1]
            n, i = _read_int(s, j)
            units.append((inner, n, True))
        elif c.isupper():
            j = i + 1
            if j < len(s) and s[j].islower():
                j += 1
            sym = s[i:j]
            n, i = _read_int(s, j)
            units.append((sym, n, False))
        else:
            raise ValueError("Bad character: " + c)
    return units
_ACID_ALIASES = (("CH3COOH", "CH3COO"), ("HC2H3O2", "C2H3O2"),
                 ("CH3CO2H", "CH3CO2"))
