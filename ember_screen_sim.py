"""ember_screen_sim.py — recovered from session transcript Sept 2026. Author: Ben Watson (Lucid), Salmon Arm BC.
See README.md for the result this sim supports. numpy only."""
import numpy as np
rng=np.random.default_rng(29)
# ==========================================================================
# EMBER SCREEN — can a drone picket make a containment line unbreachable?
# Setup: L=5 km defended line, fire upwind. Ember shower generates spot
#   fires beyond the line: Poisson rate lam /km/h (moderate 2, heavy 8,
#   extreme 20 — severe-run literature range), landing depth ~Exp(300 m),
#   capped 2 km (long-distance tail).
# Spot fire clock (kill cliff, dry receiving fuels):
#   age<30 min: 1 drop kills (p .97); <45: 2 drops; <60: 4 drops;
#   >60 min unkilled: BREACH (established behind the line).
# Picket: N Wasps staged evenly on the line. New spot detected after ~3 min
#   (IR overwatch). Nearest free drone flies (24.7 m/s), drops; each extra
#   drop = extra cycle. Water cycle: 10 min (source ~4 km).
# Question: P(hold 12 h) vs N and shower intensity; drops used;
#   defend-vs-lose economics.
# ==========================================================================
V=24.7; L=5e3; T=12*3600; DETECT=180.; CYCLE=600.
def drops_needed(age_min):
    if age_min<30: return 1
    if age_min<45: return 2
    if age_min<60: return 4
    return 99
def run(N,lam,n_rep=600):
    breaches=0; drops_tot=0; spots_tot=0
    stations=np.linspace(L/(2*N),L-L/(2*N),N)
    for _ in range(n_rep):
        n_spots=rng.poisson(lam*(L/1e3)*(T/3600))
        t_ign=np.sort(rng.uniform(0,T,n_spots))
        x=rng.uniform(0,L,n_spots); y=np.minimum(rng.exponential(300,n_spots),2000)
        free=np.zeros(N); pos=stations.copy(); breach=False; dr=0
        for i in range(n_spots):
            t_det=t_ign[i]+DETECT
            k=int(np.argmin(np.maximum(free,t_det)+np.abs(pos-x[i])/V))
            start=max(free[k],t_det)
            arr=start+ (abs(pos[k]-x[i])+y[i])/V
            age=(arr-t_ign[i])/60
            nd=drops_needed(age)
            if nd>4: breach=True; break
            # subsequent drops add cycles; re-check age at last drop
            t_done=arr+(nd-1)*CYCLE
            if (t_done-t_ign[i])/60>60 and nd>1:
                nd2=drops_needed((t_done-t_ign[i])/60)
                if nd2>4: breach=True; break
            if rng.random()>0.97**nd*1.0 and rng.random()<0.15:
                # rare failed kill despite drops -> rekindle counts as new late spot
                if (t_done-t_ign[i])/60+15>60: breach=True; break
            dr+=nd; free[k]=t_done+CYCLE; pos[k]=x[i]
        if breach: breaches+=1
        drops_tot+=dr; spots_tot+=n_spots
    return breaches/n_rep, drops_tot/n_rep, spots_tot/n_rep
print(f"{'picket N (5 km line)':>21}{'shower':>10}{'spots/12h':>10}{'P(breach)':>11}{'drops used':>11}")
for lam,lbl in [(2,'moderate'),(8,'heavy'),(20,'extreme')]:
    for N in [2,4,6,8,12]:
        pb,dr,sp=run(N,lam)
        print(f"{N:>21}{lbl:>10}{sp:>10.0f}{pb:>11.1%}{dr:>11.0f}")
    print()


print("extreme shower, extended sweep:")
for N in [16,20,24,28]:
    pb,dr,sp=run(N,20)
    print(f"{N:>21}{'extreme':>10}{sp:>10.0f}{pb:>11.1%}{dr:>11.0f}")
# capacity law: service rate per drone ~ 3600/(cycle+travel) vs arrival rate
mu=3600/(600+40); 
for lam in [2,8,20]:
    arr=lam*5
    print(f"shower {lam:>2}/km/h: arrival {arr:>3.0f}/h, min drones (arrival/mu) = {arr/mu:.1f}, sim knee incl. surge margin ~ {arr/mu*1.35:.0f}")
