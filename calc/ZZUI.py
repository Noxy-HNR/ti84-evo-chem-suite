PAGE = 9
_count = [0]
JUMP = [0]
ONCE = [False]
KEEP = {}
class Back(Exception):
    pass
def out(text=""):
    from ZZNUM1 import wrap
    for line in wrap(str(text)):
        if _count[0] >= PAGE:
            input("  ...ENTER")
            _count[0] = 0
        print(line)
        _count[0] += 1
def lines(rows):
    for r in rows:
        out(r)
def rule(title=""):
    from ZZNUM1 import WIDTH
    t = "-- " + title + " " if title else ""
    while len(t) < WIDTH:
        t = t + "-"
    out(t[:WIDTH])
def ask(prompt):
    _count[0] = 0
    s = input(prompt).strip()
    if s in ("q", "Q"):
        raise Back()
    return s.replace("**", "^")
def pause():
    _count[0] = 0
    input("  ...ENTER")
def ask_yes(prompt):
    s = ask(prompt + " (y/n) ")
    return s[:1] in ("y", "Y", "1")
def ask_num(prompt, blank_ok=False, unknown_ok=False):
    from ZZNUM1 import parse_num
    while True:
        s = ask(prompt)
        if not s and blank_ok:
            return None
        if s in ("?", "x", "X") and unknown_ok:
            return "?"
        try:
            return parse_num(s)
        except ValueError as e:
            out(str(e))
def ask_int(prompt, lo=None, hi=None, blank_ok=False):
    while True:
        s = ask(prompt)
        if not s and blank_ok:
            return None
        try:
            v = int(s)
            if (lo is None or v >= lo) and (hi is None or v <= hi):
                return v
        except ValueError:
            pass
        out("Enter a whole number" + (
            " " + str(lo) + "-" + str(hi) if lo is not None and hi is not None else ""))
def split_num_unit(text):
    s = text.strip()
    i = 0
    while i < len(s) and (s[i].isdigit() or s[i] in ".-+eE\u1d07"):
        if s[i] in "eE\u1d07" and not (i + 1 < len(s) and (s[i + 1].isdigit() or s[i + 1] in "+-")):
            break
        i += 1
    return s[:i].strip(), s[i:].strip().replace(" ", "")
def ask_qty(prompt, dim, default, unknown_ok=False, blank_ok=False):
    from ZZNUM1 import parse_num
    from ZZNUM3 import unit_info
    while True:
        s = ask(prompt)
        if not s and blank_ok:
            return None
        if s in ("?", "x", "X") and unknown_ok:
            return "?"
        num, unit = split_num_unit(s)
        if not unit:
            unit = default
        try:
            factor, d = unit_info(unit)
        except ValueError as e:
            out(str(e))
            continue
        if d != dim:
            out(unit + " is not a " + dim + " unit")
            continue
        try:
            n = parse_num(num)
        except ValueError as e:
            out(str(e))
            continue
        return to_base(n, factor), unit
def to_base(n, factor):
    from ZZNUM1 import Num
    from ZZNUM1 import add, exact
    from ZZNUM3 import scale
    if factor == "C":
        return add(n, exact(273.15))
    if factor == "F":
        c = Num((n.v - 32) * 5.0 / 9.0, None, n.dp)
        return add(c, exact(273.15))
    return scale(n, factor)
def menu(title, options):
    _count[0] = 0
    rule(title)
    for i in range(len(options)):
        print(str(i + 1) + " " + options[i])
    print("0 Exit")
    while True:
        try:
            v = ask("Choice? ")
        except Back:
            return 0
        if v.isdigit() and 0 <= int(v) <= len(options):
            return int(v)
def free_all():
    import sys
    import gc
    for k in list(sys.modules.keys()):
        if k[:2] == "ZZ":
            del sys.modules[k]
    gc.collect()
def _unload_since(before):
    import sys
    import gc
    for k in list(sys.modules.keys()):
        if k not in before:
            del sys.modules[k]
    gc.collect()
def run(title, options, handlers):
    while True:
        if 0 < JUMP[0] <= len(options):
            c = JUMP[0]
            JUMP[0] = 0
            _count[0] = 0
            rule(title + " " + str(c))
            out(options[c - 1])
        else:
            JUMP[0] = 0
            c = menu(title, options)
        if c == 0:
            free_all()
            return
        import sys
        before = list(sys.modules.keys())
        try:
            handlers[c - 1]()
        except Back:
            pass
        except ValueError as e:
            out("Error: " + str(e))
        except ZeroDivisionError:
            out("Error: division by zero")
        except Exception as e:
            out("Error: " + type(e).__name__ + " " + str(e))
            out("Check what you typed.")
        try:
            pause()
        except Back:
            pass
        _unload_since(before)
        if ONCE[0]:
            ONCE[0] = False
            free_all()
            return
