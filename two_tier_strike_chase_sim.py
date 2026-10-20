"""two_tier_strike_chase_sim.py — recovered from session transcript Sept 2026. Author: Ben Watson (Lucid), Salmon Arm BC.
See README.md for the result this sim supports. numpy only."""
import numpy as np
rng=np.random.default_rng(23)
# ==========================================================================
# TWO-TIER STRIKE CHASE — scouts sense, Wasps shoot.
# Scout tier: small IR quads/fixed-wing, ~$20K each, cruise 20 m/s,
#   2 min verify per strike, 12 h barrage window (battery swaps at bases
#   folded into an 85% availability factor).
# Shooter tier: W Wasps on confirmation call only. Sortie = launch 4 min +
#   transit from nearest of 12 bases + 1-drop kill (p=.97) + cycle; ~0.6 h.
# Barrage as before: 1500 strikes/24h, ~22 ignitions, 15% holdover-prone.
# Metrics: ignitions killed pre-smoke, fire age at kill, sleepers left,
#   scout-hours, WASP-hours (the scarce asset), scout capex.
# ==========================================================================
ZONE=np.array([100e3,70e3]); VS=20.0
BASES=np.array([[x,y] for x in np.linspace(12e3,88e3,4) for y in np.linspace(12e3,58e3,3)])
def barrage(n=1500):
    xy=rng.uniform([0,0],ZONE,(n,2))
    p=np.minimum(rng.lognormal(np.log(0.006),1.3,n),0.6); p*=0.015/p.mean()
    det=rng.random(n)<0.92; ign=rng.random(n)<p; hold=ign&(rng.random(n)<0.15)
    return xy,p,det,ign,hold
def run(S,W,n_rep=400):
    killed=[];slept=[];s_h=[];w_h=[];age=[]
    for _ in range(n_rep):
        xy,p,det,ign,hold=barrage()
        score=p*np.exp(rng.normal(0,0.5,len(p)))
        idx=np.argsort(-score); idx=idx[det[idx]]
        # scouts route ranked list, greedy nearest-free
        t=np.zeros(S); pos=np.tile(ZONE/2,(S,1))
        confirm=[]                                  # (time, strike)
        vis=np.zeros(len(xy),bool)
        for i in idx:
            k=np.argmin(t)
            tn=t[k]+np.linalg.norm(xy[i]-pos[k])/VS/3600+2/60
            if tn>12*0.85: continue
            t[k]=tn; pos[k]=xy[i]; vis[i]=True
            if ign[i]: confirm.append((tn,i))
        # wasps service confirmations in time order
        confirm.sort(); wt=np.zeros(W); kk=np.zeros(len(xy),bool); ages=[]
        wh=0.0
        for tc,i in confirm:
            k=np.argmin(np.maximum(wt,tc))
            start=max(wt[k],tc)
            trans=np.min(np.linalg.norm(BASES-xy[i],axis=1))/24.7/3600
            arrive=start+4/60+trans
            wt[k]=arrive+0.35                       # drop + cycle margin
            wh+=(4/60+trans+0.35)
            if rng.random()<0.97: kk[i]=True; ages.append(arrive)
        killed.append(kk.sum()); slept.append((hold&~kk).sum())
        s_h.append(t.sum()); w_h.append(wh); age.append(np.mean(ages) if ages else np.nan)
    return (np.mean(killed),np.mean(slept),np.mean(s_h),np.mean(w_h),
            np.nanmean(age))
print("baseline: ~22 ignitions, 3.4 sleepers seeded; heavy-only chase (K=8 Wasps): 11 kills, 96 Wasp-h\n")
print(f"{'scouts':>7}{'wasps on-call':>14}{'ign killed':>11}{'sleepers':>9}{'scout-h':>9}{'WASP-h':>8}{'kill age(h)':>12}{'scout capex':>13}")
for S,W in [(4,2),(8,2),(8,4),(12,4),(16,4),(24,6)]:
    k,sl,sh,wh,ag=run(S,W)
    print(f"{S:>7}{W:>14}{k:>11.1f}{sl:>9.1f}{sh:>9.0f}{wh:>8.0f}{ag:>12.1f}{'$'+str(S*20)+'K':>13}")
