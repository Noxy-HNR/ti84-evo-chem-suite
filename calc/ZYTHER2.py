def do_manual():
 from ZZEQN3 import balanced
 from ZZNUM2 import parse_table
 from ZZTHE1 import reaction
 from ZZUI import ask,ask_f,lines,out
 out("dH from your own dHf values")
 out("Equation, then each dHf.")
 eq=ask_f("Equation? ","c(s) + o2(g) : co2(g)")
 lf,rf,coefs,steps=balanced(eq)
 lines(steps)
 vals={}
 for sp in lf+rf:
  while True:
   t=ask("dHf "+sp+"? ")
   try:
    vals[sp]=parse_table(t)
    break
   except ValueError:
    out("Enter a number (0 for elements)")
 tot,st=reaction(lf,rf,coefs,vals,"dH")
 lines(st)
def do_formation():
 from ZZNUM2 import fdp
 from ZZTHE1 import find
 from ZZTHE2 import formation
 from ZZUI import ask_f,lines,out
 out("Formula + state")
 eq,notes=formation(ask_f("Compound? ","c2h5oh(l)"))
 out(eq)
 lines(notes)
 sp=eq.split("-> ")[1]
 rows=find(sp)
 if rows and rows[0][1]is not None:
  h=rows[0][1]
  out("dHf = "+fdp(h.v,h.dp)+" kJ/mol")
def do_hess():
 from ZZHES2 import solve as hess_solve
 from ZZUI import ask_f,ask_num,lines,out
 out("Target, then steps + dH")
 out("1/2 o2 ok; blank step ends")
 target=ask_f("Target? ","c(s) + 2h2(g) : ch4(g)")
 steps=[]
 while True:
  t=ask_f("Step "+str(len(steps)+1)+"? ")
  if not t:
   break
  dh=ask_num("  dH (kJ)? ")
  steps.append((t,dh))
 mult,total,st=hess_solve(target,steps)
 lines(st)
def do_qmass():
 from ZZELE2 import strip_state
 from ZZELE3 import molar_mass
 from ZZEQN1 import parse_equation
 from ZZEQN2 import check_balance
 from ZZNUM1 import Num,exact,fnum,g
 from ZZNUM2 import div,mul
 from ZZUI import ask_f,ask_num,out
 out("q from dH and a mass")
 out("Equation as given, then dH")
 eq=ask_f("Equation? ","2h2 + o2 : 2h2o")
 left,right=parse_equation(eq)
 ok,rows=check_balance(left,right)
 if not ok:
  out("! not balanced as typed")
 dh=ask_num("dH rxn (kJ)? ")
 lf=[f for c,f in left]
 rf=[f for c,f in right]
 coefs=[c for c,f in left+right]
 names=[strip_state(f)[0]for f in lf+rf]
 key=strip_state(ask_f("Species with a mass? "))[0]
 if key not in names:
  raise ValueError("Not in the equation")
 i=names.index(key)
 mm,unused=molar_mass(key)
 per=Num(dh.v/coefs[i],dh.sf)
 out("dH per mol "+key+" = "+fnum(per)+" kJ")
 m=ask_num("grams (x = find)? ",unknown_ok=True)
 if m=="?":
  q=ask_num("q (kJ)? ")
  mol=div(Num(abs(q.v),q.sf),Num(abs(per.v),per.sf))
  out("heat "+("released" if per.v<0 else "absorbed")+" (sign of dH)")
  grams=mul(mol,exact(mm))
  out("n = q/dH = "+g(mol.v,4)+" mol")
  out("m = "+fnum(grams)+" g "+key)
  return
 mol=div(m,exact(mm))
 q=mul(mol,per)
 out(fnum(m)+" g / "+g(mm,6)+" = "+g(mol.v,4)+" mol")
 out("q = "+g(mol.v,4)+" x "+fnum(per))
 out("  = "+fnum(q)+" kJ")
 out("("+("released" if q.v<0 else "absorbed")+")")
