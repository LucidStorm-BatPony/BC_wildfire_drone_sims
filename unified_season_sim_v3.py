"""Unified BC season simulation v3 — rebuilt on calibrated components (Sept 2026).
Changes from v2: real daily ignition traces (incidents.csv), per-season regime-mixture
escape rate shared across arms (CRN), two-class fire sizes (routine lognormal + campaign
class generated mechanistically on wind days), and every real gust>=50 day from the
Kamloops A record with its coincidence score. Backtest: conventional arm vs real burned ha.
Author: Ben Watson (Lucid), Salmon Arm BC. Requires numpy + calibrated_components.py."""
import numpy as np, datetime, math
import calibrated_components as cc

DAYS=214; APR1_DOY=91
BR={"capex":(1.0e6,1.5e6,2.7e6),"ops":(120e3,200e3,400e3),
    "rx_val":(1000.,2500.,7000.),"megafire":(6e6,10e6,18e6),"rescue":(0.40,0.60,0.75),
    "wui_p":(0.25,0.35,0.45),"wui_dmg":(30e6,150e6,400e6)}   # P(campaign fire reaches communities), damage median given hit
CAMPAIGN_HA=(10_000.,0.7)     # lognormal median ha (base), sigma; grows with persistence of extreme days after ignition
GROWTH_K=0.35    # campaign growth per extreme day in the 45 days after ignition (locked by backtest)
CAMP_COST_PER_HA=800.          # suppression+damage $/ha for campaign fires (zone-scale, bracket via BR megafire)

W=cc.load_weather(); Y=cc.load_ignitions()
REAL_HA={y:sum(s for _,_,s in v) for y,v in Y.items()}

def real_trace(year):
    """Daily starts (all), lightning starts, gust, danger index for a real year."""
    ig=Y[year]; starts=np.zeros(DAYS); lstarts=np.zeros(DAYS); undated=0
    for d,L,_ in ig:
        if d is None: undated+=1; continue
        i=d.timetuple().tm_yday-APR1_DOY
        if 0<=i<DAYS: starts[i]+=1; lstarts[i]+=L
    # undated (person-caused, mostly) spread on the dated non-lightning density + floor
    dens=(starts-lstarts)+0.2; starts+=undated*dens/dens.sum()
    gust=np.zeros(DAYS); dang=np.zeros(DAYS); dry=0
    for i in range(DAYS):
        dt=datetime.date(year,1,1)+datetime.timedelta(days=APR1_DOY-1+i); w=W.get(dt)
        if w is None: continue
        gust[i]=0 if np.isnan(w['gust']) else w['gust']
        dry=0 if (not np.isnan(w['precip']) and w['precip']>2) else dry+1
        heat=np.clip((w['tmax']-15)/20,0,1) if not np.isnan(w['tmax']) else 0.4
        dang[i]=0.1+2.4*min(dry/20,1)*heat
    score={i:cc.coincidence_score(W[datetime.date(year,1,1)+datetime.timedelta(days=APR1_DOY-1+i)])
           for i in range(DAYS) if gust[i]>=50}
    # drought-persistence channel: sustained extreme dryness+heat (2021 heat-dome class)
    dscore={i:max(0.,(dang[i]-1.9)/0.6) for i in range(DAYS) if dang[i]>1.9}
    ext=np.array([1.0 if dang[i]>1.9 else 0.0 for i in range(DAYS)])
    growth=np.array([1.0+GROWTH_K*ext[i:i+45].sum() for i in range(DAYS)])   # campaign growth multiplier
    lf,hot=cc.year_covariates(W,ig)
    return dict(starts=starts,lstarts=lstarts,gust=gust,dang=dang,score=score,dscore=dscore,growth=growth,lf=lf,hot=hot)

def envelope(w): return 1.0 if w<40 else (max(0.,1.-(w-40)/15*0.5) if w<55 else 0.0)
def chase_kill_frac(s): return {0:0.0,8:0.42,16:0.59,24:0.68}[s]
def sleeper_mult(s):    return {0:1.0,8:0.59,16:0.44,24:0.32}[s]
def patrol_pdet(l):     return {"none":0.0,"ir":0.15,"fused":0.28,"dual":0.50}[l]
def routine_cost(rng,n):
    """Cost of n routine escapes from two-class size model (median-size fire ~ $0.6M)."""
    return sum(0.6e6*(cc.sample_routine_size(rng)/36.)**0.6*rng.lognormal(0,0.5) for _ in range(n))

class Draws:
    """Season-level common random numbers shared by both arms."""
    def __init__(self,seed,tr):
        r=np.random.default_rng(seed)
        self.r_season=cc.sample_escape_rate(r,tr['lf'],tr['hot'])
        self.u={d:r.random() for d in range(DAYS)}                         # campaign trigger
        self.camp_ha={d:r.lognormal(np.log(CAMPAIGN_HA[0]),CAMPAIGN_HA[1]) for d in range(DAYS)}
        self.wui={d:r.random() for d in range(DAYS)}; self.dmg={d:r.lognormal(0,1.0) for d in range(DAYS)}

def campaign_burn(tr,dr,d,armed,beta):
    """Common-random-number campaign event on wind day d given armed inventory."""
    if armed<=0 or tr['dang'][d]<0.6: return 0.
    p=1-math.exp(-beta*tr['score'][d]*armed)
    return dr.camp_ha[d]*tr['growth'][d] if dr.u[d]<p else 0.

ARM_SLEEP=0.4    # fraction of surviving sleepers that are armed on a critical day
INV_ADD=0.25     # active-inventory contribution per routine escape
BETA_DROUGHT=0.03   # per-day campaign hazard per armed item at max drought score (tuned by backtest)
def drought_burn(tr,dr,d,armed,beta_d):
    if armed<=0 or d not in tr['dscore']: return 0.
    p=1-math.exp(-beta_d*tr['dscore'][d]*armed)
    return dr.camp_ha[d]*tr['growth'][d] if dr.u[d]<p else 0.

def wui_damage(dr,d,bracket,defended=False):
    k={"pessimistic":0,"central":1,"optimistic":2}[bracket]
    if dr.wui[d]>=BR['wui_p'][k]: return 0.
    return BR['wui_dmg'][k]*dr.dmg[d]*(0.35 if defended else 1.0)

def conventional(year,seed,beta=None,tr=None,beta_d=None,force_r=None,bracket="central"):
    beta=BETA_WIND if beta is None else beta; beta_d=BETA_DROUGHT if beta_d is None else beta_d
    tr=tr or real_trace(year); dr=Draws(seed,tr); rng=np.random.default_rng(seed+1)
    if force_r is not None: dr.r_season=force_r
    inv=0.; sleepers=0.; ha=0.; cost=0.; camp_events=0; dmg=0.
    for d in range(DAYS):
        st=rng.poisson(tr['starts'][d]); nl=rng.poisson(tr['lstarts'][d])
        sleepers+=rng.poisson(nl*0.15)
        esc=rng.binomial(st,dr.r_season)
        if esc: 
            for _ in range(esc): ha+=cc.sample_routine_size(rng)
            cost+=routine_cost(rng,esc)
        inv+=esc*INV_ADD; inv=max(inv-inv*0.10,0)           # active-escape inventory, decays
        if sleepers>0: sleepers=max(sleepers-rng.binomial(int(sleepers),0.235),0)
        armed=rng.binomial(int(sleepers),ARM_SLEEP)+inv if (d in tr['score'] or d in tr['dscore']) else 0
        b=campaign_burn(tr,dr,d,armed,beta) if d in tr['score'] else 0.
        if b==0 and d in tr['dscore']: b=drought_burn(tr,dr,d,armed,beta_d)
        if b>0:
            ha+=b; cost+=b*CAMP_COST_PER_HA; camp_events+=1; sleepers*=0.3; inv=0; dmg+=wui_damage(dr,d,bracket)
    return dict(ha=ha,cost=cost,camp=camp_events,r=dr.r_season,dmg=dmg)

def season(cfg,year,seed,bracket="central",beta=None,tr=None,beta_d=None):
    beta=BETA_WIND if beta is None else beta; beta_d=BETA_DROUGHT if beta_d is None else beta_d
    tr=tr or real_trace(year); dr=Draws(seed,tr); rng=np.random.default_rng(seed+2)
    corner={"pessimistic":dict(capex=2,ops=2,rx=0,mf=0,resc=0),"central":dict(capex=1,ops=1,rx=1,mf=1,resc=1),
            "optimistic":dict(capex=0,ops=0,rx=2,mf=2,resc=2)}[bracket]
    capex=BR["capex"][corner["capex"]]; ops=BR["ops"][corner["ops"]]; resc_max=BR["rescue"][corner["resc"]]
    nb,dpb=cfg["bases"],cfg["depth"]; fleet=nb*dpb
    inv=0.; s_sh=0.; s_dp=0.; ha=0.; cost=0.; rx_ha=0.; hulls=0; camp_events=0; dmg=0.
    for d in range(DAYS):
        avail=rng.binomial(fleet,0.88)/fleet; wind=tr['gust'][d]; env=envelope(wind)
        fleet_eff=fleet*avail*env
        st=rng.poisson(tr['starts'][d]); nl=rng.poisson(tr['lstarts'][d])
        new_sleep=rng.poisson(nl*0.15)*sleeper_mult(cfg["scouts"]); s_dp+=new_sleep*0.25; s_sh+=new_sleep*0.75
        if nl>=10: st=int(st-nl*chase_kill_frac(cfg["scouts"])*env)      # barrage-day strike chase
        # rescue: response-time convexity, degraded by queue load and envelope
        cap=150.*(max(fleet_eff,1)/24.)**0.55; load=st/cap
        rescue=resc_max*env*max(0.,1-max(load-0.6,0))
        esc=rng.binomial(max(st,0),dr.r_season*(1-rescue))
        if esc:
            for _ in range(esc): ha+=cc.sample_routine_size(rng)
            cost+=routine_cost(rng,esc)
        inv+=esc*0.4; inv=max(inv-rng.binomial(int(inv),0.5 if env>0.5 else 0.2) if inv>=1 else inv*0.1,0)
        if st>20 or d in tr['score']:
            if rng.random()<0.010: hulls+=1
        pd=patrol_pdet(cfg["sniffer"])*min(env+0.5,1.)
        if s_sh>=1: si=int(s_sh); k=rng.binomial(si,pd); s_sh=max(s_sh-k-rng.binomial(si-k,0.30),0)
        if s_dp>=1: si=int(s_dp); k=rng.binomial(si,min(pd*1.2,.95)); s_dp=max(s_dp-k-rng.binomial(si-k,0.03),0)
        if d in tr['score'] and tr['dang'][d]>0.6:
            pd2=min(patrol_pdet(cfg["sniffer"])*2,0.9)                   # warning-night surge patrol
            if s_sh>=1: s_sh=max(s_sh-rng.binomial(int(s_sh),pd2),0)
            if s_dp>=1: s_dp=max(s_dp-rng.binomial(int(s_dp),min(pd2*1.2,.95)),0)
            clear_cap=fleet*avail*0.9*(12+cfg.get("windnet",1))/1.2
            known_left=max(inv-clear_cap,0)
            hidden=(rng.binomial(int(s_dp),0.9) if s_dp>=1 else 0)+(rng.binomial(int(s_sh),0.4) if s_sh>=1 else 0)
            armed=known_left+hidden
            b=campaign_burn(tr,dr,d,armed,beta)
            if b>0:
                env_ev=envelope(wind); defended=env_ev>0 and rng.random()<0.6*env_ev*min(dpb/4,1.5)
                dmg+=wui_damage(dr,d,bracket,defended)
                if defended: b*=0.35
                ha+=b; cost+=b*CAMP_COST_PER_HA; camp_events+=1
                if env_ev>0 and rng.random()<0.03: hulls+=1
            inv=0; s_dp*=0.2; s_sh*=0.2
        elif d in tr['dscore']:
            hidden=(rng.binomial(int(s_dp),0.5) if s_dp>=1 else 0)+(rng.binomial(int(s_sh),0.2) if s_sh>=1 else 0)
            armed=max(inv-fleet*avail*0.5,0)+hidden       # daily clearance keeps known inventory low
            b=drought_burn(tr,dr,d,armed,beta_d)
            if b>0:
                defended=rng.random()<0.6*min(dpb/4,1.5); dmg+=wui_damage(dr,d,bracket,defended); b*=0.35 if defended else 1.0
                ha+=b; cost+=b*CAMP_COST_PER_HA; camp_events+=1; inv=0; s_dp*=0.3; s_sh*=0.3
        if cfg["rx"] and (d<60 or d>168) and tr['dang'][d]<0.55 and wind*0.6<28: rx_ha+=max(nb//3,1)*55.
    netcost=fleet*capex*0.25+fleet*ops+nb*0.15e6+hulls*capex+cfg["scouts"]*20e3
    return dict(ha=ha,cost=cost,netcost=netcost,rx_ha=rx_ha,hulls=hulls,camp=camp_events,dmg=dmg)

# ---------------- backtest: conventional arm vs reality ----------------------
BETA_WIND=0.2       # locked by backtest (10/11 years bracketed; 2021 under-generated ~1.4x conditional)
def backtest(years=range(2015,2026),n=200,beta=BETA_WIND,beta_d=None):
    beta_d=BETA_DROUGHT if beta_d is None else beta_d
    print(f"\n=== BACKTEST conventional arm | beta_wind={beta} beta_drought={beta_d} | n={n} ===")
    print(f"{'year':>5}{'real ha':>9}{'model P10':>10}{'P50':>8}{'P90':>8}{'P(camp)':>9}{'esc r':>7}  verdict")
    hits=0
    for y in years:
        tr=real_trace(y); res=[conventional(y,1000+i,beta,tr,beta_d) for i in range(n)]
        ha=np.array([r['ha'] for r in res]); pc=np.mean([r['camp']>0 for r in res]); rr=np.median([r['r'] for r in res])
        real=REAL_HA.get(y,0); lo,hi=np.percentile(ha,10),np.percentile(ha,90)
        ok=(lo-1000)<=real<=(hi+1000); hits+=ok
        print(f"{y:>5}{real/1e3:>8.0f}k{lo/1e3:>9.0f}k{np.median(ha)/1e3:>7.0f}k{hi/1e3:>7.0f}k{pc:>9.0%}{rr:>7.1%}  {'in band' if ok else 'MISS'}")
    print(f"bracketed {hits}/{len(list(years))} years in P10-P90")

# ---------------- network sweep across real seasons ---------------------------
CFGS=[dict(name="9x4 full",bases=9,depth=4,scouts=16,sniffer="dual",rx=True),
      dict(name="12x4 full",bases=12,depth=4,scouts=16,sniffer="dual",rx=True),
      dict(name="12x4 no-Rx",bases=12,depth=4,scouts=16,sniffer="dual",rx=False),
      dict(name="12x4 STRIPPED",bases=12,depth=4,scouts=0,sniffer="none",rx=True),
      dict(name="12x6 full",bases=12,depth=6,scouts=16,sniffer="dual",rx=True)]
def sweep(years=range(2015,2026),n=40,bracket="central",cfgs=None):
    cfgs=cfgs or CFGS
    rxv=BR["rx_val"][{"pessimistic":0,"central":1,"optimistic":2}[bracket]]
    traces={y:real_trace(y) for y in years}
    conv={y:[conventional(y,5000+i,tr=traces[y],bracket=bracket) for i in range(n)] for y in years}
    print(f"\n=== NETWORK SWEEP on real seasons {min(years)}-{max(years)} | bracket={bracket} | n={n}/yr paired ===")
    cha=np.array([r['ha'] for y in years for r in conv[y]]); cc_=np.array([r['cost'] for y in years for r in conv[y]])
    print(f"conventional: median burned {np.median(cha)/1e3:.0f}k ha/yr, median cost ${np.median(cc_)/1e6:.0f}M, P95 ${np.percentile(cc_,95)/1e6:.0f}M")
    cd=np.array([r['dmg'] for y in years for r in conv[y]]); print(f"conventional WUI damage: median ${np.median(cd)/1e6:.0f}M/yr, mean ${cd.mean()/1e6:.0f}M, P95 ${np.percentile(cd,95)/1e6:.0f}M")
    print(f"{'config':<14}{'SUPP-ONLY med':>14}{'P(loss)':>9} |{'WITH-WUI med':>13}{'P5':>8}{'P95':>8}{'P(loss)':>9}{'worst-dec':>10}{'Rx ha':>7}  2021 | 2023 | ordinary")
    out={}
    for cfg in cfgs:
        net=[];net0=[];rx=[];by={}
        for y in years:
            for i in range(n):
                r=season(cfg,y,5000+i,bracket,tr=traces[y]); c=conv[y][i]
                v0=c['cost']-r['cost']-r['netcost']+(r['rx_ha']*rxv if cfg['rx'] else 0)
                v=v0+c['dmg']-r['dmg']
                net.append(v); net0.append(v0); rx.append(r['rx_ha']); by.setdefault(y,[]).append(v)
        net=np.array(net); net0=np.array(net0); out[cfg['name']]=net
        ordinary=np.median([v for y in years if y not in (2021,2023) for v in by[y]])
        print(f"{cfg['name']:<14}{np.median(net0)/1e6:>13.0f}M{(net0<0).mean():>9.1%} |{np.median(net)/1e6:>12.0f}M{np.percentile(net,5)/1e6:>7.0f}M{np.percentile(net,95)/1e6:>7.0f}M"
              f"{(net<0).mean():>9.1%}{net[net<=np.percentile(net,10)].mean()/1e6:>9.0f}M{np.mean(rx):>7.0f}"
              f"  {np.median(by[2021])/1e6:>4.0f}M | {np.median(by[2023])/1e6:>4.0f}M | {ordinary/1e6:>4.0f}M")
    return out

if __name__=="__main__":
    import sys
    if "--backtest" in sys.argv: backtest(n=150)
    elif "--brackets" in sys.argv:
        for br in ("pessimistic","optimistic"): sweep(n=30,bracket=br,cfgs=[CFGS[0],CFGS[1],CFGS[3]])
    else: sweep(n=40)
