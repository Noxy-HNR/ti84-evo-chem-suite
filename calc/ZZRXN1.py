_DISPLACE_Q = (("Fe", 2), ("Cu", 2), ("Sn", 2), ("Pb", 2), ("Co", 2),
               ("Ni", 2), ("Mn", 2), ("Cr", 3), ("Hg", 2), ("Au", 3),
               ("Pt", 2))
def _metal_q(sym):
    from ZZION4 import metal_info
    for s, q in _DISPLACE_Q:
        if s == sym:
            return q
    info = metal_info(sym)
    if info:
        return info[2][0]
    return None
