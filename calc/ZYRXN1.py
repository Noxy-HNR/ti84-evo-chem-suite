ACTIVITY=('Li','K','Ba','Ca','Na','Mg','Al','Mn','Zn','Cr','Fe','Cd','Co','Ni','Sn','Pb','H','Cu','Ag','Pd','Au')
def do_predict():
 from ZZEQN3 import balanced
 from ZZRXN2 import predict
 from ZZRXN3 import equations
 from ZZUI import ask_f,lines
 a=ask_f("Reactant 1? ","zn, then hcl")
 b=ask_f("Reactant 2? ")
 p=predict(a,b)
 lines(p["notes"])
 if p["kind"]=="none":
  return
 if p["kind"]=="combustion":
  lf,rf,coefs,st=balanced(" + ".join(p["reactants"])+" -> "+" + ".join(p["products"]))
  lines(st)
  return
 eq=equations(p["reactants"],p["products"])
 _show(eq)
def _show(eq):
 from ZZUI import out
 out("Molecular:")
 out(eq["molecular"])
 out("Total ionic:")
 out(eq["total"])
 out("NET ionic:")
 out(eq["net"])
 if eq["spectators"]:
  out("Spectators: "+" ".join(eq["spectators"]))
def do_given():
 from ZZEQN1 import parse_equation
 from ZZRXN3 import equations
 from ZZUI import ask_f,out
 out("Products you already know:")
 eq=ask_f("Equation? ","agno3 + nacl : agcl + nano3")
 left,right=parse_equation(eq)
 r=equations([f for c,f in left],[f for c,f in right])
 _show(r)
def do_mix():
 from ZZRXN4 import precipitates
 from ZZUI import ask_f,out
 out("Solutions mixed; blank ends")
 out("e.g. agno3, then nacl")
 fs=[]
 while True:
  f=ask_f("Solution "+str(len(fs)+1)+"? ")
  if not f:
   break
  fs.append(f)
 hits,cats,ans=precipitates(fs)
 if not hits:
  out("No precipitate forms.")
 for f,why in hits:
  out("PPT: "+f)
  out("  "+why)
def dissolution(f):
 from ZZELE4 import charge_text
 from ZZION3 import split_ionic
 sp=split_ionic(f)
 if not sp:
  return f+"(s) -> "+f+"(aq)"
 parts=[]
 for ion,q,n in((sp["cat"],sp["catq"],sp["ncat"]),(sp["an"],sp["anq"],sp["nan"])):
  parts.append((str(n)if n>1 else "")+ion+charge_text(q)+"(aq)")
 return f+"(s) -> "+" + ".join(parts)
def do_soluble():
 from ZZION3 import split_ionic
 from ZZRXN3 import solubility
 from ZZUI import ask_f,out
 f=ask_f("Compound? ","pbcl2, nh4no3")
 sp=split_ionic(f)
 if not sp:
  out("Not recognised as ionic.")
  return
 ok,why=solubility(sp["cat"],sp["an"],sp["catq"])
 out(f+": "+("SOLUBLE" if ok else "INSOLUBLE"))
 out(why)
 if ok:
  out("Dissolves:")
  out(dissolution(f))
def do_activity():
 from ZZUI import out
 out("Most active first:")
 out(" ".join(ACTIVITY[:11]))
 out(" ".join(ACTIVITY[11:]))
 out("A metal displaces any ion")
 out("listed after it.")
def do_acid():
 from ZZRXN5 import acid_info
 from ZZUI import ask_f,out
 f=ask_f("Acid formula? ","h2so4, hc2h3o2")
 info=acid_info(f)
 if not info:
  out("Not an H+ acid formula.")
  return
 out(f+": "+info["kind"])
 out(("STRONG" if info["strong"]else "weak")+" acid")
 out("Anion: "+info["anion"])
def do_redox():
 from ZZRXN5 import redox
 from ZZUI import ask_f,lines,out
 out("Equation or half-reaction")
 out("e.g. zn + cuso4 : znso4 + cu")
 r=redox(ask_f("Equation? "))
 lines(r["rows"])
 if r["note"]:
  out(r["note"])
 if not r["changes"]:
  out("No ox. number changes:")
  out("NOT a redox reaction")
  return
 for sym,a,b,kind,f in r["changes"]:
  out(sym+": "+a+" -> "+b+" "+kind.upper())
 if r["red_agent"]:
  out("Reducing agent: "+", ".join(r["red_agent"]))
 if r["ox_agent"]:
  out("Oxidizing agent: "+", ".join(r["ox_agent"]))
def do_type():
 from ZZRXN6 import classify
 from ZZUI import ask_f,out
 out("Add states if known: (s)(aq)")
 for kind,why in classify(ask_f("Equation? ","2h2 + o2 : 2h2o")):
  out(kind.upper())
  if why:
   out("  "+why)
