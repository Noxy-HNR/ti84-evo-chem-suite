import math
WIDTH = 32
def wrap(text, width=WIDTH):
    out = []
    for raw in text.split("\n"):
        body = raw.lstrip(" ")
        indent = raw[:min(4, len(raw) - len(body))]
        line = indent
        for word in body.split(" "):
            while len(word) > width:
                if line.strip():
                    out.append(line)
                line = ""
                out.append(word[:width])
                word = word[width:]
            if not line.strip():
                line = line + word
            elif len(line) + 1 + len(word) <= width:
                line = line + " " + word
            else:
                out.append(line)
                line = word
        out.append(line)
    return out
def _mag(v):
    if v == 0:
        return 0
    a = abs(v)
    e = int(math.floor(math.log10(a)))
    if 10.0 ** (e + 1) <= a:
        e += 1
    elif 10.0 ** e > a:
        e -= 1
    return e
def fmt(x, sf=4):
    if sf is None:
        sf = 4
    if sf < 1:
        sf = 1
    if x == 0:
        return "0"
    sign = "-" if x < 0 else ""
    a = abs(x) * (1 + 1e-12)
    e = _mag(a)
    m = round(a / (10.0 ** e), sf - 1)
    if m >= 10:
        m = m / 10.0
        e += 1
    if e >= 6 or e < -3 or e >= sf:
        digits = ("%." + str(sf - 1) + "f") % m
        return sign + digits + "e" + str(e)
    decimals = sf - 1 - e
    if decimals < 0:
        decimals = 0
    text = ("%." + str(decimals) + "f") % (m * 10.0 ** e)
    if decimals == 0 and e == sf - 1 and text[-1:] == "0":
        text = text + "."
    return sign + text
class Num:
    def __init__(self, v, sf=None, dp=None):
        self.v = float(v)
        self.sf = sf
        self.dp = dp
        if sf is not None and dp is None:
            self.dp = _dp_from_sf(self.v, sf)
        if dp is not None and sf is None:
            self.sf = _sf_from_dp(self.v, dp)
def _dp_from_sf(v, sf):
    return sf - 1 - _mag(v)
def _sf_from_dp(v, dp):
    sf = _mag(v) + 1 + dp
    if sf < 1:
        sf = 1
    return sf
def count_sf(text):
    s = text.strip()
    if s[:1] in "+-":
        s = s[1:]
    exp = 0
    for mark in ("e", "E", "\u1d07"):
        if mark in s:
            s, e = s.split(mark, 1)
            exp = int(e)
            break
    if "." in s:
        whole, frac = s.split(".", 1)
        digits = (whole + frac).lstrip("0")
        sf = len(digits)
        if sf == 0:
            sf = 1
        dp = len(frac) - exp
    else:
        digits = s.lstrip("0")
        stripped = digits.rstrip("0")
        sf = len(stripped)
        if sf == 0:
            sf = 1
        dp = -(len(digits) - len(stripped)) - exp
    return sf, dp
def parse_num(text):
    s = text.strip().replace("\u1d07", "e").replace("E", "e")
    if not s:
        raise ValueError("Enter a number.")
    try:
        v = float(s)
    except ValueError:
        raise ValueError("Not a number: " + text)
    if v != v or abs(v) > 1e300:
        raise ValueError("Number too large: " + text)
    sf, dp = count_sf(s)
    return Num(v, sf, dp)
def g(x, n=5):
    return fmt(x, n)
def exact(v):
    return Num(v)
def fnum(n):
    return fmt(n.v, n.sf)
def add(*nums):
    v = 0.0
    dp = None
    for n in nums:
        v += n.v
        if n.dp is not None and (dp is None or n.dp < dp):
            dp = n.dp
    if dp is None:
        return Num(v)
    return Num(v, None, dp)
def neg(n):
    return Num(-n.v, n.sf, n.dp)
