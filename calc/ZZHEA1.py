def q_heat(m, c, dt):
    from ZZNUM1 import fnum
    from ZZNUM2 import fdp, mul
    q = mul(m, c, dt)
    return q, ["q = m c dT",
               "  = " + fnum(m) + " x " + fnum(c) + " x " + fdp(dt.v, dt.dp),
               "  = " + fnum(q) + " J"]
def solve_q(q, m, c, dt):
    from ZZNUM1 import fnum
    from ZZNUM2 import div, mul
    vals = [q, m, c, dt]
    if len([v for v in vals if v is None]) != 1:
        raise ValueError("Mark exactly one value x")
    if q is None:
        r, st = q_heat(m, c, dt)
        return "q", r, st
    if m is None:
        r = div(q, mul(c, dt))
        return "m", r, ["m = q / (c dT) = " + fnum(r) + " g"]
    if c is None:
        r = div(q, mul(m, dt))
        return "c", r, ["c = q / (m dT) = " + fnum(r) + " J/g C"]
    r = div(q, mul(m, c))
    return "dT", r, ["dT = q / (m c) = " + fnum(r) + " C"]
PHASE = (
    "acetic acid|CH3CO2H|17.0|117.9|2.053|11.73|23.7",
    "aluminum|Al|660.323|2519|0.897|10.71|294",
    "ammonia|NH3|-77.65|-33.33|35.1|5.66|23.33",
    "argon|Ar|-189.34|-185.848|0.52|1.18|6.43",
    "benzene|C6H6|5.538|80.08|1.741|9.87|30.72",
    "benzonitrile|C6H5CN|-12.82|191|1.602|9.1|45.9",
    "biphenyl|C12H10|68.93|255.2|1.287|18.57|x",
    "butane|C4H10|-138.2|-0.5|x|4.66|22.44",
    "carbon dioxide|CO2|-56.561|-78.464|0.843|9.02|16.7",
    "carbon disulfide|CS2|-111.7|46.2|1.003|4.39|26.74",
    "carbon tetrachloride|CCl4|-22.8|76.7|0.85|2.56|29.82",
    "chloroform|CHCl3|-63.3|61.2|0.957|9.5|29.24",
    "copper|Cu|1084.62|2560|0.385|13.26|x",
    "cyclohexane|C6H12|6.7|80.7|1.841|2.68|29.97",
    "diamond|C|4440|x|0.51|x|x",
    "dibenzyl ether|(C6H5CH2)2O|1.8|298|x|x|45.6",
    "diethyl ether|(CH3CH2)2O|-116.22|34.4|2.369|7.19|26.52",
    "ethanol|CH3CH2OH|-114.14|78.24|2.438|4.931|38.56",
    "ethylene glycol|(CH2OH)2|-13.0|197.5|2.394|9.96|50.5",
    "formamide|NH2COH|2.57|217|2.389|8.44|60.2",
    "gold|Au|1064.18|2836|0.129|12.55|324",
    "graphite|C|4489|3825|0.709|117.4|x",
    "hexane|C6H14|-95.27|68.72|2.27|13.08|28.85",
    "hydrogen|H2|-259.16|-252.879|14.304|0.12|0.9",
    "iron|Fe|1538|2861|0.449|13.81|x",
    "lead|Pb|327.462|1749|0.13|4.774|179.5",
    "mercury|Hg|-38.829|356.619|0.14|2.295|59.11",
    "methane|CH4|-182.475|-161.5|2.23|0.94|8.19",
    "methanol|CH3OH|-97.5|64.5|2.531|3.215|35.21",
    "naphthalene|C10H8|80.22|218|1.293|19.01|43.2",
    "nitrogen|N2|-210|-195.795|1.04|0.71|5.57",
    "octane|C8H18|-56.73|125.62|2.229|20.73|34.41",
    "oxygen|O2|-218.79|-182.962|0.918|0.44|6.82",
    "sodium chloride|NaCl|802.018|1465|0.864|28.16|x",
    "sulfur hexafluoride|SF6|-49.596|-63.8|0.664|5.02|x",
    "trichlorosilane|SiHCl3|-128.2|33|0.56|x|x",
    "water|H2O|0|99.974|4.184|6.01|40.65",
)
FIELDS = ("name", "formula", "Tm", "Tb", "c", "Hfus", "Hvap")
def _num(t):
    from ZZNUM1 import parse_num
    return None if t == "x" else parse_num(t)
def _comp(f):
    from ZZELE2 import parse_formula
    counts, ch = parse_formula(f)
    return sorted([(s, n) for s, n in counts])
def find(text):
    q = text.strip()
    low = q.lower()
    try:
        want = _comp(q)
    except ValueError:
        want = None
    out = []
    for row in PHASE:
        parts = row.split("|")
        hit = parts[0] == low or (len(low) >= 4 and parts[0][:len(low)] == low)
        if not hit and want is not None:
            try:
                hit = _comp(parts[1]) == want
            except ValueError:
                hit = False
        if hit:
            d = {"name": parts[0], "formula": parts[1]}
            for k in range(2, 7):
                d[FIELDS[k]] = _num(parts[k])
            out.append(d)
    return out
