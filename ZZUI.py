"""ZZUI.py -- shell input/output helpers for the exam-tool programs.

Uses only print() and input(), so the programs run in the Python
shell and never touch ti_draw. No side effects on import.

  out(text)       word-wrapped print, pausing every PAGE lines
  ask(prompt)     input(); typing q returns to the menu (raises Back)
  ask_num(...)    number with its significant figures (ZZFORM.Num)
  ask_qty(...)    number plus optional unit, e.g. 760 mmHg
  menu(...)       numbered menu, returns the choice (0 = exit)
"""

from ZZNUM import wrap, parse_num, Num, WIDTH, unit_info

PAGE = 9
_count = [0]
JUMP = [0]      # set by ASTART: open this menu item first
ONCE = [False]  # set by ASTART: return after that one item
KEEP = {}       # results a program keeps between menu items


class Back(Exception):
    pass


def out(text=""):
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
    t = "-- " + title + " " if title else ""
    while len(t) < WIDTH:
        t = t + "-"
    out(t[:WIDTH])


def ask(prompt):
    _count[0] = 0
    s = input(prompt).strip()
    if s in ("q", "Q"):
        raise Back()
    # the Evo's ^ key types **: read it as ^ (charges, x10^ powers)
    return s.replace("**", "^")


def chem(s):
    """Fix the case of a typed formula/equation (the Evo types
    lowercase): fe2(so4)3 -> Fe2(SO4)3. Shows the reading if the
    letters could be read two ways (co2: CO2, not Co2)."""
    from ZZELEM import fix_case
    t, amb = fix_case(s)
    if amb:
        out("Read as " + t)
    return t


def ask_f(prompt, eg=""):
    """Ask for a formula, ion or equation; eg is shown first."""
    if eg:
        out("e.g. " + eg)
    return chem(ask(prompt))


def ask_sym(prompt, eg=""):
    """Element symbols, capitalised: 'na, mg' -> 'Na Mg'."""
    if eg:
        out("e.g. " + eg)
    w = []
    for t in ask(prompt).replace(",", " ").split():
        if t == t.lower():
            k = 0
            while k < len(t) and not t[k].isalpha():
                k += 1
            t = t[:k] + t[k:k + 1].upper() + t[k + 1:]
        w.append(t)
    return " ".join(w)


def pause():
    _count[0] = 0
    input("  ...ENTER")


def ask_yes(prompt):
    s = ask(prompt + " (y/n) ")
    return s[:1] in ("y", "Y", "1")


def ask_num(prompt, blank_ok=False, unknown_ok=False):
    """Return a Num, None for blank (if allowed) or '?' (if allowed)."""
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
    """'760. mmHg' / '760mmHg' -> ('760.', 'mmhg')."""
    s = text.strip()
    i = 0
    while i < len(s) and (s[i].isdigit() or s[i] in ".-+eE\u1d07"):
        if s[i] in "eE\u1d07" and not (i + 1 < len(s) and (s[i + 1].isdigit() or s[i + 1] in "+-")):
            break
        i += 1
    return s[:i].strip(), s[i:].strip().replace(" ", "")


def ask_qty(prompt, dim, default, unknown_ok=False, blank_ok=False):
    """Number plus optional unit of dimension `dim` ('pres', 'vol',
    'mass', 'temp', 'amt', ...). Any SI prefix works: 101.3 kPa,
    145 mL, 5.24 mg, 50.0 C. Returns (Num in the base unit, unit typed)
    or '?' / None."""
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
        if d != dim and dim == "conc" and unit[-1:] == "m":
            unit = unit[:-1] + "M"
            factor, d = unit_info(unit)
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
    from ZZNUM import add, exact, scale
    if factor == "C":
        return add(n, exact(273.15))
    if factor == "F":
        c = Num((n.v - 32) * 5.0 / 9.0, None, n.dp)
        return add(c, exact(273.15))
    return scale(n, factor)


def menu(title, options):
    """Show a numbered menu. Returns 1..len(options), or 0 to exit."""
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
    """Unload every ZZ support file and collect garbage, so the next
    program starts with as much memory as possible."""
    import sys
    import gc
    for k in list(sys.modules.keys()):
        if k[:2] == "ZZ":
            del sys.modules[k]
    gc.collect()


def _unload_since(before):
    """Drop modules a menu item loaded, so the next item has the memory."""
    import sys
    import gc
    for k in list(sys.modules.keys()):
        if k not in before:
            del sys.modules[k]
    gc.collect()


def run(title, options, handlers):
    """Menu loop. Each handler runs until done or the user types q."""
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
            # never drop to a traceback mid-exam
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
