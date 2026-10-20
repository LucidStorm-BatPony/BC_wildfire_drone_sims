"""v3 economics figure: median net value per season with P5-P95 range, real seasons 2015-2025."""
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, numpy as np
rows=[("12 bases x 4 aircraft, full doctrine",18,-8,239,'#b5541c'),
      ("9 bases x 4 aircraft, full doctrine",17,-7,238,'#b5541c'),
      ("12 x 4, no detection stack",16,-11,204,'#d8874f'),
      ("12 x 6, full doctrine",4,-22,225,'#999'),
      ("12 x 4, no burn program",-15,-36,207,'#999'),
      ("12 x 4 full - PESSIMISTIC corner",-30,-53,67,'#555'),
      ("12 x 4 full - OPTIMISTIC corner",91,48,955,'#555')]
fig,ax=plt.subplots(figsize=(9.5,4.8),dpi=150)
y=np.arange(len(rows))[::-1]
for yi,(lab,med,p5,p95,col) in zip(y,rows):
    ax.plot([p5,min(p95,300)],[yi,yi],color=col,lw=6,alpha=0.35,solid_capstyle='butt')
    ax.plot(med,yi,'o',color=col,ms=9,zorder=5)
    ax.text(min(p95,300)+6,yi,f"median {med:+d}M   (P5 {p5:+d}M, P95 {p95:+d}M)",va='center',fontsize=8,color='#333')
ax.axvline(0,color='black',lw=0.8)
ax.set_yticks(y); ax.set_yticklabels([r[0] for r in rows],fontsize=9)
ax.set_xlim(-70,560); ax.set_xlabel('net value per season vs conventional response, $M (suppression + WUI damage + Rx value - network cost)',fontsize=8.5)
ax.set_title('Season model v3 - network economics on eleven real seasons (Shuswap/Thompson zone)',fontsize=10.5)
fig.text(0.01,0.01,'Bars: P5-P95 across 440 paired seasons (clipped at 300M). Central bracket unless marked. Worst decile: full doctrine -9M; without detection stack -40M.',fontsize=7.2,color='#444')
ax.grid(axis='x',alpha=0.25,lw=0.4)
for s in ('top','right','left'): ax.spines[s].set_visible(False)
plt.tight_layout(rect=(0,0.04,1,1)); plt.savefig('v3_economics.png'); print('saved')
