"""
Calibrated components for season sim v3 — fitted against real BC data Sept 2026.
Sources: calib_escape.py, calib_sizetail.py, calib_weather.py (this repo).
Import these; do not re-derive constants. Smoke test: python3 calibrated_components.py
"""
import os as _os
def _data(name):
    """Resolve a data file: data/<name> beside this script, else <name> in cwd."""
    for p in (_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'data',name), name):
        if _os.path.exists(p): return p
    return name
import csv, datetime, math
import numpy as np

# ---------- 1. data loaders ----------
def load_weather(path=_data('kamloops_daily_weather.csv')):
    W={}
    with open(path) as fh:
        for r in csv.DictReader(fh):
            try: d=datetime.date.fromisoformat(r['date'])
            except: continue
            def num(k):
                try: return float(r[k])
                except: return np.nan
            W[d]=dict(tmax=num('tmax_c'),precip=num('precip_mm'),gust=num('gust_kmh'))
    return W

def load_ignitions(path=_data('incidents.csv')):
    """Per-year real ignition traces: [(date, is_lightning, size_ha)], zone box only."""
    Y={}
    with open(path) as fh:
        for r in csv.DictReader(fh):
            try: yr=int(r['year'])
            except: continue
            try: d=datetime.date(yr,1,1)+datetime.timedelta(days=int(r['doy'])-1)
            except: d=None   # ~real ignition, undated in source; counts for covariates, not traces
            try: s=float(r['size_ha'])
            except: s=0.0
            Y.setdefault(yr,[]).append((d, str(r['cause']).strip().upper()=='L', s))
    return Y

def year_covariates(W, ignitions_year):
    """(lightning_frac, hotdays32) — the two fitted escape covariates."""
    if not ignitions_year: return 0.35, 25
    yr=next(d.year for d,_,_ in ignitions_year if d)
    lf=sum(1 for _,L,_ in ignitions_year if L)/len(ignitions_year)
    hot=sum(1 for d,w in W.items() if d.year==yr and d.month in (6,7,8) and w['tmax']>32)
    return lf, hot

# ---------- 2. regime-mixture escape rate ----------
LOGIT=(-5.31, 3.24, 0.035)      # intercept, lightning_frac, hotdays>32 (LOO MAE 3.6%)
P_EXTREME=2/11                   # 2018+2021 in 11 modern years
EXTREME_RANGE=(0.13, 0.16)       # observed extreme-regime escape rates
def sample_escape_rate(rng, lfrac, hotdays):
    if rng.random()<P_EXTREME:
        return rng.uniform(*EXTREME_RANGE)
    a,b,c=LOGIT
    p=1/(1+math.exp(-(a+b*lfrac+c*hotdays)))
    return float(np.clip(p*rng.lognormal(0,0.35), 0.004, 0.10))  # residual scatter, modern floor/cap

# ---------- 3. two-class fire sizes ----------
LN_MU, LN_SIG = 3.60, 1.76       # routine escapes (median 25 ha, P90 459)
ROUTINE_CAP=5000.0               # above this, growth is campaign-class, not a size draw
def sample_routine_size(rng):
    return float(min(rng.lognormal(LN_MU, LN_SIG), ROUTINE_CAP))

# ---------- 4. coincidence wind-day model ----------
def wind_events(W, year, months=(4,10), gust_min=50.0):
    """All real dated fire-season wind events for a year (28-53/yr observed)."""
    return sorted([(d,w) for d,w in W.items() if d.year==year and months[0]<=d.month<=months[1]
                   and not np.isnan(w['gust']) and w['gust']>=gust_min])

def coincidence_score(w):
    """Relative campaign-fire potential of a wind day given weather alone.
    Bush Creek (60 kmh, 37.3C, 0mm) must score near the top of 2023; a cool wet
    76 kmh June day must score low. Gust matters ~linearly past 50; heat and
    dryness gate it."""
    g=max(0.0,(w['gust']-50)/30)                 # 0 at 50, 1 at 80
    h=max(0.0,min(1.0,(w['tmax']-25)/12))        # 0 below 25C, 1 at 37C
    dry=1.0 if (np.isnan(w['precip']) or w['precip']<0.5) else 0.15
    return (0.3+0.7*g)*h*dry

CAMPAIGN_BETA=0.55   # P(armed inventory item -> campaign fire | top-coincidence day) — THE
                     # tunable constant; set by backtest against 2021/2023 burned totals.
def campaign_probability(score, armed_inventory):
    """Per-wind-day probability that at least one armed sleeper/holdover goes campaign."""
    lam=CAMPAIGN_BETA*score*armed_inventory
    return 1-math.exp(-lam)

# ---------- smoke test ----------
if __name__=='__main__':
    W=load_weather(); Y=load_ignitions()
    rng=np.random.default_rng(7)
    for yr in (2019,2021,2023):
        ig=Y.get(yr,[]); lf,hot=year_covariates(W,ig)
        draws=[sample_escape_rate(rng,lf,hot) for _ in range(400)]
        ev=wind_events(W,yr)
        top=sorted(ev,key=lambda x:-coincidence_score(x[1]))[:3]
        print(f"{yr}: {len(ig)} ignitions, Lfrac {lf:.0%}, hot {hot}; esc draws med {np.median(draws):.1%} "
              f"p90 {np.quantile(draws,.9):.1%}; {len(ev)} wind days; top coincidence: "
              +", ".join(f"{d.strftime('%b%d')}({coincidence_score(w):.2f})" for d,w in top))
    sizes=[sample_routine_size(rng) for _ in range(20000)]
    print(f"routine sizes: med {np.median(sizes):.0f} ha, P90 {np.quantile(sizes,.9):.0f}, "
          f"capped frac {np.mean(np.array(sizes)>=ROUTINE_CAP):.1%}")
    bc=W[datetime.date(2023,8,17)]
    print(f"Bush Creek day score: {coincidence_score(bc):.2f}; "
          f"P(campaign | 6 armed): {campaign_probability(coincidence_score(bc),6):.0%}")
