"""
Fire steering simulation — refraction, deflection and waveguides.

Builds on fuel_pattern_sim.py (same arrival-time solver, same town). Instead of
slowing the front with a maze, these layouts try to BEND it: oblique breaks that
act as prisms, a chevron (snowplow) that splits the head into two flanks driven
to the sides, and a corridor of fast fuel (a waveguide) that gives the fire a
quicker road somewhere other than the town.

All treated layouts use the same treated AREA (~10% of the approach) as a
perpendicular single break, so the comparison is geometry only. The fast corridor
is 100 m wide with 3x the untreated rate of spread (grass-like fuel).

Extra metric: LATERAL OFFSET — how far (km) from the town centre the fire first
reaches the downwind edge. Positive = the fire's first arrival was pushed to the
side, i.e. the head was steered.

Note: a 60-degree break that spans the width is longer than the approach band, so it
runs from corner to corner of the grid (thinner, for the same area). It stays clear of
the ignition line and the town frontage.

Author: Ben Watson (Lucid), Salmon Arm BC. numpy only.
Run: python3 fuel_steer_sim.py > fuel_steer_results.txt   (about a minute)
"""
import numpy as np, sys, time
import fuel_pattern_sim as F

FRAC=0.10

def line_mask(p0,p1,width_cells):
    """Cells within width/2 of segment p0-p1 (cell coords)."""
    yy,xx=np.meshgrid(np.arange(F.NY),np.arange(F.NX))
    p0=np.array(p0,float); p1=np.array(p1,float); d=p1-p0; L2=d@d
    t=np.clip(((xx-p0[0])*d[0]+(yy-p0[1])*d[1])/L2,0,1)
    px=p0[0]+t*d[0]; py=p0[1]+t*d[1]
    return np.hypot(xx-px,yy-py)<=width_cells/2

def layout(kind,rng=None):
    m=np.ones((F.NX,F.NY)); x0,x1=int(0.2*F.NX),int(0.8*F.NX); band=x1-x0
    area=FRAC*band*F.NY                       # cells to treat, same for every break layout
    xc,yc=(x0+x1)//2,F.NY//2
    if kind=="none": return m
    if kind=="perpendicular break":
        w=area/F.NY; m[line_mask((xc,0),(xc,F.NY-1),w)]=F.TREATED_M
    elif kind.startswith("oblique"):          # one straight break tilted phi from across-wind
        phi=np.radians(float(kind.split()[1]))
        half=F.NY/2; dx=half*np.tan(phi)      # runs from (xc-dx, 0) to (xc+dx, NY): spans the width
        length=np.hypot(2*dx,F.NY); w=area/length
        m[line_mask((xc-dx,0),(xc+dx,F.NY-1),w)]=F.TREATED_M
    elif kind=="chevron":                     # V with the apex pointing into the wind, arms to the edges
        dx=F.NY/2*np.tan(np.radians(45)); length=2*np.hypot(dx,F.NY/2); w=area/length
        apex=(xc-dx/2,yc)
        m[line_mask(apex,(xc+dx/2,0),w)]=F.TREATED_M; m[line_mask(apex,(xc+dx/2,F.NY-1),w)]=F.TREATED_M
    elif kind=="corridor only":
        m[line_mask((x0,yc),(F.NX-1,F.NY-1),5)]=3.0    # 100 m fast lane from mid-approach to the far top corner
    elif kind=="chevron + corridor":
        m=layout("chevron"); m[line_mask((x0,yc),(F.NX-1,F.NY-1),5)]=3.0
    elif kind=="oblique 45 + corridor":
        m=layout("oblique 45"); m[line_mask((x0,yc),(F.NX-1,F.NY-1),5)]=3.0
    return m

def lateral_offset(t):
    edge=t[F.NX-1,:]; y=int(np.argmin(edge))
    return abs(y-F.NY//2)*F.CELL/1000

def run(kind,regime,n_rep):
    res=[]
    for r in range(n_rep):
        rng=np.random.default_rng(500*r+len(kind)+len(regime))
        t=F.arrival(layout(kind),regime,rng); mm=F.metrics(t); mm['lat']=lateral_offset(t); res.append(mm)
    g=lambda k: float(np.nanmean([x[k] for x in res])) if np.isfinite([x[k] for x in res]).any() else np.nan
    return dict(kind=kind,first=g('first'),half=g('half'),frac=g('frac'),align=g('align'),lat=g('lat'),burned=g('burned'))

KINDS=("none","perpendicular break","oblique 30","oblique 45","oblique 60","chevron","corridor only","chevron + corridor","oblique 45 + corridor")

if __name__=="__main__":
    t0=time.time(); quick="--quick" in sys.argv; n=2 if quick else 5
    for regime in (("none","heavy") if not quick else ("none",)):
        print(f"\n=== spotting: {regime} | treated area {FRAC:.0%} of the approach for every break layout ===")
        print(f"{'layout':<24}{'1st arr h':>10}{'half h':>8}{'reached':>9}{'INTENS':>7}{'lateral km':>11}{'burned ha':>10}")
        base=None
        for kind in KINDS:
            row=run(kind,regime,n)
            if kind=="none": base=row['align']
            rel=row['align']/base if base else np.nan
            print(f"{kind:<24}{row['first']:>10.2f}{row['half']:>8.2f}{row['frac']:>9.0%}{rel:>7.2f}{row['lat']:>11.2f}{row['burned']:>10.0f}")
    print(f"\n({time.time()-t0:.0f} s)")
