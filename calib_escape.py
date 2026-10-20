import os as _os
def _data(name):
    """Resolve a data file: data/<name> beside this script, else <name> in cwd."""
    for p in (_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'data',name), name):
        if _os.path.exists(p): return p
    return name
import csv,datetime
import numpy as np
from collections import defaultdict
# per-year zone stats: starts, escapes(>4ha), peak 7-day load, lightning frac
Y=defaultdict(lambda: dict(days=np.zeros(214),esc=0,n=0,l=0))
with open(_data('incidents.csv')) as f:
    for r in csv.DictReader(f):
        try:
            y=int(r['year']); lo,la=float(r['lon']),float(r['lat'])
            if not(-120.7<=lo<=-117.7 and 50.0<=la<=51.9): continue
            s=float(r['size_ha'] or 0)
        except: continue
        Y[y]['n']+=1
        if s>4: Y[y]['esc']+=1
        if r['cause']=='L': Y[y]['l']+=1
        try:
            d=int(r['doy'])-91
            if 0<=d<214: Y[y]['days'][d]+=1
        except: pass
rows=[]
for y in sorted(Y):
    v=Y[y]
    if v['n']<30: continue           # sparse early years
    peak7=max(np.convolve(v['days'],np.ones(7),'valid')) if v['days'].sum()>0 else 0
    rows.append((y,v['n'],v['esc']/v['n'],peak7,v['l']/v['n']))
print(f"{'year':>5}{'starts':>7}{'esc rate':>9}{'peak7':>7}{'L frac':>7}")
for y,n,er,p7,lf in rows[-12:]:
    print(f"{y:>5}{n:>7}{er:>9.1%}{p7:>7.0f}{lf:>7.0%}")
# fit: logit(escape rate) ~ a + b*log(peak7)  on years <=2020
train=[(p7,er,n) for y,n,er,p7,lf in rows if y<=2020 and p7>0]
test=[(y,p7,er,n) for y,n,er,p7,lf in rows if y>2020 and p7>0]
X=np.array([np.log(p) for p,_,_ in train]); E=np.array([max(min(e,0.95),0.005) for _,e,_ in train])
W=np.array([n for _,_,n in train],float)
L=np.log(E/(1-E))
A=np.vstack([np.ones_like(X),X]).T
coef=np.linalg.lstsq(A*W[:,None]**0.5,L*W**0.5,rcond=None)[0]
a,b=coef
pred=lambda p7: 1/(1+np.exp(-(a+b*np.log(p7))))
r2=1-np.sum(W*(L-(a+b*X))**2)/np.sum(W*(L-np.average(L,weights=W))**2)
print(f"\nfit on <=2020 (n={len(train)} seasons): logit(esc) = {a:.2f} + {b:.2f}*ln(peak7)   weighted R2={r2:.2f}")
print(f"\nHOLD-OUT TEST (2021-2025, never seen by fit):")
print(f"{'year':>5}{'peak7':>7}{'predicted':>10}{'actual':>8}")
for y,p7,er,n in test:
    print(f"{y:>5}{p7:>7.0f}{pred(p7):>10.1%}{er:>8.1%}")

print("\n--- decade structure ---")
from collections import defaultdict as dd
dec=dd(lambda:[0,0])
for y,n,er,p7,lf in rows:
    d=(y//10)*10; dec[d][0]+=int(er*n+0.5); dec[d][1]+=n
for d in sorted(dec):
    e,n=dec[d]; print(f"  {d}s: escape rate {e/n:5.1%}  ({n} fires)")
# modern-era refit (2000+), covariates ln(peak7) + lightning frac
tr=[(p7,lf,er,n) for y,n,er,p7,lf in rows if 2000<=y<=2020 and p7>0]
te=[(y,p7,lf,er,n) for y,n,er,p7,lf in rows if y>2020 and p7>0]
X=np.array([[1,np.log(p),l] for p,l,_,_ in tr]); 
E=np.array([max(min(e,0.95),0.005) for _,_,e,_ in tr]); W=np.array([n for _,_,_,n in tr],float)
L=np.log(E/(1-E))
c=np.linalg.lstsq(X*W[:,None]**0.5,L*W**0.5,rcond=None)[0]
pr=lambda p7,lf: 1/(1+np.exp(-(c[0]+c[1]*np.log(p7)+c[2]*lf)))
r2=1-np.sum(W*(L-X@c)**2)/np.sum(W*(L-np.average(L,weights=W))**2)
print(f"\nmodern fit 2000-2020 (n={len(tr)}): logit = {c[0]:.2f} + {c[1]:.2f} ln(peak7) + {c[2]:.2f} Lfrac   R2={r2:.2f}")
print(f"{'year':>5}{'predicted':>10}{'actual':>8}")
for y,p7,lf,er,n in te: print(f"{y:>5}{pr(p7,lf):>10.1%}{er:>8.1%}")
mod=[er for y,n,er,p7,lf in rows if y>=2010]
print(f"\nmodern empirical escape-rate distribution (2010+): "
      f"min {min(mod):.1%}, median {np.median(mod):.1%}, max {max(mod):.1%}")
