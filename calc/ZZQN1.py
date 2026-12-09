def subshell(n, l):
    return str(n) + LETTERS[l]
def check_qn(n, l, ml, ms):
    lines = []
    ok = True
    if n < 1:
        ok = False
        lines.append("n must be 1, 2, 3, ...")
    if l < 0 or l > n - 1:
        ok = False
        lines.append("l must be 0.." + str(n - 1) + " for n=" + str(n))
    if l < 0 or abs(ml) > l:
        ok = False
        lines.append("ml must be -" + str(max(l, 0)) + "..+" + str(max(l, 0)))
    if ms not in (0.5, -0.5):
        ok = False
        lines.append("ms must be +1/2 or -1/2")
    if ok and l < len(LETTERS):
        lines.append("Valid: " + subshell(n, l) + " subshell")
        lines.append(LETTERS[l] + " has " + str(2 * l + 1) + " orbitals, " + str(4 * l + 2) + " e-")
    return ok, lines
LETTERS = "spdfgh"
def parse_subshell(text):
    s = text.strip().lower()
    if len(s) < 2 or not s[:-1].isdigit() or s[-1] not in LETTERS:
        raise ValueError("Type like 4s or 3d")
    n = int(s[:-1])
    l = LETTERS.index(s[-1])
    if l > n - 1:
        raise ValueError(s + " does not exist (l <= n-1)")
    return n, l
def sets_for(n, l):
    out = []
    for ml in range(-l, l + 1):
        for ms in ("+1/2", "-1/2"):
            out.append((n, l, ml, ms))
    return out
def count_electrons(n=None, l=None, ml=None, ms=None):
    if n is None or n < 1:
        raise ValueError("Give n")
    total = 0
    for ll in range(0, n):
        if l is not None and ll != l:
            continue
        for m in range(-ll, ll + 1):
            if ml is not None and m != ml:
                continue
            total += 1 if ms is not None else 2
    return total
NOBLE = (("He", 2), ("Ne", 10), ("Ar", 18), ("Kr", 36), ("Xe", 54),
         ("Rn", 86))
def parse_config(text):
    s = text.strip().replace("^", "")
    core = 0
    if s[:1] == "[":
        k = s.index("]")
        sym = s[1:k]
        for ns, z in NOBLE:
            if ns.lower() == sym.lower():
                core = z
        if not core:
            raise ValueError("Core must be a noble gas")
        s = s[k + 1:]
    s = s.replace(" ", "").lower()
    items = []
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j].isdigit():
            j += 1
        if j == i or j >= len(s) or s[j] not in LETTERS:
            raise ValueError("Expected like 4f14 at " + s[i:i + 4])
        n = int(s[i:j])
        l = LETTERS.index(s[j])
        j += 1
        cap = 4 * l + 2
        best = None
        for width in (2, 1):
            if j + width <= len(s) and s[j:j + width].isdigit():
                c = int(s[j:j + width])
                rest = s[j + width:]
                if c <= cap and (rest == "" or (rest[0].isdigit() and _starts_sub(rest))):
                    best = (c, width)
                    break
        if best is None:
            raise ValueError("Bad count after " + str(n) + LETTERS[l])
        items.append((n, l, best[0]))
        i = j + best[1]
    return core, items
def _starts_sub(rest):
    j = 0
    while j < len(rest) and rest[j].isdigit():
        j += 1
    return j > 0 and j < len(rest) and rest[j] in LETTERS
