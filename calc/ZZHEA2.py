def transfer(m1, c1, t1, m2, c2, t2, tf):
    from ZZNUM1 import Num, add, fmt, fnum, g
    from ZZNUM2 import div, fdp, mul
    names = ("m1", "c1", "T1", "m2", "c2", "T2", "Tf")
    vals = [m1, c1, t1, m2, c2, t2, tf]
    miss = [names[i] for i in range(7) if vals[i] is None]
    if len(miss) != 1:
        raise ValueError("Mark exactly one value x")
    k = miss[0]
    steps = ["q1 + q2 = 0  (heat lost = gained)"]
    if k == "Tf":
        C1 = mul(m1, c1)
        C2 = mul(m2, c2)
        v = (C1.v * t1.v + C2.v * t2.v) / (C1.v + C2.v)
        dp = min([x.dp for x in (t1, t2) if x.dp is not None] or [2])
        r = Num(v, None, dp)
        steps += ["m1c1 = " + g(C1.v, 4) + " J/C",
                  "m2c2 = " + g(C2.v, 4) + " J/C",
                  "Tf = (m1c1T1 + m2c2T2)",
                  "     / (m1c1 + m2c2)",
                  "   = " + fdp(r.v, r.dp) + " C"]
        return k, r, steps
    if k in ("m1", "c1", "T1"):
        known = (m2, c2, t2)
        part = (m1, c1, t1)
        a, b = "2", "1"
    else:
        known = (m1, c1, t1)
        part = (m2, c2, t2)
        a, b = "1", "2"
    dtk = _dt(tf, known[2])
    qk = mul(known[0], known[1], dtk)
    steps += ["dT" + a + " = " + fdp(tf.v, tf.dp) + " - " + fdp(known[2].v, known[2].dp) + " = " + fdp(dtk.v, dtk.dp),
              "q" + a + " = " + fnum(known[0]) + " x " + fnum(known[1]) + " x " + fdp(dtk.v, dtk.dp),
              "   = " + fnum(qk) + " J",
              "q" + b + " = -q" + a + " = " + fmt(-qk.v, qk.sf) + " J"]
    qo = Num(-qk.v, qk.sf)
    if k[0] == "T":
        dto = div(qo, mul(part[0], part[1]))
        steps.append("dT" + b + " = q" + b + "/(m" + b + "c" + b + ") = " + fnum(dto))
        ti = add(tf, Num(-dto.v, dto.sf))
        steps.append(k + " = Tf - dT" + b + " = " + fdp(ti.v, ti.dp) + " C")
        return k, ti, steps
    dto = _dt(tf, part[2])
    if k[0] == "m":
        r = div(qo, mul(part[1], dto))
        steps.append(k + " = q" + b + "/(c dT) = " + fnum(r) + " g")
    else:
        r = div(qo, mul(part[0], dto))
        steps.append(k + " = q" + b + "/(m dT) = " + fnum(r) + " J/g C")
    return k, r, steps
def transfer_dt(m1, c1, t1, m2, c2, d2, tf):
    from ZZNUM1 import Num, add, fnum
    from ZZNUM2 import div, fdp, mul
    q2 = mul(m2, c2, d2)
    q1 = Num(-q2.v, q2.sf)
    d1 = div(q1, mul(m1, c1))
    steps = ["q2 = m2 c2 dT2",
             "   = " + fnum(m2) + " x " + fnum(c2) + " x " + fdp(d2.v, d2.dp),
             "   = " + fnum(q2) + " J",
             "q1 = -q2 = " + fnum(q1) + " J",
             "dT1 = q1/(m1c1) = " + fnum(d1) + " C"]
    t1_out = None
    tf_out = None
    if tf is not None:
        t1_out = add(tf, Num(-d1.v, d1.sf))
        steps.append("T1 = Tf - dT1 = " + fdp(t1_out.v, t1_out.dp) + " C")
    elif t1 is not None:
        tf_out = add(t1, d1)
        steps.append("Tf = T1 + dT1 = " + fdp(tf_out.v, tf_out.dp) + " C")
    else:
        steps.append("Give Tf (or T1) for a temperature")
    return d1, t1_out, tf_out, steps
def _dt(tf, ti):
    from ZZNUM1 import add, neg
    return add(tf, neg(ti))
def coffee_cup(m, c, ti, tf, mol):
    from ZZNUM1 import Num, fmt, fnum
    from ZZNUM2 import div, fdp, mul
    dt = _dt(tf, ti)
    qs = mul(m, c, dt)
    qr = Num(-qs.v, qs.sf)
    dh = div(Num(qr.v / 1000.0, qr.sf), mol)
    steps = ["dT = " + fdp(dt.v, dt.dp) + " C",
             "q soln = m c dT = " + fnum(qs) + " J",
             "q rxn = -q soln = " + fnum(qr) + " J",
             "dH = q rxn / n",
             "   = " + fmt(qr.v / 1000.0, qr.sf) + " kJ / " + fnum(mol),
             "   = " + fnum(dh) + " kJ/mol"]
    return dh, steps
def phase_change(mass, formula, dh_kj):
    from ZZELE2 import molar_mass
    from ZZNUM1 import exact, fnum, g
    from ZZNUM2 import div, mul
    mm, unused = molar_mass(formula)
    n = div(mass, exact(mm))
    q = mul(n, dh_kj)
    return q, ["n = " + fnum(mass) + " g / " + g(mm, 6) + " = " + g(n.v, 4) + " mol",
               "q = n dH = " + g(n.v, 4) + " x " + fnum(dh_kj),
               "  = " + fnum(q) + " kJ"]
