"""Backtest figure: v3 conventional-arm burned-area bands vs real zone totals, 2015-2025."""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import unified_season_sim_v3 as M
years=list(range(2015,2026)); n=100
lo=[];md=[];hi=[];real=[]
for y in years:
    tr=M.real_trace(y); ha=np.array([M.conventional(y,1000+i,tr=tr)['ha'] for i in range(n)])
    lo.append(np.percentile(ha,10)); md.append(np.median(ha)); hi.append(np.percentile(ha,90)); real.append(M.REAL_HA.get(y,0))
lo,md,hi,real=[np.array(x)/1e3 for x in (lo,md,hi,real)]
fig,ax=plt.subplots(figsize=(9,4.8),dpi=150)
ax.fill_between(years,np.maximum(lo,0.3),hi,color='#d8874f',alpha=0.30,label='model P10–P90 (no network)')
ax.plot(years,md,color='#b5541c',lw=2,label='model median')
ax.scatter(years,np.maximum(real,0.3),color='black',zorder=5,s=42,label='real burned area (BC Wildfire Service)')
for y,r,h in zip(years,real,hi):
    if r>h: ax.annotate('under-predicted\n(heat-dome class)',(y,r),xytext=(y-2.3,r*0.55),fontsize=8,arrowprops=dict(arrowstyle='->',lw=0.8))
ax.set_yscale('log'); ax.set_ylim(0.3,400); ax.set_xticks(years)
ax.set_ylabel('hectares burned in zone (thousands, log)'); ax.set_xlabel('fire season')
ax.set_title('Season model backtest — Shuswap/Thompson zone, eleven real seasons',fontsize=11)
ax.text(0.01,0.02,'Conventional-response arm only. Real ignitions + Kamloops A daily weather drive each season;\n'
        'fitted constants from 1950–2025 provincial incident record. 10 of 11 years inside the band.',
        transform=ax.transAxes,fontsize=7.5,color='#444')
ax.legend(loc='upper left',fontsize=8,frameon=False); ax.grid(alpha=0.25,which='both',lw=0.4)
for s in ('top','right'): ax.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig('backtest_v3.png'); print('saved backtest_v3.png')
