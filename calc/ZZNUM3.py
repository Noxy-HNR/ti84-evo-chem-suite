def unit_info(text):
 from ZZNUM2 import PREFIXES,UNITS,_split_power,_unit_exact
 u=text.strip()
 if not u:
  raise ValueError("No unit")
 core,power=_split_power(u)
 hit=_unit_exact(core)
 if hit is None:
  low=core.lower()
  best=None
  for sym,dim,f,pre in UNITS:
   if low==sym.lower():
    best=(f,dim)
    break
  if best is None:
   for sym,dim,f,pre in UNITS:
    if not pre or len(low)<=len(sym)or low[-len(sym):]!=sym.lower():
     continue
    head=low[:-len(sym)]
    for p,pf in PREFIXES:
     if head==p.lower()and(best is None or pf<best[0]/f):
      best=(f*pf,dim)
  hit=best
 if hit is None:
  raise ValueError("Unknown unit: "+text)
 f,dim=hit
 if power==1:
  return f,dim
 if dim!="len":
  raise ValueError("Only lengths take ^2 / ^3")
 if power==3:
  return(f**3)*1000.0,"vol"
 return f**2,"area"
def scale(n,k):
 from ZZNUM1 import Num
 return Num(n.v*k,n.sf)
R_ATM=0.0820574
R_J=8.31446
NA=6.02214e23
H_PLANCK=6.62607e-34
C_LIGHT=299792458.0
def unit_name(text):
 from ZZNUM2 import PREFIXES,UNITS,_split_power,_unit_exact
 u=text.strip()
 core,power=_split_power(u)
 tail=u[len(core):]
 if _unit_exact(core)is not None:
  if core[-1:]=="l" and core[-3:]!="mol":
   return core[:-1]+"L"+tail
  return u
 low=core.lower()
 for sym,dim,f,pre in UNITS:
  if low==sym.lower():
   return sym+tail
 best=None
 for sym,dim,f,pre in UNITS:
  if pre and len(low)>len(sym)and low[-len(sym):]==sym.lower():
   for p,pf in PREFIXES:
    if low[:-len(sym)]==p.lower()and(best is None or pf<best[0]):
     best=(pf,p+sym)
 return best[1]+tail if best else u
def convert(value,from_unit,to_unit):
 f1,d1=unit_info(from_unit)
 f2,d2=unit_info(to_unit)
 if d1!=d2:
  raise ValueError(from_unit+" and "+to_unit+" differ")
 if d1=="temp":
  k=_to_kelvin(value,f1)
  if f2=="C":
   return k-273.15
  if f2=="F":
   return(k-273.15)*9.0/5.0+32
  return k
 return value*f1/f2
def _to_kelvin(v,f):
 if f=="C":
  return v+273.15
 if f=="F":
  return(v-32)*5.0/9.0+273.15
 return v
K_B=1.38065e-23
E_CHARGE=1.60218e-19
F_CONST=96485.3
R_Y=2.17987e-18
KW=1.01e-14
DIM_NAMES=(("mass","g"),("len","m"),("vol","L"),("amt","mol"),("conc","M"),("time","s"),("energy","J"),("pres","atm"),("freq","Hz"),("temp","K"),("area","m2"),("force","N"),("power","W"))
def base_unit(dim):
 for d,u in DIM_NAMES:
  if d==dim:
   return u
 return dim
def pad(text,n):
 while len(text)<n:
  text=text+" "
 return text
