import os as _os
def _data(name):
    """Resolve a data file: data/<name> beside this script, else <name> in cwd."""
    for p in (_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'data',name), name):
        if _os.path.exists(p): return p
    return name
import csv,datetime
import numpy as np
rng=np.random.default_rng(41)
# ---- real daily ignition traces for the zone box -------------------------
def load_zone(year):
    days=np.zeros(214); ldays=np.zeros(214)   # Apr1(doy91)..Oct31(doy304)
    sizes=[]
    with open(_data('incidents.csv')) as f:
        for r in csv.DictReader(f):
            try:
                if int(r['year'])!=year: continue
                lo,la=float(r['lon']),float(r['lat'])
                if not(-120.7<=lo<=-117.7 and 50.0<=la<=51.9): continue
                d=int(r['doy'])-91
                if not 0<=d<214: continue
                days[d]+=1
                if r['cause']=='L': ldays[d]+=1
                sizes.append(float(r['size_ha'] or 0))
            except: continue
    return days,ldays,np.array(sizes)
def truth(year):
    days,ldays,sizes=load_zone(year)
    return dict(starts=int(days.sum()),escapes=int((sizes>4).sum()),
                burned=sizes.sum(),biggest=sizes.max() if len(sizes) else 0)
# ---- conventional-model replay on the REAL ignition sequence -------------
def conv_replay(year,wind_doy=None,n_rep=400,esc_rate=0.19):
    days,ldays,_=load_zone(year)
    wind_d=(wind_doy-91) if wind_doy else None
    esc_tot=[];burn=[]
    for _ in range(n_rep):
        esc=0;inv=0.;sleep=0.;btot=0.
        for d in range(214):
            s=int(days[d])
            if ldays[d]>=8: sleep+=ldays[d]*0.15
            e=rng.binomial(s,esc_rate); esc+=e
            btot+=rng.lognormal(np.log(40),2.0,e).sum() if e else 0
            btot+=(s-e)*0.5
            inv+=e*0.25; inv=max(inv-inv*0.12,0)
            if sleep>0: sleep=max(sleep-rng.binomial(int(sleep),0.10),0)  # deep-pool decay
            if wind_d is not None and d==wind_d:
                armed=rng.binomial(int(sleep),0.7)+int(inv)
                btot+=rng.lognormal(np.log(15000),1.0,armed).sum() if armed else 0
                esc+=armed; sleep*=0.3; inv=0
        esc_tot.append(esc); burn.append(btot)
    return np.median(esc_tot),np.percentile(esc_tot,[5,95]),np.median(burn),np.percentile(burn,[5,95])
for year,wd in [(2023,229),(2021,181),(2017,188)]:  # 2021 wind ~Jun30 heat dome runs; 2017 Jul 7 outbreak
    t=truth(year)
    me,pe,mb,pb=conv_replay(year,wd)
    print(f"{year}: REAL starts {t['starts']}, escapes(>4ha) {t['escapes']}, burned {t['burned']/1e3:.0f} kha, biggest {t['biggest']/1e3:.0f} kha")
    print(f"      MODEL(conv): escapes median {me:.0f} [{pe[0]:.0f}-{pe[1]:.0f}], burned median {mb/1e3:.0f} kha [{pb[0]/1e3:.0f}-{pb[1]/1e3:.0f}]\n")
