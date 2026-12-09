def aufbau_configuration(z):
    from ZZCHE1 import ORDER, capacity
    shells = []
    left = z
    for (n, l) in ORDER:
        if left <= 0:
            break
        put = capacity(l)
        if left < put:
            put = left
        shells.append((n, l, put))
        left -= put
    return shells
def electron_configuration(z):
    from ZZCHE1 import EXCEPTIONS, ORDER
    shells = aufbau_configuration(z)
    over = EXCEPTIONS.get(z)
    if not over:
        return shells
    counts = {}
    for (n, l, c) in shells:
        counts[(n, l)] = c
    for key in over:
        counts[key] = over[key]
    out = []
    for (n, l) in ORDER:
        c = counts.get((n, l), 0)
        if c > 0:
            out.append((n, l, c))
    return out
def element_count():
    from ZZCHE1 import ELEMENTS
    return len(ELEMENTS)
ORB = "spdfgh"
def ion_configuration(z, charge=0):
    from ZZCHE1 import ORDER, capacity
    from ZZCHE3 import group_of
    if z != int(z) or not 1 <= z <= element_count():
        raise ValueError("Atomic number must be 1-118")
    if charge != int(charge) or not -4 <= charge <= 8 or charge > z:
        raise ValueError("Charge must be -4 to +8")
    if charge == 0:
        return electron_configuration(z)
    counts = {}
    for n, l, count in electron_configuration(z):
        counts[(n, l)] = count
    if charge > 0:
        outer_n = max(n for n, l in counts)
        removal = sorted(counts, key=lambda key: (key[0] == outer_n,
                         key[0] + key[1], key[0]), reverse=True)
        for key in removal:
            take = min(charge, counts[key])
            counts[key] -= take
            charge -= take
            if charge == 0:
                break
    else:
        next_noble = None
        for noble in (2, 10, 18, 36, 54, 86, 118):
            if noble > z:
                next_noble = noble
                break
        if (block_of(z) not in ("s", "p") or next_noble is None
                or z - charge > next_noble or group_of(z) == 18):
            raise ValueError("Use a main-group anion")
        left = -charge
        for key in ORDER:
            put = min(left, capacity(key[1]) - counts.get(key, 0))
            counts[key] = counts.get(key, 0) + put
            left -= put
            if not left:
                break
    return [(n, l, counts.get((n, l), 0)) for n, l in ORDER
            if counts.get((n, l), 0) > 0]
def is_exception(z):
    from ZZCHE1 import EXCEPTIONS
    return z in EXCEPTIONS
def config_string(shells):
    parts = []
    for (n, l, c) in shells:
        parts.append(str(n) + ORB[l] + str(c))
    return " ".join(parts)
def block_of(z):
    from ZZCHE3 import table_position
    col, row = table_position(z)
    if row >= 8:
        return "f"
    if z == 2:
        return "s"
    if col <= 2:
        return "s"
    if col <= 12:
        return "d"
    return "p"
def series_name(z):
    if 57 <= z <= 71:
        return "Lanthanide"
    if 89 <= z <= 103:
        return "Actinide"
    return None
def group_label(z):
    from ZZCHE3 import group_of
    g = group_of(z)
    if g is None:
        return series_name(z) + " series"
    return str(g)
def valence_electrons(z):
    from ZZCHE3 import period_of
    p = period_of(z)
    b = block_of(z)
    v = 0
    for (n, l, c) in electron_configuration(z):
        if n == p:
            v += c
        elif b == "d" and l == 2 and n == p - 1:
            v += c
        elif b == "f" and ((l == 3 and n == p - 2) or (l == 2 and n == p - 1)):
            v += c
    return v
def hund_fill(l, count):
    boxes = [0] * (2 * l + 1)
    for e in range(count):
        boxes[e % len(boxes)] += 1
    return boxes
def unpaired(boxes):
    u = 0
    for b in boxes:
        if b == 1:
            u += 1
    return u
