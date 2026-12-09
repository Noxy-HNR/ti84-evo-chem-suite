def parse_condensed(text):
    from ZZBON2 import _order_of
    from ZZBON3 import _match
    from ZZELE1 import _read_int, zof
    atoms = []
    bonds = []
    s = text.replace(" ", "")
    if not s:
        raise ValueError("Empty structure")
    def chain(seg, prev):
        bond = 0
        pend_groups = []
        pend_h = 0
        i = 0
        while i < len(seg):
            c = seg[i]
            o = _order_of(c)
            if o:
                bond = o
                i += 1
                continue
            if c == "(":
                j = _match(seg, i)
                inner = seg[i + 1:j]
                n, i = _read_int(seg, j + 1)
                if prev is None:
                    pend_groups.append((inner, n))
                else:
                    for unused in range(n):
                        chain(inner, prev)
                continue
            if c == ")":
                raise ValueError("Unmatched )")
            if not c.isupper():
                raise ValueError("Bad character: " + c)
            j = i + 1
            if j < len(seg) and seg[j].islower():
                j += 1
            sym = seg[i:j]
            if not zof(sym):
                raise ValueError("Unknown element: " + sym)
            n, i = _read_int(seg, j)
            if sym == "H":
                if bond > 1:
                    raise ValueError("H can only bond once")
                if prev is None:
                    pend_h += n
                else:
                    atoms[prev][1] += n
                bond = 0
                continue
            for unused in range(n):
                atoms.append([sym, 0])
                cur = len(atoms) - 1
                if prev is not None:
                    bonds.append((prev, cur, bond or 1))
                bond = 0
                prev = cur
            if i < len(seg) and seg[i] == "H":
                k, i = _read_int(seg, i + 1)
                atoms[prev][1] += k
            if pend_h:
                atoms[prev][1] += pend_h
                pend_h = 0
            for inner, m in pend_groups:
                for unused in range(m):
                    chain(inner, prev)
            pend_groups = []
        if pend_groups or pend_h:
            raise ValueError("Group with nothing to attach to")
    chain(s, None)
    if not atoms:
        raise ValueError("No heavy atoms")
    return atoms, bonds
