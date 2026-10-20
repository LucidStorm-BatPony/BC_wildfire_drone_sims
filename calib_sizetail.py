import os as _os
def _data(name):
    """Resolve a data file: data/<name> beside this script, else <name> in cwd."""
    for p in (_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'data',name), name):
        if _os.path.exists(p): return p
    return name
import csv
import numpy as np
rng=np.random.default_rng(43)
# escaped-fire sizes by year, zone box
S={} 
with open(_data('incidents.csv')) as f:
    for r in csv.DictReader(f):
        try:
            y=int(r['year']); lo,la=float(r['lon']),float(r['lat'])
            if not(-120.7<=lo<=-117.7 and 50.0<=la<=51.9): continue
            s=float(r['size_ha'] or 0)
        except: continue
        if s>4: S.setdefault(y,[]).append(s)
train=np.array(sorted(x for y,v in S.items() if 2000<=y<=2020 for x in v))
print(f"train escapes 2000-2020: n={len(train)}, median {np.median(train):.0f} ha, "
      f"P90 {np.percentile(train,90):.0f}, max {train.max():.0f}")
# lognormal fit
mu,sg=np.log(train).mean(),np.log(train).std()
print(f"lognormal fit: mu={mu:.2f} (median {np.exp(mu):.0f} ha), sigma={sg:.2f}")
# tail check: Pareto alpha on top decile via Hill estimator
top=np.sort(train)[-len(train)//10:]
alpha=len(top)/np.sum(np.log(top/top.min()))
print(f"Hill tail index (top decile): alpha={alpha:.2f}  (<2 = infinite-variance heavy tail)")
# holdout: simulate annual burned totals using REAL escape counts + fitted dists
def sim_total(n_esc,dist,n_rep=4000):
    if dist=='logn': draw=lambda n: np.exp(rng.normal(mu,sg,n))
    else:
        xm=np.percentile(train,90)
        def draw(n):
            x=np.exp(rng.normal(mu,sg,n))
            big=x>xm
            x[big]=xm*(rng.pareto(alpha,big.sum())+1)
            return x
    t=[draw(n_esc).sum() for _ in range(n_rep)]
    return np.percentile(t,[5,50,95])
print(f"\nHOLD-OUT: real escape counts -> simulated burned totals vs reality")
print(f"{'year':>5}{'n_esc':>6}{'real kha':>9}{'lognormal P5-50-95':>22}{'logn+Pareto splice':>22}")
for y in range(2021,2026):
    v=S.get(y,[]); real=sum(v)/1e3
    a=sim_total(len(v),'logn')/1e3; b=sim_total(len(v),'splice')/1e3
    print(f"{y:>5}{len(v):>6}{real:>9.0f}{a[0]:>8.0f}-{a[1]:.0f}-{a[2]:.0f}"
          f"{b[0]:>10.0f}-{b[1]:.0f}-{b[2]:.0f}")
