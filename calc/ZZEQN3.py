def balanced(text):
    from ZZEQN1 import parse_equation
    from ZZEQN2 import balance, check_balance, equation_text
    from ZZNUM2 import _gcd
    left, right = parse_equation(text)
    lf = [f for c, f in left]
    rf = [f for c, f in right]
    steps = []
    typed = [c for c, f in left] + [c for c, f in right]
    ok, unused = check_balance(left, right)
    if ok:
        coefs = typed
    else:
        coefs = balance(lf, rf)
    k = 0
    for c in coefs:
        k = _gcd(k, c)
    if not ok:
        coefs = [c // k for c in coefs]
    steps.append(equation_text(lf, rf, coefs))
    return lf, rf, coefs, steps
