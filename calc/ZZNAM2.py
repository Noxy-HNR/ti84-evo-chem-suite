def name_any(formula):
    from ZZION3 import split_ionic
    from ZZION5 import ionic_name
    from ZZNAM1 import covalent_name, is_ionic
    if is_ionic(formula):
        return "ionic", ionic_name(formula)
    sp = split_ionic(formula)
    if sp and sp["cat"] == "H":
        return "molecular (acid)", ionic_name(formula)
    return "molecular", covalent_name(formula)
