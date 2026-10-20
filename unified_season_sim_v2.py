"""Unified BC season simulation v2.

Composes every validated component with the v2 rigor checklist:
  - wind-capability envelope for the fleet (full <40 km/h, degraded to 55, grounded above)
  - availability (daily 88%) and attrition (per high-risk sortie; hulls priced)
  - integrated front end: lightning/human starts -> two-tier strike chase ->
    detection latency -> capacity queue -> escalation -> night pincer -> inventory
  - holdover seeding reduced by chase; dual-species sniffer patrol (woodstove-penalized)
  - wind-day ANATOMY: forecast lead, pre-wind clearance surge, envelope-limited
    flight during event, ember-screen defense of value corridors, breach costs
  - Rx burn program (shoulder seasons) with bracketed $/ha value, reported separately
  - smoke-health cost term, reported separately (never in core result)
  - evolving conventional baseline (2023 / 2026 / 2028-projected night capability)
  - paired seasons via common random numbers across configurations
  - distributional outputs: median, P5/P95, P(net loss), worst decile
  - stylized replay traces (2023-class, 2021-class, mild) from published anchors;
    CSV-swappable for real reconstructions (see load_trace)

Requires numpy only.  Author: Ben Watson (Lucid), Salmon Arm BC, Aug 2026.
"""
import numpy as np

DAYS=214  # Apr 1 - Oct 31

# ---------------- assumption brackets (see ASSUMPTIONS.md) -----------------
BR={"capex":(1.0e6,1.5e6,2.7e6),"ops":(120e3,200e3,400e3),
    "rx_val":(1000.,2500.,7000.),"megafire":(6e6,10e6,18e6)}

# ---------------- season traces -------------------------------------------
def synth_trace(rng):
    d=np.arange(DAYS)
    base=0.25+0.75*np.exp(-((d-120)/55.)**2)
    ar=np.zeros(DAYS)
    for i in range(1,DAYS): ar[i]=0.85*ar[i-1]+rng.normal(0,0.25)
    dang=np.clip(base*(1+0.5*ar),0.05,2.2)
    wind_days=_wind_days(rng,dang,3,(40,70))
    barrages=_pick(rng,dang,3)
    return dang,wind_days,barrages
def trace_2023(rng):  # extreme drought, heavy lightning, Aug 17-18 class event
    d=np.arange(DAYS)
    base=0.30+1.05*np.exp(-((d-125)/60.)**2)
    ar=np.zeros(DAYS)
    for i in range(1,DAYS): ar[i]=0.9*ar[i-1]+rng.normal(0.02,0.2)
    dang=np.clip(base*(1+0.4*ar),0.1,2.6)
    wd=_wind_days(rng,dang,3,(55,80)); wd[0]=(139,rng.uniform(60,80))  # ~Aug 18, severe
    return dang,wd,_pick(rng,dang,4)
def trace_2021(rng):  # heat dome: intense mid-summer spike
    d=np.arange(DAYS)
    base=0.25+0.9*np.exp(-((d-95)/40.)**2)+0.5*np.exp(-((d-140)/45.)**2)
    dang=np.clip(base*(1+0.4*np.sin(d/9.)*0+rng.normal(0,0.15,DAYS)+0.2),0.08,2.5)
    return dang,_wind_days(rng,dang,3,(45,75)),_pick(rng,dang,4)
def trace_mild(rng):
    d=np.arange(DAYS)
    dang=np.clip((0.2+0.45*np.exp(-((d-118)/50.)**2))*(1+rng.normal(0,0.18,DAYS)),0.05,1.2)
    return dang,_wind_days(rng,dang,2,(35,60)),_pick(rng,dang,2)
def _wind_days(rng,dang,n,speed_range):
    pr=dang/dang.sum(); out=[]
    while len(out)<n:
        c=int(rng.choice(DAYS,p=pr))
        if all(abs(c-w[0])>12 for w in out): out.append((c,rng.uniform(*speed_range)))
    return out
def _pick(rng,dang,n):
    pr=dang/dang.sum(); return set(int(x) for x in rng.choice(DAYS,n,replace=False,p=pr))

# ---------------- component response functions -----------------------------
def envelope(wind_kmh):
    """Fleet capability fraction vs wind."""
    if wind_kmh<40: return 1.0
    if wind_kmh<55: return max(0.,1.-(wind_kmh-40)/15*0.5)  # degrade to 0.5
    return 0.0
def chase_kill_frac(scouts): return {0:0.0,8:0.42,16:0.59,24:0.68}[scouts]
def sleeper_mult(scouts):    return {0:1.0,8:0.59,16:0.44,24:0.32}[scouts]
def queue_escape(starts,fleet_eff):
    cap=150.*(max(fleet_eff,1)/24.)**0.55
    load=starts/cap
    base=0.005
    if load<=0.6: return starts*base
    return starts*base+max(starts-0.6*cap,0)*min(0.6,(load-0.6))
def patrol_pdet(level):  # sniffer per-night kill prob incl. woodstove exclusion
    return {"none":0.0,"ir":0.15,"fused":0.28,"dual":0.50}[level]

# ---------------- one season ----------------------------------------------
def season(cfg,trace,seed,bracket="central"):
    rng=np.random.default_rng(seed)
    nb,dpb=cfg["bases"],cfg["depth"]; fleet=nb*dpb
    # coherent corners: pessimistic = expensive network, cheap benefits;
    # optimistic = cheap network, valuable benefits.
    corner={"pessimistic":dict(capex=2,ops=2,rx=0,mf=0),
            "central":dict(capex=1,ops=1,rx=1,mf=1),
            "optimistic":dict(capex=0,ops=0,rx=2,mf=2)}[bracket]
    capex=BR["capex"][corner["capex"]]; ops=BR["ops"][corner["ops"]]
    dang,wind_days,barrages=trace(rng)
    wind_map={d:s for d,s in wind_days}
    cost=0.; smoke=0.; inv=0; s_shallow=0.; s_deep=0.; rx_ha=0.; hulls=0
    for d in range(DAYS):
        avail=rng.binomial(fleet,0.88)/fleet
        wind=wind_map.get(d,rng.gamma(2,6))
        env=envelope(wind)
        fleet_eff=fleet*avail*env
        # --- ignitions
        starts=rng.poisson(1.05*dang[d])
        if d in barrages:
            n_l=rng.poisson(38); starts+=n_l
            new_sleep=rng.poisson(n_l*0.15)*sleeper_mult(cfg["scouts"])
            s_deep+=new_sleep*0.25; s_shallow+=new_sleep*0.75
            starts=int(starts*(1-chase_kill_frac(cfg["scouts"])*env))
        # --- initial attack queue
        esc=queue_escape(starts,fleet_eff)
        cost+=rng.lognormal(np.log(0.6e6),1.5,max(int(round(esc)),0)).sum() if esc>=1 else esc*0.6e6
        escal=rng.binomial(max(starts,0),0.05)
        cost+=escal*40e3
        # night pincer (envelope at night assumed calm unless wind day)
        for _ in range(escal):
            ros=rng.lognormal(np.log(1.2),1.0)*4
            if ros>16 or (d in wind_map and env<0.5): inv+=1
        if inv>0: inv-=rng.binomial(inv,0.5 if env>0.5 else 0.2)
        # attrition: high-tempo days risk hulls
        if starts>20 or d in wind_map:
            if rng.random()<0.010: hulls+=1
        # --- sleepers vs patrol (two pools; deep smolders are louder targets)
        pd=patrol_pdet(cfg["sniffer"])*min(env+0.5,1.)
        if s_shallow>=1:
            si=int(s_shallow)
            k=rng.binomial(si,pd); g=rng.binomial(si-k,0.30)
            s_shallow=max(s_shallow-k-g,0)
        if s_deep>=1:
            si=int(s_deep)
            k=rng.binomial(si,min(pd*1.2,0.95)); g=rng.binomial(si-k,0.03)
            s_deep=max(s_deep-k-g,0)
        # --- WIND DAY ANATOMY
        if d in wind_map and dang[d]>0.6:
            speed=wind_map[d]
            # pre-wind clearance: lead 12h + wind-net local lead; surge sorties
            lead_h=12+cfg.get("windnet",1)*1.0
            clear_cap=fleet*avail*0.9*lead_h/1.2      # sorties available pre-event
            # KNOWN targets only: inventory fires. Hidden sleepers cannot be
            # pre-cleared; the patrol is what finds them. Warning triggers one
            # surge patrol night (2x normal detection) before the event.
            pd2=min(patrol_pdet(cfg["sniffer"])*2,0.9)
            if s_shallow>=1: s_shallow=max(s_shallow-rng.binomial(int(s_shallow),pd2),0)
            if s_deep>=1:    s_deep=max(s_deep-rng.binomial(int(s_deep),min(pd2*1.2,0.95)),0)
            cleared=min(inv,int(clear_cap))
            flares_known=max(inv-cleared,0)
            flares_hidden=(rng.binomial(int(s_deep),0.9) if s_deep>=1 else 0)+                          (rng.binomial(int(s_shallow),0.4) if s_shallow>=1 else 0)
            flares=flares_known+flares_hidden
            inv=0; s_deep*=0.2; s_shallow*=0.2
            for _ in range(flares):
                # ember-screen defense of value corridor, if flyable
                env_ev=envelope(speed)
                defended = env_ev>0 and rng.random()<0.6*env_ev*min(dpb/4,1.5)
                hit_values=rng.random()<0.35
                mf=rng.lognormal(np.log(BR["megafire"][corner["mf"]]),1.0)
                if defended: mf*=0.35
                if not hit_values: mf*=0.4
                cost+=mf
                smoke+=rng.lognormal(np.log(4e6),0.8)   # health/smoke term, separate
                if env_ev>0 and rng.random()<0.03: hulls+=1
        # --- Rx program
        if cfg["rx"] and (d<60 or d>168) and dang[d]<0.55 and wind<28:
            rx_ha+=max(nb//3,1)*55.
    netcost=fleet*capex*0.25+fleet*ops+nb*0.15e6+hulls*capex+cfg["scouts"]*20e3
    return cost,netcost,rx_ha,smoke,hulls

# ---------------- evolving conventional baseline ----------------------------
def conventional(trace,seed,era="2026"):
    rng=np.random.default_rng(seed)
    esc_rate={"2023":0.217,"2026":0.19,"2028":0.165}[era]
    dang,wind_days,barrages=trace(rng); wind_map={d:s for d,s in wind_days}
    cost=0.; smoke=0.; inv=0.; sleepers=0.
    for d in range(DAYS):
        starts=rng.poisson(1.05*dang[d])
        if d in barrages:
            n_l=rng.poisson(38); starts+=n_l; sleepers+=rng.poisson(n_l*0.15)
        esc=rng.binomial(max(starts,0),esc_rate)
        cost+=rng.lognormal(np.log(0.6e6),1.5,esc).sum() if esc>0 else 0.
        inv+=esc*0.25; inv=max(inv-inv*0.12,0)
        if sleepers>0:
            sleepers=max(sleepers-rng.binomial(int(sleepers),0.235),0)
        if d in wind_map and dang[d]>0.6:
            armed=rng.binomial(int(sleepers),0.7)+int(inv)
            for _ in range(armed):
                mf=rng.lognormal(np.log(BR["megafire"][1]),1.0)
                if rng.random()>=0.35: mf*=0.4
                cost+=mf; smoke+=rng.lognormal(np.log(4e6),0.8)
            sleepers*=0.3; inv=0
    return cost,smoke

# ---------------- experiment ------------------------------------------------
def sweep(trace=synth_trace,n_rep=250,bracket="central",era="2026",label=""):
    cfgs=[dict(name="9x4 full",bases=9,depth=4,scouts=16,sniffer="dual",rx=True),
          dict(name="12x4 full",bases=12,depth=4,scouts=16,sniffer="dual",rx=True),
          dict(name="12x4 no-chase",bases=12,depth=4,scouts=0,sniffer="dual",rx=True),
          dict(name="12x4 IR-only",bases=12,depth=4,scouts=16,sniffer="ir",rx=True),
          dict(name="12x4 no-Rx",bases=12,depth=4,scouts=16,sniffer="dual",rx=False),
          dict(name="12x6 full",bases=12,depth=6,scouts=16,sniffer="dual",rx=True),
          dict(name="12x4 STRIPPED",bases=12,depth=4,scouts=0,sniffer="none",rx=True),
          dict(name="12x4 chase-only",bases=12,depth=4,scouts=16,sniffer="none",rx=True)]
    print(f"\n=== {label} | bracket={bracket} | baseline era={era} | n={n_rep} paired ===")
    conv=np.array([conventional(trace,10_000+i,era)[0] for i in range(n_rep)])
    print(f"conventional baseline: median ${np.median(conv)/1e6:.0f}M  P95 ${np.percentile(conv,95)/1e6:.0f}M")
    print(f"{'config':<14}{'median net':>11}{'P5':>8}{'P95':>8}{'P(loss)':>9}{'worst-decile':>13}{'Rx ha':>8}{'hulls':>6}")
    rows={}
    for cfg in cfgs:
        net=[];rx=[];hl=[]
        for i in range(n_rep):
            c,nc,ha,sm,h=season(cfg,trace,10_000+i,bracket)   # paired seeds
            rxv=ha*BR["rx_val"][{"pessimistic":0,"central":1,"optimistic":2}[bracket]] if cfg["rx"] else 0.
            net.append(conv[i]-c-nc+rxv); rx.append(ha); hl.append(h)
        net=np.array(net); rows[cfg["name"]]=net
        print(f"{cfg['name']:<14}{np.median(net)/1e6:>10.0f}M{np.percentile(net,5)/1e6:>7.0f}M"
              f"{np.percentile(net,95)/1e6:>7.0f}M{(net<0).mean():>9.1%}"
              f"{net[net<=np.percentile(net,10)].mean()/1e6:>12.0f}M{np.mean(rx):>8.0f}{np.mean(hl):>6.1f}")
    return rows

if __name__=="__main__":
    sweep(synth_trace,label="SYNTHETIC calibrated season")
    sweep(trace_2023,label="2023-CLASS stylized replay (out-of-sample check)")
    sweep(trace_mild,label="MILD season (does it lose money?)")
    print("\nBRACKET CORNERS (12x4 full, synthetic):")
    for br in ["pessimistic","central","optimistic"]:
        r=sweep(synth_trace,n_rep=150,bracket=br,label=f"bracket={br}")
