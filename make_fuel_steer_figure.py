"""Figure for fuel_steer_sim: arrival-time maps for three layouts with the same treated area, no spotting:
a perpendicular break, a 60-degree oblique break, and a fast-fuel corridor. Writes fuel_steer.png (~10 s)."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import fuel_pattern_sim as F, fuel_steer_sim as S

X = np.arange(F.NX) * F.CELL / 1000; Y = np.arange(F.NY) * F.CELL / 1000
run = lambda kind: F.arrival(S.layout(kind), "none", np.random.default_rng(0))   # no spotting: no randomness
base = F.metrics(run("none"))["first"]

fig, axs = plt.subplots(1, 3, figsize=(13, 4.1), dpi=150)
for ax, kind in zip(axs, ("perpendicular break", "oblique 60", "corridor only")):
    m = S.layout(kind); t = run(kind); mm = F.metrics(t); lat = S.lateral_offset(t)
    ax.imshow((m < 1).T, origin='lower', extent=[0, X[-1], 0, Y[-1]], cmap='Greys', alpha=0.55, aspect='auto')
    if (m > 1).any():
        ax.imshow(np.ma.masked_where((m <= 1).T, np.ones_like(m).T), origin='lower', extent=[0, X[-1], 0, Y[-1]],
                  cmap='Reds', vmin=0, vmax=3, alpha=0.6, aspect='auto')
    th = np.where(np.isfinite(t), t / 3600, np.nan)
    cs = ax.contour(X, Y, th.T, levels=np.arange(0, 12.5, 0.5), cmap='YlOrRd', linewidths=0.9)
    ax.clabel(cs, levels=[2, 4, 6, 8, 10], fmt='%g h', fontsize=7)
    ax.add_patch(plt.Rectangle((X[-1] - 0.08, Y[-1] / 2 - 0.5), 0.08, 1.0, color='#1f4e79'))
    ax.text(X[-1] - 0.12, Y[-1] / 2, 'town', color='#1f4e79', ha='right', va='center', fontsize=8, fontweight='bold')
    title = {"perpendicular break": f"Perpendicular break, 10% area: town at {mm['first']:.1f} h",
             "oblique 60": f"Oblique break (60°), same area: first hit {lat:.1f} km to the side,\n"
                           f"town at {mm['first']:.1f} h: steered, not spared",
             "corridor only": f"Fast corridor (3x fuel): fire reaches the town at {mm['first']:.1f} h,\n"
                              f"{base - mm['first']:.1f} h EARLIER than untreated ({base:.1f} h)"}[kind]
    ax.set_title(title, fontsize=9)
    ax.set_xlabel('km along wind')
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
axs[0].set_ylabel('km across wind')
fig.text(0.01, 0.01, "Grey = treated (5% spread rate); red band = fast corridor (3x). Wind and fire from the left. "
         "Arrival-time contours every 30 min. No spotting.", fontsize=7.5, color='#555')
plt.tight_layout(rect=(0, 0.04, 1, 1)); plt.savefig('fuel_steer.png'); print('saved')
