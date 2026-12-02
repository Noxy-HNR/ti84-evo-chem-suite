"""ZZNAME.py -- support module for MOLAR: binary covalent names,
covalent name -> formula, ionic vs molecular, and the ionic compound
two main-group elements form.

Never run this file by itself. No side effects on import.
"""

from ZZFORM import (parse_formula, is_metal, zof, group_z, split_ionic,
                    ionic_formula, ionic_name)

PREFIX = ("", "mono", "di", "tri", "tetra", "penta", "hexa", "hepta",
          "octa", "nona", "deca")

# symbol|element name|root for the -ide name
NONMETALS = ("H|hydrogen|hydr", "B|boron|bor", "C|carbon|carb",
             "N|nitrogen|nitr", "O|oxygen|ox", "F|fluorine|fluor",
             "Si|silicon|silic", "P|phosphorus|phosph", "S|sulfur|sulf",
             "Cl|chlorine|chlor", "As|arsenic|arsen", "Se|selenium|selen",
             "Br|bromine|brom", "Te|tellurium|tellur", "I|iodine|iod",
             "Kr|krypton|krypt", "Xe|xenon|xen")


def _nm(sym):
    for row in NONMETALS:
        s, name, root = row.split("|")
        if s == sym:
            return name, root
    return None


def _join(prefix, word):
    """Drop the prefix's final a/o before a vowel: monoxide, pentoxide."""
    if prefix and prefix[-1] in "ao" and word[:1] in "ao":
        return prefix[:-1] + word
    return prefix + word


def is_ionic(formula):
    """True when the compound has a metal or NH4+."""
    counts, ch = parse_formula(formula)
    for sym, n in counts:
        if is_metal(sym):
            return True
    return "NH4" in formula


def covalent_name(formula):
    """N2O4 -> dinitrogen tetroxide. None if not binary nonmetal."""
    counts, ch = parse_formula(formula)
    if ch or len(counts) != 2:
        return None
    (a, na), (b, nb) = counts
    ra = _nm(a)
    rb = _nm(b)
    if not ra or not rb or na > 10 or nb > 10:
        return None
    first = ra[0] if na == 1 else _join(PREFIX[na], ra[0])
    second = _join(PREFIX[nb], rb[1] + "ide")
    return first + " " + second


def _strip_prefix(word, names):
    """'pentoxide' with names list -> (5, symbol) or None."""
    best = None
    for n in range(1, 11):
        p = PREFIX[n]
        for cut in (p, p[:-1]):
            if cut and word[:len(cut)] == cut:
                rest = word[len(cut):]
                for sym, nm in names:
                    if rest == nm and (best is None or len(cut) > best[2]):
                        best = (n, sym, len(cut))
    for sym, nm in names:
        if word == nm and best is None:
            best = (1, sym, 0)
    return best


def formula_from_name(name):
    """'dinitrogen pentoxide' -> 'N2O5'."""
    words = name.strip().lower().split()
    if len(words) != 2:
        raise ValueError("Two words, e.g. sulfur dioxide")
    firsts = []
    seconds = []
    for row in NONMETALS:
        s, nm, root = row.split("|")
        firsts.append((s, nm))
        seconds.append((s, root + "ide"))
    a = _strip_prefix(words[0], firsts)
    b = _strip_prefix(words[1], seconds)
    if not a:
        raise ValueError("Unknown: " + words[0])
    if not b:
        raise ValueError("Unknown: " + words[1])
    return (a[1] + (str(a[0]) if a[0] > 1 else "") +
            b[1] + (str(b[0]) if b[0] > 1 else ""))


def name_any(formula):
    """-> (kind text, name or None)."""
    if is_ionic(formula):
        return "ionic", ionic_name(formula)
    sp = split_ionic(formula)
    if sp and sp["cat"] == "H":
        return "molecular (acid)", ionic_name(formula)
    return "molecular", covalent_name(formula)


def main_group_charge(sym):
    """Usual ion charge of a main-group element, or None."""
    z = zof(sym)
    if not z:
        raise ValueError("Unknown element " + sym)
    gr = group_z(z)
    if gr in (1, 2):
        return gr
    if gr == 13 and sym != "B":
        return 3
    if gr in (15, 16, 17) and not is_metal(sym):
        return gr - 18
    return None


def element_pair(a, b):
    """Compound of a metal and a nonmetal: Mg + N -> Mg3N2.
    Returns (formula, name, steps)."""
    qa = main_group_charge(a)
    qb = main_group_charge(b)
    if qa is None or qb is None:
        raise ValueError("Give ions for that pair")
    if qa < 0 < qb:
        a, b, qa, qb = b, a, qb, qa
    if not (qa > 0 > qb):
        raise ValueError("Need a metal + nonmetal")
    cat = a + "^" + str(qa) + "+"
    an = b + "^" + str(-qb) + "-"
    formula, name, steps = ionic_formula(cat, an)
    return formula, name, [a + " group -> " + a + "^" + str(qa) + "+",
                           b + " group -> " + b + "^" + str(-qb) + "-"] + steps
