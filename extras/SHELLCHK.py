"""SHELLCHK.py -- run this FIRST after uploading the exam tools.

Answers the questions the desktop tests cannot:
  1. how wide and tall the shell is
  2. whether floats are double precision
  3. whether input() works and which symbols the keypad can type
  4. how much memory is free, and how much each support file needs

Uses only print() and input(). Nothing here is needed afterwards.
"""

try:
    import gc
    gc.collect()
    print("FREE AT START: " + str(gc.mem_free()))
except Exception:
    pass
print("1234567890123456789012345678901234567890")
print("^ last digit fully visible = width")
for i in range(2, 14):
    print("line " + str(i))
print("Lowest line number you can see")
print("without scrolling = height.")
input("ENTER to continue ")

print("")
print("== floats ==")
double = (1.0 + 1e-12) != 1.0
print("double precision: " + ("yes" if double else "NO (single)"))
print("1/3 = " + repr(1.0 / 3.0))

print("")
print("== typing ==")
want = "^#~%[]:=->()"
print("Symbols missing on keys? Try")
print("the  a A #  soft key menu.")
got = input("Type ^#~%[]:=->() : ")
print("you typed: " + got)
for ch in want:
    if ch not in got:
        print("  could not type: " + ch)
got = input("Type Fe2(CO3)3 : ")
print("you typed: " + got)
print("lowercase ok: " + ("yes" if "e" in got else "NO"))

print("")
print("== memory ==")
# Loads each support file on its own (then unloads it) and reports how
# much memory it took. Write down the numbers, or photograph the screen.
import sys
try:
    import gc
    gc.collect()
    free0 = gc.mem_free()
    print("free: " + str(free0))
except Exception as e:
    gc = None
    free0 = 0
    print("gc not available: " + str(e))
MODS = ("ZZNUM", "ZZELEM", "ZZUI", "ZZGASL", "ZZSTO", "ZZEQN", "ZZION",
        "ZZQN", "ZZCHEM", "ZZATOM", "ZZBOND", "ZZRXN", "ZZTHERM",
        "ZZHEAT", "ZZMEAS", "ZZMENU")
worst = 0
n = 0
for m in MODS:
    before = list(sys.modules.keys())
    try:
        __import__(m)
        used = (free0 - gc.mem_free()) if gc else 0
        if used > worst:
            worst = used
        line = m + " ok, uses " + str(used)
    except MemoryError:
        line = m + " OUT OF MEMORY"
    except ImportError:
        line = m + " not on calc"
    except Exception as e:
        line = m + " " + type(e).__name__
    for k in list(sys.modules.keys()):
        if k not in before:
            del sys.modules[k]
    if gc:
        gc.collect()
    print(line)
    n += 1
    if n % 8 == 0:
        input("  ...ENTER")
print("largest load: " + str(worst))
print("free at start: " + str(free0))
print("Done. Report what you saw.")
