_EL = (
    "H 1.008 2.20 He 4.0026 0 Li 6.94 0.98 Be 9.0122 1.57 B 10.81 "
    "2.04 C 12.011 2.55 N 14.007 3.04 O 15.999 3.44 F 18.998 3.98 "
    "Ne 20.18 0 Na 22.99 0.93 Mg 24.305 1.31 Al 26.982 1.61 Si "
    "28.085 1.90 P 30.974 2.19 S 32.06 2.58 Cl 35.45 3.16 Ar 39.948 "
    "0 K 39.098 0.82 Ca 40.078 1.00 Sc 44.956 1.36 Ti 47.867 1.54 V "
    "50.942 1.63 Cr 51.996 1.66 Mn 54.938 1.55 Fe 55.845 1.83 Co "
    "58.933 1.88 Ni 58.693 1.91 Cu 63.546 1.90 Zn 65.38 1.65 Ga "
    "69.723 1.81 Ge 72.63 2.01 As 74.922 2.18 Se 78.971 2.55 Br "
    "79.904 2.96 Kr 83.798 3.00 Rb 85.468 0.82 Sr 87.62 0.95 Y "
    "88.906 1.22 Zr 91.224 1.33 Nb 92.906 1.6 Mo 95.95 2.16 Tc 98.0 "
    "1.9 Ru 101.07 2.2 Rh 102.91 2.28 Pd 106.42 2.20 Ag 107.87 1.93 "
    "Cd 112.41 1.69 In 114.82 1.78 Sn 118.71 1.96 Sb 121.76 2.05 Te "
    "127.6 2.1 I 126.9 2.66 Xe 131.29 2.60 Cs 132.91 0.79 Ba 137.33 "
    "0.89 La 138.91 1.10 Ce 140.12 1.12 Pr 140.91 1.13 Nd 144.24 "
    "1.14 Pm 145.0 0 Sm 150.36 1.17 Eu 151.96 0 Gd 157.25 1.20 Tb "
    "158.93 0 Dy 162.5 1.22 Ho 164.93 1.23 Er 167.26 1.24 Tm 168.93 "
    "1.25 Yb 173.05 0 Lu 174.97 1.27 Hf 178.49 1.3 Ta 180.95 1.5 W "
    "183.84 2.36 Re 186.21 1.9 Os 190.23 2.2 Ir 192.22 2.20 Pt "
    "195.08 2.28 Au 196.97 2.54 Hg 200.59 2.00 Tl 204.38 1.62 Pb "
    "207.2 1.87 Bi 208.98 2.02 Po 209.0 2.0 At 210.0 2.2 Rn 222.0 "
    "2.2 Fr 223.0 0.7 Ra 226.0 0.9 Ac 227.0 1.1 Th 232.04 1.3 Pa "
    "231.04 1.5 U 238.03 1.38 Np 237.0 1.36 Pu 244.0 1.28 Am 243.0 "
    "1.13 Cm 247.0 1.28 Bk 247.0 0 Cf 251.0 0 Es 252.0 0 Fm 257.0 0 "
    "Md 258.0 0 No 259.0 0 Lr 262.0 0 Rf 267.0 0 Db 270.0 0 Sg "
    "269.0 0 Bh 270.0 0 Hs 270.0 0 Mt 278.0 0 Ds 281.0 0 Rg 282.0 0 "
    "Cn 285.0 0 Nh 286.0 0 Fl 289.0 0 Mc 290.0 0 Lv 293.0 0 Ts "
    "294.0 0 Og 294.0 0 "
)
_SYM = []
_MASS = []
_EN = []
def _load():
    if _SYM:
        return
    w = _EL.split()
    i = 0
    while i < len(w):
        _SYM.append(w[i])
        _MASS.append(float(w[i + 1]))
        _EN.append(float(w[i + 2]))
        i += 3
def zof(sym):
    _load()
    for i in range(len(_SYM)):
        if _SYM[i] == sym:
            return i + 1
    return 0
def split_charge(text):
    s = text.strip()
    if "^" in s:
        base, ch = s.split("^", 1)
        ch = ch.strip()
        if not ch:
            raise ValueError("Charge missing after ^")
        if ch[0] in "+-":
            sign = ch[0]
            mag = ch[1:]
        else:
            sign = ch[-1]
            mag = ch[:-1]
        if sign not in "+-":
            raise ValueError("Charge needs + or -")
        n = int(mag) if mag else 1
        return base.strip(), (n if sign == "+" else -n)
    if s[-1:] in "+-" and len(s) > 1:
        from ZZION2 import parse_ion
        return parse_ion(s)
    return s, 0
def _read_int(s, i):
    j = i
    while j < len(s) and s[j].isdigit():
        j += 1
    if j == i:
        return 1, i
    return int(s[i:j]), j
STATES = ("(aq)", "(s)", "(l)", "(g)")
def strip_state(text):
    s = text.strip()
    for st in STATES:
        if s[-len(st):] == st:
            return s[:-len(st)].strip(), st
    return s, ""
def _addc(counts, sym, n):
    for item in counts:
        if item[0] == sym:
            item[1] += n
            return
    counts.append([sym, n])
