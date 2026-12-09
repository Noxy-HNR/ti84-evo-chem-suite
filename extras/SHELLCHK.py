"""SHELLCHK.py -- run this FIRST after uploading the exam tools.

Answers the questions the desktop tests cannot:
  1. how wide and tall the shell is
  2. whether floats are double precision
  3. whether input() works and which symbols the keypad can type
  4. how much Python memory is free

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
# Every Python file stored on the Evo uses Python memory (about a third
# of its size), so free memory depends on what is stored.
try:
    import gc
    gc.collect()
    free = gc.mem_free()
    print("free now: " + str(free))
    if free < 70000:
        print("LOW. Delete old Python files")
        print("(ZZFORM, test files ZQ..),")
        print("keep only the calc/ set.")
    else:
        print("OK for the chem tools")
        print("(each needs under 50000).")
except Exception as e:
    print("gc not available: " + str(e))
print("Done. Report what you saw.")
