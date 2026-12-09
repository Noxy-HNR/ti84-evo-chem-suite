def do_analyze():
 from ZZATO3 import analyze
 from ZZUI import ask_f,lines
 f=ask_f("Formula? ","xef4, so4^2-, ch2o")
 res,v,rows=analyze(f)
 lines(rows)
def do_forms():
 from ZZATO1 import form_text,lewis_options
 from ZZNUM2 import signed
 from ZZUI import ask_f,out
 f=ask_f("Formula? ","no3-, o3")
 res=lewis_options(f)
 out("Octet-first forms, best 1st:")
 out("FC order: center, then")
 out(" outer atoms as listed")
 shown=0
 seen=[]
 for form in res["octet"]+res["min_fc"]:
  t=form_text(res,form)
  if t in seen:
   continue
  seen.append(t)
  out(t)
  out("  FC "+",".join([signed(x)for x in form["fcs"]])+"  sum|FC| "+str(form["abs"]))
  shown+=1
  if shown>=6:
   break
def do_compare():
 from ZZATO3 import analyze
 from ZZUI import ask_f,out
 fs=ask_f("Formulas? ","co2 h2o nh3").replace(","," ").split()
 best=None
 for f in fs:
  try:
   res,v,rows=analyze(f)
  except ValueError as e:
   out(f+": "+str(e))
   continue
  tag="POLAR" if v["polar"]else "nonpolar"
  out(f+": "+v["shape"]+", "+tag)
  if v["polar"]and(best is None or v["maxden"]>best[1]):
   best=(f,v["maxden"])
 if best:
  out("Largest dipole (est.): "+best[0])
  out("(polar + largest dEN)")
