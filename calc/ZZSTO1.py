def _tokens(text):
    out = []
    s = text.replace(",", " ").strip()
    i = 0
    while i < len(s):
        while i < len(s) and s[i] == " ":
            i += 1
        j = i
        while j < len(s) and (s[j].isdigit() or s[j] in ".-+"):
            j += 1
        if j < len(s) and s[j] in "eE" and j + 1 < len(s) and (
                s[j + 1].isdigit() or s[j + 1] in "+-"):
            j += 1
            while j < len(s) and (s[j].isdigit() or s[j] in "+-"):
                j += 1
        num = s[i:j]
        while j < len(s) and s[j] == " ":
            j += 1
        k = j
        while k < len(s) and not (s[k].isdigit() or s[k] in ".") and s[k] != " ":
            k += 1
        unit = s[j:k]
        if not num:
            raise ValueError("Expected a number near " + s[i:i + 6])
        out.append((num, unit))
        i = k
    return out
def amount_to_mol(text, formula):
    from ZZELE2 import molar_mass
    from ZZNUM1 import exact, fnum, g, parse_num
    from ZZNUM2 import div, mul
    from ZZNUM3 import scale, unit_info
    toks = _tokens(text)
    mass = None
    mol = None
    vol = None
    molar = None
    mass_note = None
    for num, unit in toks:
        n = parse_num(num)
        if unit.lower() == "mol/l":
            unit = "M"
        f, dim = unit_info(unit) if unit else (1.0, "mass")
        if dim == "conc":
            molar = scale(n, f)
        elif dim == "mass":
            mass = scale(n, f)
            if unit and unit != "g":
                mass_note = num + " " + unit
        elif dim == "amt":
            mol = scale(n, f)
        elif dim == "vol":
            vol = scale(n, f)
        else:
            raise ValueError("Use mass, mol, volume or M")
    steps = []
    if mol is not None:
        steps.append(formula + ": " + fnum(mol) + " mol")
        return mol, steps
    if vol is not None and molar is not None:
        mol = mul(vol, molar)
        steps.append(formula + ": " + g(vol.v, 4) + " L x " + fnum(molar) + " M")
        steps.append("  = " + g(mol.v, 5) + " mol")
        return mol, steps
    if mass is not None:
        mm, unused = molar_mass(formula)
        mol = div(mass, exact(mm))
        if mass_note:
            steps.append(mass_note + " = " + fnum(mass) + " g")
        steps.append(formula + ": " + fnum(mass) + " g / " + g(mm, 6))
        steps.append("  = " + g(mol.v, 5) + " mol")
        return mol, steps
    raise ValueError("Give g, mol, or L/mL with M")
