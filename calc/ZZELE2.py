def _segment(s,a,j):
 from ZZELE1 import _SYM,_load,_sym_cost
 _load()
 best=[None]*(j-a+1)
 ways=[0]*(j-a+1)
 best[j-a]=(0,0,"")
 ways[j-a]=1
 for i in range(j-a-1,-1,-1):
  k=a+i
  for L in(2,1):
   if i+L>j-a or best[i+L]is None:
    continue
   t=s[k:k+L]
   sym=t[0].upper()+t[1:]
   if sym not in _SYM:
    continue
   c=1 if L==1 else _sym_cost(s,a,k,t)
   nb=best[i+L]
   cand=(c+nb[0],1+nb[1],sym+nb[2])
   if best[i]is None or cand[:2]<best[i][:2]:
    best[i]=cand
   if c<10:
    ways[i]+=ways[i+L]
 if best[0]is None:
  return None
 return best[0][2],ways[0]
def fix_case(text):
 s=text
 for c in s:
  if c.isupper():
   return s,False
 out=""
 amb=False
 i=0
 while i<len(s):
  if not s[i].isalpha():
   out+=s[i]
   i+=1
   continue
  j=i
  while j<len(s)and s[j].isalpha():
   j+=1
  run=s[i:j]
  if s[i-1:i]=="(" and s[j:j+1]==")" and run in("aq","s","l","g"):
   out+=run
  else:
   r=_segment(s,i,j)
   if r is None:
    out+=run
   else:
    out+=r[0]
    amb=amb or r[1]>1
  i=j
 return out,amb
def split_charge(text):
 s=text.strip()
 if "^" in s:
  base,ch=s.split("^",1)
  ch=ch.strip()
  if not ch:
   raise ValueError("Charge missing after ^")
  if ch[0]in "+-":
   sign=ch[0]
   mag=ch[1:]
  else:
   sign=ch[-1]
   mag=ch[:-1]
  if sign not in "+-":
   raise ValueError("Charge needs + or -")
  n=int(mag)if mag else 1
  return base.strip(),(n if sign=="+" else-n)
 if s[-1:]in "+-" and len(s)>1:
  from ZZION2 import parse_ion
  return parse_ion(s)
 return s,0
def _read_int(s,i):
 j=i
 while j<len(s)and s[j].isdigit():
  j+=1
 if j==i:
  return 1,i
 return int(s[i:j]),j
STATES=("(aq)","(s)","(l)","(g)")
def strip_state(text):
 s=text.strip()
 for st in STATES:
  if s[-len(st):]==st:
   return s[:-len(st)].strip(),st
 return s,""
def _addc(counts,sym,n):
 for item in counts:
  if item[0]==sym:
   item[1]+=n
   return
 counts.append([sym,n])
