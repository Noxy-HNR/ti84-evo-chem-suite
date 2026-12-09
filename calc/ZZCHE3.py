ORB = 'spdfgh'
def box_row_text(boxes):
    cells = []
    for b in boxes:
        if b == 0:
            cells.append("[  ]")
        elif b == 1:
            cells.append("[u ]")
        else:
            cells.append("[ud]")
    return "".join(cells)
def table_position(z):
    if z == 1:
        return 1, 1
    if z == 2:
        return 18, 1
    if 3 <= z <= 4:
        return z - 2, 2
    if 5 <= z <= 10:
        return z + 8, 2
    if 11 <= z <= 12:
        return z - 10, 3
    if 13 <= z <= 18:
        return z, 3
    if 19 <= z <= 36:
        return z - 18, 4
    if 37 <= z <= 54:
        return z - 36, 5
    if 55 <= z <= 56:
        return z - 54, 6
    if 57 <= z <= 71:
        return z - 54, 8
    if 72 <= z <= 86:
        return z - 68, 6
    if 87 <= z <= 88:
        return z - 86, 7
    if 89 <= z <= 103:
        return z - 86, 9
    return z - 100, 7
def period_of(z):
    col, row = table_position(z)
    if row == 8:
        return 6
    if row == 9:
        return 7
    return row
def group_of(z):
    col, row = table_position(z)
    if row >= 8:
        return None
    return col
def symbol(z):
    from ZZCHE1 import _rec
    return _rec(z)[0]
def mass(z):
    from ZZCHE1 import _rec
    return float(_rec(z)[2])
def find(query):
    from ZZCHE1 import ELEMENTS, _rec
    q = str(query).strip()
    if q == "":
        return None
    try:
        z = int(q)
        if 1 <= z <= len(ELEMENTS):
            return z
        return None
    except ValueError:
        pass
    q = q.lower()
    for i in range(len(ELEMENTS)):
        if _rec(i + 1)[0].lower() == q:
            return i + 1
    for i in range(len(ELEMENTS)):
        if _rec(i + 1)[1].lower() == q:
            return i + 1
    return None
def ion_label(z, charge):
    if charge == 0:
        return symbol(z)
    return symbol(z) + str(abs(charge)) + ("+" if charge > 0 else "-")
def subshell_label(n, l):
    return str(n) + ORB[l]
def parse_subshell(text):
    from ZZCHE1 import capacity
    s = str(text).strip().lower().replace(" ", "")
    if len(s) < 2:
        raise ValueError("Too short. Try 2p4.")
    i = 0
    while i < len(s) and s[i].isdigit():
        i += 1
    if i == 0:
        raise ValueError("Start with n, e.g. 2p4.")
    n = int(s[:i])
    if i >= len(s):
        raise ValueError("Missing subshell letter.")
    letter = s[i]
    if letter not in ORB:
        raise ValueError("Letter must be s p d f g h.")
    l = ORB.index(letter)
    i += 1
    if i >= len(s):
        count = capacity(l)
    else:
        rest = s[i:]
        if not rest.isdigit():
            raise ValueError("Electron count must be a number.")
        count = int(rest)
    if n < 1:
        raise ValueError("n must be 1 or more.")
    if l >= n:
        raise ValueError("No " + str(n) + ORB[l] + " subshell exists.")
    if count > capacity(l):
        raise ValueError(str(n) + ORB[l] + " holds at most "
                         + str(capacity(l)) + ".")
    return n, l, count
def fill_sequence(l, count):
    width = 2 * l + 1
    return [e % width for e in range(count)]
def magnetism(boxes):
    from ZZCHE2 import unpaired
    if unpaired(boxes) > 0:
        return "Paramagnetic"
    return "Diamagnetic"
def outermost_subshell(z):
    from ZZCHE2 import electron_configuration
    return electron_configuration(z)[-1]
