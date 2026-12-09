import math
def mb_ratio(M_gmol, T, v):
    from ZZGAS1 import R_SI, _shape
    from ZZNUM1 import g
    vmp = math.sqrt(2 * R_SI * T / (M_gmol / 1000.0))
    r = _shape(v / vmp)
    return r, ["f(v)/f(vmp) = " + g(r, 4)]
def graham(M1, M2):
    from ZZNUM1 import g
    r = math.sqrt(M2 / M1)
    return r, ["rate1/rate2 = sqrt(M2/M1)", "  = " + g(r, 4)]
def rms_solve(v, T, M_gmol):
    from ZZGAS1 import R_SI, _one_unknown
    from ZZNUM1 import g
    _one_unknown((v, T, M_gmol))
    if v is None:
        M = M_gmol / 1000.0
        r = math.sqrt(3 * R_SI * T / M)
        st = ["v = sqrt(3RT/M)",
              "  = sqrt(3 x 8.31446 x " + g(T, 5) + " / " + g(M, 5) + ")",
              "  = " + ("%.1f" % r) + " m/s"]
        name = "v"
    elif T is None:
        r = v * v * (M_gmol / 1000.0) / (3 * R_SI)
        T = r
        st = ["T = v^2 M / 3R", "  = " + g(r, 5) + " K", "  = " + g(r - 273.15, 5) + " C"]
        name = "T"
    else:
        r = 3 * R_SI * T / (v * v) * 1000.0
        st = ["M = 3RT / v^2", "  = " + g(r, 5) + " g/mol"]
        name = "M"
    if T is not None:
        st.append("KE avg = 3/2 RT = " + g(1.5 * R_SI * T, 4) + " J/mol")
    return name, r, st
