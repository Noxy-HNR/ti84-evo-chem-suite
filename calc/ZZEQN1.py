STATES = ('(aq)', '(s)', '(l)', '(g)')
def _state_at(s, i):
    for st in STATES:
        if s[i:i + len(st)] == st:
            return True
    return False
def _split_species(side):
    out = []
    cur = ""
    i = 0
    s = side.strip()
    while i < len(s):
        c = s[i]
        if c == "+":
            k = len(cur) - 1
            while k >= 0 and cur[k].isdigit():
                k -= 1
            j = i + 1
            while j < len(s) and s[j] == " ":
                j += 1
            if k >= 0 and cur[k] == "^":
                cur += c
            elif cur.strip() and (j == len(s) or s[j] == "+" or
                                  _state_at(s, i + 1)):
                cur += c
            elif cur.strip() == "":
                pass
            else:
                out.append(cur.strip())
                cur = ""
        else:
            cur += c
        i += 1
    if cur.strip():
        out.append(cur.strip())
    return out
def _lead_coef(sp):
    i = 0
    while i < len(sp) and (sp[i].isdigit() or sp[i] == " "):
        i += 1
    if i == 0:
        return 1, sp
    t = sp[:i].strip()
    return (int(t) if t else 1), sp[i:].strip()
def parse_equation(text):
    from ZZELE2 import parse_formula
    s = text.strip()
    for arrow in ("->", "=", ">", ":"):
        if arrow in s:
            left, right = s.split(arrow, 1)
            break
    else:
        raise ValueError("Use -> or = between sides")
    sides = []
    for side in (left, right):
        items = []
        for sp in _split_species(side):
            c, f = _lead_coef(sp)
            if not f:
                raise ValueError("Empty species")
            parse_formula(f)
            items.append((c, f))
        if not items:
            raise ValueError("A side is empty")
        sides.append(items)
    return sides[0], sides[1]
def _element_rows(species):
    from ZZELE2 import parse_formula
    elements = []
    comps = []
    has_charge = False
    for f in species:
        counts, charge = parse_formula(f)
        comps.append((counts, charge))
        if charge:
            has_charge = True
        for sym, n in counts:
            if sym not in elements:
                elements.append(sym)
    return elements, comps, has_charge
