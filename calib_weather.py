import os as _os
def _data(name):
    """Resolve a data file: data/<name> beside this script, else <name> in cwd."""
    for p in (_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'data',name), name):
        if _os.path.exists(p): return p
    return name
import csv,glob,datetime
import numpy as np
def parse():
    # reads the consolidated station file shipped with the repo
    # (Kamloops A, climate_id 1163781, 2015-2026, built from ECCC daily CSVs)
    rows={}
    with open(_data('kamloops_daily_weather.csv'),encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            try: d=datetime.date.fromisoformat(r['date'])
            except: continue
            def num(k):
                try: return float(r.get(k,''))
                except: return np.nan
            rows[d]=dict(tmax=num('tmax_c'),precip=num('precip_mm'),gust=num('gust_kmh'))
    return rows
W=parse()
print(f"days loaded: {len(W)}, span {min(W)} .. {max(W)}")
# sanity: Bush Creek wind event
for d in [datetime.date(2023,8,17),datetime.date(2023,8,18)]:
    print(f"  {d}: gust {W[d]['gust']} km/h, tmax {W[d]['tmax']}°C, precip {W[d]['precip']}mm")
# fire-season wind events (Apr-Oct, gust>=50) per year
print("\nfire-season wind events (gust >= 50 km/h):")
for y in range(2015,2026):
    ev=[(d,W[d]['gust']) for d in W if d.year==y and 4<=d.month<=10 and W[d]['gust']>=50]
    tops=sorted(ev,key=lambda x:-x[1])[:4]
    print(f"  {y}: {len(ev):>2} events; top: "+", ".join(f"{d.strftime('%b%d')} {g:.0f}" for d,g in tops))
# drought index: July-Aug precip deficit + hot days
print(f"\n{'year':>5}{'JA precip mm':>13}{'days>32C':>9}{'drought idx':>12}{'esc rate':>9}")
esc={2015:.022,2016:.004,2017:.061,2018:.135,2019:.014,2020:.046,2021:.156,2022:.052,2023:.074,2024:.072,2025:.045}
idx={}
for y in range(2015,2026):
    ja=[W[d] for d in W if d.year==y and d.month in (6,7,8)]
    p=np.nansum([x['precip'] for x in ja]); hot=sum(1 for x in ja if x['tmax']>32)
    idx[y]=hot/max(p,5)
    print(f"{y:>5}{p:>13.0f}{hot:>9}{idx[y]:>12.2f}{esc[y]:>9.1%}")
r=np.corrcoef([idx[y] for y in esc],[esc[y] for y in esc])[0,1]
print(f"\ncorrelation(drought idx, escape rate): r = {r:.2f}  (r2={r*r:.2f})")

# two-covariate fit: logit(esc) ~ lightning frac + hot days; leave-one-out CV
lf={2015:.45,2016:.32,2017:.36,2018:.57,2019:.20,2020:.28,2021:.41,2022:.44,2023:.46,2024:.46,2025:.16}
hot={y:sum(1 for d in W if d.year==y and d.month in (6,7,8) and W[d]['tmax']>32) for y in range(2015,2026)}
ys=sorted(esc)
def fit(exclude=None):
    X=[];L=[]
    for y in ys:
        if y==exclude: continue
        X.append([1,lf[y],hot[y]]); e=max(min(esc[y],0.95),0.005); L.append(np.log(e/(1-e)))
    X=np.array(X);L=np.array(L)
    return np.linalg.lstsq(X,L,rcond=None)[0]
print(f"\ntwo-covariate leave-one-out predictions:")
print(f"{'year':>5}{'predicted':>10}{'actual':>8}")
errs=[]
for y in ys:
    c=fit(exclude=y)
    p=1/(1+np.exp(-(c[0]+c[1]*lf[y]+c[2]*hot[y])))
    errs.append(abs(p-esc[y]))
    print(f"{y:>5}{p:>10.1%}{esc[y]:>8.1%}")
c=fit()
print(f"full fit: logit = {c[0]:.2f} + {c[1]:.2f}*Lfrac + {c[2]:.3f}*hotdays; LOO mean abs err {np.mean(errs):.1%}")
