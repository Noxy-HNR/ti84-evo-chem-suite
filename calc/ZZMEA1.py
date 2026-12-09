def describe_sf(text):
    from ZZNUM1 import count_sf, parse_num
    n = parse_num(text)
    sf, dp = count_sf(text.strip().replace("\u1d07", "e"))
    rows = [text.strip() + ": " + str(sf) + " sig fig" + ("s" if sf != 1 else ""),
            "last sig digit: " + _places(dp)]
    t = text.strip()
    if "." not in t and "e" not in t.lower() and t.rstrip("0") != t:
        rows.append("trailing zeros, no point:")
        rows.append(" not significant")
    return n, rows
def _places(dp):
    if dp is None:
        return "exact"
    if dp > 0:
        return str(dp) + " decimal" + ("s" if dp != 1 else "")
    if dp == 0:
        return "ones place"
    return "10^" + str(-dp) + " place"
def to_sci(n):
    if n.v == 0:
        return "0"
    sf = n.sf or 4
    t = ("%." + str(sf - 1) + "e") % n.v
    m, e = t.split("e")
    return m + " x 10^" + str(int(e))
def _tokens(text):
    s = text.replace(" ", "").replace("\u1d07", "e")
    s = s.replace("x10^", "e").replace("*10^", "e").replace("X10^", "e")
    toks = []
    i = 0
    while i < len(s):
        c = s[i]
        if c in "+-*/()":
            toks.append(c)
            i += 1
            continue
        if c.isdigit() or c == ".":
            j = i
            while j < len(s) and (s[j].isdigit() or s[j] == "."):
                j += 1
            if j < len(s) and s[j] in "eE":
                k = j + 1
                if k < len(s) and s[k] in "+-":
                    k += 1
                if k < len(s) and s[k].isdigit():
                    j = k
                    while j < len(s) and s[j].isdigit():
                        j += 1
            toks.append(s[i:j])
            i = j
            continue
        raise ValueError("Unexpected " + c)
    return toks
class _Calc:
    def __init__(self, text):
        self.t = _tokens(text)
        self.i = 0
        self.steps = []
        if not self.t:
            raise ValueError("Type an expression")
    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None
    def take(self):
        tok = self.peek()
        if tok is None:
            raise ValueError("Expression ends early")
        self.i += 1
        return tok
    def expr(self):
        from ZZNUM1 import add, fnum, g, neg
        from ZZNUM2 import fdp
        a = self.term()
        while self.peek() in ("+", "-"):
            op = self.take()
            b = self.term()
            r = add(a, b if op == "+" else neg(b))
            self.steps.append(fnum(a) + " " + op + " " + fnum(b) + " = " +
                              g(r.v, 8) + " -> " + fdp(r.v, r.dp) +
                              " (" + _places(r.dp) + ")")
            a = r
        return a
    def term(self):
        from ZZNUM1 import fnum, g
        from ZZNUM2 import div, mul
        a = self.factor()
        while self.peek() in ("*", "/"):
            op = self.take()
            b = self.factor()
            r = mul(a, b) if op == "*" else div(a, b)
            self.steps.append(fnum(a) + " " + op + " " + fnum(b) + " = " +
                              g(r.v, 8) + " -> " + fnum(r) + " (" +
                              str(r.sf) + " sf)")
            a = r
        return a
    def factor(self):
        from ZZNUM1 import neg, parse_num
        tok = self.take()
        if tok == "-":
            return neg(self.factor())
        if tok == "+":
            return self.factor()
        if tok == "(":
            v = self.expr()
            if self.take() != ")":
                raise ValueError("Missing )")
            return v
        if tok in ")*/":
            raise ValueError("Misplaced " + tok)
        return parse_num(tok)
def sf_calc(text):
    c = _Calc(text)
    r = c.expr()
    if c.peek() is not None:
        raise ValueError("Extra input: " + c.peek())
    return r, c.steps
