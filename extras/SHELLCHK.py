"""SHELLCHK.py -- run this FIRST after uploading the exam tools.

Answers the questions the desktop tests cannot:
  1. how wide and tall the shell is
  2. whether floats are double precision
  3. whether input() works and which symbols the keypad can type
  4. how much memory is free, and whether ZZFORM loads

Uses only print() and input(). Nothing here is needed afterwards.
"""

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
try:
    import gc
    gc.collect()
    print("free before: " + str(gc.mem_free()))
except Exception as e:
    print("gc not available: " + str(e))
try:
    import ZZFORM
    print("ZZFORM loaded ok")
    print("Fe2(CO3)3 = " + ("%.2f" % ZZFORM.molar_mass("Fe2(CO3)3")[0]))
    try:
        import gc
        gc.collect()
        print("free after: " + str(gc.mem_free()))
    except Exception:
        pass
except MemoryError:
    print("ZZFORM: OUT OF MEMORY")
except Exception as e:
    print("ZZFORM failed: " + str(e))
print("Done. Report what you saw.")
