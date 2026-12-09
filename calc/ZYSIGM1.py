def do_condensed():
 from ZZBON5 import analyze_condensed
 from ZZUI import ask_f,lines,out
 out("e.g. ch3ch2c#n, ch3c(=o)oh")
 s=ask_f("Structure? ")
 res,st=analyze_condensed(s)
 lines(st)
 if res["warn"]:
  out("Check the structure typed:")
  out(" C needs 4 bonds, N 3, O 2.")
def do_formula():
 from ZZBON5 import sigma_pi_formula
 from ZZUI import ask_f,ask_int,lines,out
 out("Formula + ring count.")
 out("Benzene ring counts as 1.")
 f=ask_f("Formula? ","c6h6")
 r=ask_int("Rings? ",0,20)
 res,st=sigma_pi_formula(f,r)
 lines(st)
