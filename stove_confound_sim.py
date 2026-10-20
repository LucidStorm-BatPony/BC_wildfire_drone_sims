"""Woodstove confounder sensitivity — worst-case policy test.

A damped-down overnight woodstove IS smoldering wood combustion: same CO,
same guaiacol-family VOCs. The dual-species AND gate cannot distinguish a
stove from a sleeper fire by chemistry, and in heating season a cluster of
homes chemically blinds its own drainage.

This script quantifies the MOST conservative possible mitigation: chemically
exclude every catchment containing any structure (nose fully disabled there;
IR-only 0.15/night), taking no credit for seasonal stove inactivity (July
stoves are cold), source mapping (structures are static and GPS-known), or
night-to-night novelty baselining (stove plumes recur; sleepers are new
sources). Real operations would use all three, so these numbers are a floor.

Result: at a realistic 10-20% inhabited fraction for lightning-fire
catchments, wind-day megafire exposure rises from ~2% to ~3-5% — the
headline claim degrades to "low single digits," not to failure. The nose's
marginal value concentrates in remote catchments, which the exclusion policy
never touches; excluded catchments retain the compounding IR floor
(0.15/night over the ~20+ nights a sleeper must survive is >96% cumulative).

Requires numpy only.
"""
import numpy as np

rng = np.random.default_rng(11)

def sigmas_F(x):
    """Pasquill-Gifford class F (very stable night) dispersion, x in metres."""
    return 0.04*x*(1+1e-4*x)**-0.5, 0.016*x*(1+3e-4*x)**-1.0

def excess_ppb(d, channeled=True):
    """Centerline CO excess (ppb) at distance d from a ~1 kg/h smolder,
    u=1 m/s drainage flow; valley walls cap lateral spread when channeled."""
    sy, sz = sigmas_F(d)
    if channeled:
        sy = min(sy, 50.0)
    return 0.055/(np.pi*1.0*sy*sz)*1e6/1.145

def p_cross(e, thresh):
    """Detection probability per patrol pass vs plume excess and threshold."""
    if e > 3*thresh: return 0.8
    if e > thresh:   return 0.6
    if e > 0.4*thresh: return 0.15
    return 0.0

def nightly_pdet(inhab_frac, n=150000):
    """Fused per-night kill probability with inhabited catchments chemically
    excluded. Terrain mix and IR floor as sniffer_patrol_sim.py."""
    r = rng.random(n); d = rng.uniform(300, 6000, n); p = np.zeros(n)
    chan = r < 0.75
    plat = (r >= 0.75) & (r < 0.90)          # plateau: open-terrain dilution
    inhab = rng.random(n) < inhab_frac
    e  = np.array([excess_ppb(x, True)  for x in d])
    eo = np.array([excess_ppb(min(x, 2000), False) for x in d])
    p[chan] = [p_cross(v, 8) for v in e[chan]]     # dual-species threshold
    p[plat] = [p_cross(v, 8) for v in eo[plat]]
    p[inhab] = 0.0                            # worst case: nose off entirely
    return (1 - (1 - p*0.85)*(1 - 0.15)).mean()   # IR localization + IR floor

def season_exposure(pdet, n_rep=30000):
    """Wind-day P(>=1 sleeper flare): 3 barrages, ~21 sleepers, wind day 35."""
    ex = np.zeros(n_rep)
    for b_day, n_mean in [(0, 7), (15, 7), (30, 7)]:
        n = rng.poisson(n_mean, n_rep); alive = n.astype(float)
        for _ in range(35 - b_day):
            alive -= rng.binomial(np.maximum(alive.astype(int), 0), pdet)
            gone = rng.binomial(np.maximum(alive.astype(int), 0), 0.235)
            alive = np.maximum(alive - gone, 0)
        ex += rng.binomial(np.maximum(alive.astype(int), 0), 0.7)
    return (ex >= 1).mean()

if __name__ == "__main__":
    print(f"{'inhabited catchment frac':>26}{'p_det/night':>13}{'wind-day P(>=1)':>17}")
    for f in [0.0, 0.10, 0.20, 0.30, 0.50]:
        pn = nightly_pdet(f)
        print(f"{f:>26.0%}{pn:>13.2f}{season_exposure(pn):>17.1%}")
