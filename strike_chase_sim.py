"""strike_chase_sim.py — recovered from session transcript Sept 2026. Author: Ben Watson (Lucid), Salmon Arm BC.
See README.md for the result this sim supports. numpy only."""
import numpy as np
rng=np.random.default_rng(17)
# ==========================================================================
# STRIKE-CHASING — zero-latency lightning response.
# Barrage: 1500 CG strikes / 24 h on the 100x70 km zone (July-2026 class).
# CLDN: 92% detection efficiency, ~300 m median location error.
# Ignition prob per strike ~1.5% dry -> ~22 ignitions; 15% become holdovers
#   under baseline (smolder undetected), 85% show smoke in 0.5-6 h.
# Ignition risk is CONCENTRATED: strikes land in fuel/dryness cells; model
#   per-strike ignition prob lognormal so top-ranked strikes carry most risk
#   (rank by fuel dryness + strike current proxies).
# Chase doctrine: K aircraft work ranked strike list; travel at 24.7 m/s
#   between strikes (mean leg ~ depends on density), 2 min IR verify each;
#   smolder found -> 1 drop kill (10 min incl. water cycle amortized).
# Compare: baseline (smoke-report detection, 8-25 min + holdover leak)
#   vs chase policies. Metrics: ignitions killed pre-smoke, sleepers
#   prevented, aircraft-hours spent, escapes (fires reaching attack while
#   chase busy is handled by rest of fleet - we count chase burden only).
# ==========================================================================
ZONE=np.array([100e3,70e3]); V=24.7
def barrage(n_strikes=1500):
    xy=rng.uniform([0,0],ZONE,(n_strikes,2))
    # concentrated ignition risk: lognormal, calibrated to ~1.5% mean
    p_ign=np.minimum(rng.lognormal(np.log(0.006),1.3,n_strikes),0.6)
    p_ign*=0.015/p_ign.mean()
    detected=rng.random(n_strikes)<0.92          # CLDN efficiency
    ign=rng.random(n_strikes)<p_ign
    holdover=ign&(rng.random(n_strikes)<0.15)
    return xy,p_ign,detected,ign,holdover
def chase(xy,p_ign,detected,K,hours_budget=12.0,verify_min=2.0):
    # rank detected strikes by modelled ignition prob (dryness map proxy:
    # assume ranking correlates with truth, rho via noisy score)
    score=p_ign*np.exp(rng.normal(0,0.5,len(p_ign)))   # imperfect ranking
    idx=np.argsort(-score); idx=idx[detected[idx]]
    # greedy nearest-neighbour routing per aircraft over ranked list top-M
    visited=np.zeros(len(xy),bool)
    t_per=np.zeros(K); pos=np.tile(ZONE/2,(K,1)); order=[]
    for i in idx:
        k=np.argmin(t_per)                     # next free aircraft
        leg=np.linalg.norm(xy[i]-pos[k])/V/3600
        t_new=t_per[k]+leg+verify_min/60
        if t_new>hours_budget: continue
        t_per[k]=t_new; pos[k]=xy[i]; visited[i]=True; order.append(i)
    return visited,t_per.sum()
def run(K,n_rep=400):
    killed=[];slept=[];hours=[];frac_ign_visited=[]
    for _ in range(n_rep):
        xy,p,det,ign,hold=barrage()
        vis,h=chase(xy,p,det,K)
        # visited ignition -> killed pre-smoke (young smolder, 1 drop, p_kill .97)
        k=(vis&ign&(rng.random(len(xy))<0.97))
        killed.append(k.sum()/max(ign.sum(),1))
        slept.append((hold&~k).sum())
        hours.append(h); frac_ign_visited.append((vis&ign).sum()/max(ign.sum(),1))
    return np.mean(killed),np.mean(slept),np.mean(hours),np.mean(frac_ign_visited)
xy,p,det,ign,hold=barrage()
print(f"barrage anatomy: 1500 strikes -> ~{1500*0.015:.0f} ignitions, "
      f"~{1500*0.015*0.15:.1f} holdovers seeded (baseline)")
print(f"top 20% of strikes by true risk carry "
      f"{np.sort(p)[::-1][:300].sum()/p.sum():.0%} of ignition probability\n")
print(f"{'chase aircraft':>15}{'ign killed pre-smoke':>22}{'sleepers left':>15}{'a/c-hours':>11}")
b_sleep=1500*0.015*0.15
print(f"{'none (baseline)':>15}{'0%':>22}{b_sleep:>15.1f}{'0':>11}")
for K in [2,4,6,8,12]:
    fk,sl,h,fv=run(K)
    print(f"{K:>15}{fk:>21.0%}{sl:>15.1f}{h:>11.0f}")


# ==========================================================================
# PART B — ranking quality + net queue economics + season integration
# ==========================================================================
def run2(K,rank_sigma,n_rep=400):
    killed=[];slept=[];hours=[]
    for _ in range(n_rep):
        xy,p,det,ign,hold=barrage()
        score=p*np.exp(rng.normal(0,rank_sigma,len(p)))
        idx=np.argsort(-score); idx=idx[det[idx]]
        visited=np.zeros(len(xy),bool); t_per=np.zeros(K); pos=np.tile(ZONE/2,(K,1))
        for i in idx:
            k=np.argmin(t_per)
            leg=np.linalg.norm(xy[i]-pos[k])/V/3600
            tn=t_per[k]+leg+2.0/60
            if tn>12.0: continue
            t_per[k]=tn; pos[k]=xy[i]; visited[i]=True
        kk=(visited&ign&(rng.random(len(xy))<0.97))
        killed.append(kk.sum()); slept.append((hold&~kk).sum()); hours.append(t_per.sum())
    return np.mean(killed),np.mean(slept),np.mean(hours)
print("\nPART B1 — ranking quality (K=8 chase aircraft):")
print(f"{'ranking':>28}{'ign killed':>12}{'sleepers left':>15}")
for lbl,s in [("today (noisy, s=0.5)",0.5),("good fuel maps (s=0.25)",0.25),("near-perfect (s=0.05)",0.05)]:
    k,sl,h=run2(8,s)
    print(f"{lbl:>28}{k:>12.1f}{sl:>15.1f}")
# net queue economics: each pre-smoke kill avoids a later dispatch:
# median dispatch ~ transit 15 min + drops (kill-cliff: 2-5 drops at 30-120min
# age, ~12 min/drop cycle) ~ 40-75 min ~ 0.9 a/c-h; escalations cost much more.
k8,s8,h8=run2(8,0.5)
avoided=k8*0.9
print(f"\nPART B2 — net cost (K=8): chase spends {h8:.0f} a/c-h,")
print(f"  avoids ~{k8:.1f} dispatches x ~0.9 a/c-h = {avoided:.0f} a/c-h of later attack")
print(f"  net chase premium: {h8-avoided:.0f} a/c-h per barrage — buys kills at the")
print(f"  cliff bottom (0.97 one-drop) instead of mid-cliff, plus {3.4-s8:.1f} fewer sleepers")
# season: sleepers 3 barrages, chase + dual-species patrol
def season(pdet,sleepers_per,n_rep=30000):
    ex=np.zeros(n_rep)
    for b in [0,15,30]:
        n=rng.poisson(sleepers_per*7/3.4,n_rep); a=n.astype(float)  # rescale to season-model barrage size
        for _ in range(35-b):
            a-=rng.binomial(np.maximum(a.astype(int),0),pdet)
            a=np.maximum(a-rng.binomial(np.maximum(a.astype(int),0),0.235),0)
        ex+=rng.binomial(np.maximum(a.astype(int),0),0.7)
    return (ex>=1).mean()
print("\nPART B3 — wind-day exposure, chase and patrol combined (season model):")
for lbl,pd,sp in [("no patrol, no chase",0.0,3.4),("dual-species patrol only",0.56,3.4),
                  ("chase only (K=8)",0.0,1.8),("chase + dual-species patrol",0.56,1.8)]:
    print(f"  {lbl:<30} {season(pd,sp):>6.1%}")
