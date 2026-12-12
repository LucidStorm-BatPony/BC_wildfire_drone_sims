"""
Fuel-pattern ("Aikido") simulation — does a pattern of small treated patches
spend a fire's coherence before it reaches a town?

Model: fire arrival time on a 20 m grid (3 km across-wind x 5 km along-wind),
solved as a shortest-time problem (Dijkstra on a 32-direction stencil), so the
spread ellipse is exact: head : flank : back rate of spread = 1 : 0.18 : 0.10
(wind-driven, length/breadth ~3). Fire starts as a 400 m line on the upwind
edge; a 1 km "town" segment sits on the downwind edge. A treated patch keeps
5% of the untreated rate of spread (thinned or recently burned ground).

Spotting is stochastic and event-driven: every ignited cell may loft an ember
(probability set so successful spots ~= lambda per km of front per hour, the
same regimes as ember_screen_sim.py), landing downwind at an exponential
distance (mean L_SPOT) and starting a new front after a short delay.

Patterns compared at equal treated fraction: none, random patches, one solid
fuel break, staggered strips across the wind with a seam (each row blocks half
the width) or as a maze (each row blocks 60%, so no wind-aligned straight path
exists — the Finney 2001 condition), "confetti" (~3 ha discs on an offset
lattice) and big patches (~80 ha discs).

Town metrics: first-arrival time, time to reach half the frontage, fraction
reached within 12 h, and INTENS = arrival intensity relative to the untreated
run, from the local front speed at the town (eikonal: speed = 1/|grad t|;
Byram's fireline intensity is proportional to the front's normal speed). 1.0 =
the same aligned head the untreated run delivers; ~0.2 = arrived as flanks.

Known limit: the solver's longer steps (up to 3 cells) check only the cell they land on, so
the single-cell "random" patches leak a little. Every structured pattern here is at least 4
cells (80 m) thick across the wind's path, wider than the longest step.

Author: Ben Watson (Lucid), Salmon Arm BC. numpy only.
Run: python3 fuel_pattern_sim.py > fuel_pattern_results.txt   (about 7 minutes; --quick for a short check)
"""
import numpy as np, heapq, sys, time

CELL=20.0                     # m
NX,NY=250,150                 # along-wind x across-wind cells (5 km x 3 km)
R_HEAD=0.30                   # m/s head rate of spread (~1 km/h, strong surface run)
F_BACK=0.10                   # back ROS as fraction of head (flank follows from the ellipse)
TREATED_M=0.05                # ROS multiplier inside a treated patch
T_MAX=12*3600.0               # horizon
TOWN_W=50                     # town frontage, cells (1 km), centred on the downwind edge
SPOT_DELAY=300.0              # s for a landed ember to become a spreading front
P_SPOT_IGN=0.6                # ignition probability where an ember lands on untreated fuel
# spotting regimes: (mean landing distance m, successful spots per km of front per hour)
REGIMES={"none":(0,0),"moderate":(100,2),"heavy":(300,8),"extreme":(1500,20)}

# 32-direction stencil and the ellipse ROS fraction toward each
OFFS=[(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1),
      (2,1),(1,2),(-1,2),(-2,1),(-2,-1),(-1,-2),(1,-2),(2,-1),
      (3,1),(1,3),(-1,3),(-3,1),(-3,-1),(-1,-3),(1,-3),(3,-1),
      (3,2),(2,3),(-2,3),(-3,2),(-3,-2),(-2,-3),(2,-3),(3,-2)]   # 32 directions
def ellipse_frac(theta):
    """Huygens ellipse from a focus: head=1, back=F_BACK; flank from geometry (~0.18)."""
    a=(1+F_BACK)/2; c=(1-F_BACK)/2; b2=a*a-c*c
    return b2/(a-c*np.cos(theta))
FRAC=np.array([ellipse_frac(np.arctan2(dy,dx)) for dx,dy in OFFS])
DIST=np.array([CELL*np.hypot(dx,dy) for dx,dy in OFFS])

# ---------------------------------------------------------------- patterns
def pattern(kind,frac,rng):
    """Fuel multiplier m[x,y]; treated cells get TREATED_M. Laid in the middle 60% of
    the run (not on the fire line, not in the town)."""
    m=np.ones((NX,NY)); x0,x1=int(0.2*NX),int(0.8*NX); band=x1-x0
    if kind=="none" or frac==0: return m
    if kind=="random":
        m[x0:x1][rng.random((band,NY))<frac]=TREATED_M
    elif kind=="single break":
        w=max(1,int(round(frac*band))); xs=x0+band//2-w//2; m[xs:xs+w,:]=TREATED_M
    elif kind in ("strips (seam)","strips (maze)"):   # staggered strips across the wind
        nrow=6; cover=0.5 if kind=="strips (seam)" else 0.6   # fraction of the width each row blocks
        seg=int(NY*cover); w=max(1,int(round(frac*band/(nrow*cover))))
        for i in range(nrow):
            xs=x0+int((i+0.5)*band/nrow)-w//2
            ys=0 if i%2==0 else NY-seg                    # alternate rows block opposite sides;
            m[xs:xs+w,ys:ys+seg]=TREATED_M                # cover>0.5 leaves no wind-aligned straight path
    elif kind in ("confetti","big patches"):        # discs on an offset lattice: ~3 ha or ~80 ha
        r=5 if kind=="confetti" else 25
        area=np.pi*r*r; pitch=max(np.sqrt(area/frac/0.866),2*r+1)
        yy,xx=np.meshgrid(np.arange(NY),np.arange(NX))
        row=0; x=x0+r
        while x<x1-r:
            y=(row%2)*pitch/2
            while y<NY:
                m[((xx-x)**2+(yy-y)**2)<=r*r]=TREATED_M; y+=pitch
            x+=pitch*0.866; row+=1
    return m

# ---------------------------------------------------------------- arrival-time solver
def arrival(m,regime,rng,ign_half=10):
    L,lam=REGIMES[regime]
    # ember emission per ignited cell: cells ignite at ~ (front km * ROS * 3600 / cell area) per hour
    q=0 if lam==0 else lam/(1000*R_HEAD*3600/(CELL*CELL))/P_SPOT_IGN
    t=np.full((NX,NY),np.inf); done=np.zeros((NX,NY),bool)
    y0=NY//2; heap=[]
    for y in range(y0-ign_half,y0+ign_half): t[0,y]=0.0; heapq.heappush(heap,(0.0,0,y))
    while heap:
        tc,x,y=heapq.heappop(heap)
        if done[x,y] or tc>t[x,y] or tc>T_MAX: continue
        done[x,y]=True
        for k,(dx,dy) in enumerate(OFFS):
            nx,ny=x+dx,y+dy
            if 0<=nx<NX and 0<=ny<NY and not done[nx,ny]:
                tn=tc+DIST[k]/(R_HEAD*FRAC[k]*m[nx,ny])
                if tn<t[nx,ny]: t[nx,ny]=tn; heapq.heappush(heap,(tn,nx,ny))
        if q>0 and rng.random()<q:                                  # loft an ember
            d=rng.exponential(L)/CELL; lat=rng.normal(0,0.25*L/CELL+1)
            nx,ny=int(min(x+d,NX-1)),int(np.clip(y+lat,0,NY-1))
            if not done[nx,ny] and rng.random()<P_SPOT_IGN*m[nx,ny]:
                tn=tc+L/10.0+SPOT_DELAY                             # ~10 m/s ember flight + delay
                if tn<t[nx,ny]: t[nx,ny]=tn; heapq.heappush(heap,(tn,nx,ny))
    return t

def alignment(t):
    """Local front speed / head speed near the town from the eikonal gradient."""
    tt=np.where(np.isfinite(t),t,np.nan)
    gx,gy=np.gradient(tt,CELL)
    speed=1/np.hypot(gx,gy)
    win=speed[NX-8:NX-2,NY//2-TOWN_W//2:NY//2+TOWN_W//2]
    return np.nanmean(np.clip(win/R_HEAD,0,1.2))

def metrics(t):
    tt=t[NX-1,NY//2-TOWN_W//2:NY//2+TOWN_W//2]; reached=tt<=T_MAX
    srt=np.sort(tt)
    return dict(first=tt.min()/3600 if reached.any() else np.nan,
                half=srt[len(srt)//2]/3600 if reached.mean()>0.5 else np.nan,
                frac=reached.mean(), align=alignment(t) if reached.any() else np.nan,
                burned=(t<=T_MAX).sum()*CELL*CELL/1e4)

# ---------------------------------------------------------------- experiment
def sweep(n_rep=5,regimes=("none","moderate","heavy","extreme"),fracs=(0.1,0.2,0.3),
          kinds=("none","random","single break","strips (seam)","strips (maze)","confetti","big patches")):
    rows=[]; base={}
    for reg in regimes:
        print(f"\n=== spotting: {reg} (mean {REGIMES[reg][0]} m, ~{REGIMES[reg][1]} spots/km/h) ===")
        print(f"{'pattern':<16}{'treated':>8}{'1st arr h':>10}{'half h':>8}{'reached':>9}{'INTENS':>7}{'burned ha':>10}")
        for kind in kinds:
            for frac in ((0,) if kind=="none" else fracs):
                res=[]
                for r in range(n_rep):
                    rng=np.random.default_rng(1000*r+int(frac*100)+len(reg))
                    res.append(metrics(arrival(pattern(kind,frac,rng),reg,rng)))
                g=lambda k: float(np.nanmean([x[k] for x in res])) if np.isfinite([x[k] for x in res]).any() else np.nan
                row=dict(regime=reg,kind=kind,frac=frac,first=g('first'),half=g('half'),reached=g('frac'),align=g('align'),burned=g('burned'))
                if kind=="none": base[reg]=row['align']
                row['rel']=row['align']/base[reg]
                rows.append(row)
                print(f"{kind:<16}{frac:>8.0%}{row['first']:>10.2f}{row['half']:>8.2f}{row['reached']:>9.0%}{row['rel']:>7.2f}{row['burned']:>10.0f}")
    return rows

if __name__=="__main__":
    t0=time.time(); quick="--quick" in sys.argv
    # sanity: untreated, no spotting -> 5 km at 0.3 m/s should arrive at ~4.6 h. Alignment comes out a
    # little under 1 because the front is curved across the town's 1 km frontage; INTENS below is
    # reported relative to this untreated run, so the curvature cancels.
    t=arrival(pattern("none",0,np.random.default_rng(0)),"none",np.random.default_rng(0)); mm=metrics(t)
    print(f"sanity (no treatment, no spotting): first arrival {mm['first']:.2f} h (expect ~4.6), "
          f"alignment {mm['align']:.2f} (a little under 1: the front is curved across the town)")
    sweep(n_rep=2 if quick else 5, regimes=("none","heavy") if quick else ("none","moderate","heavy","extreme"),
          fracs=(0.2,) if quick else (0.1,0.2,0.3,0.45))
    print(f"\n({time.time()-t0:.0f} s)")
