"""Figure for fuel_pattern_sim: arrival-time map through a 20% maze, and time bought by pattern.
Reads fuel_pattern_results.txt (python3 fuel_pattern_sim.py > fuel_pattern_results.txt), writes fuel_pattern.png."""
import numpy as np, re, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
import fuel_pattern_sim as F
rng=np.random.default_rng(3)
fig,(a1,a2)=plt.subplots(1,2,figsize=(11,4.6),dpi=150,gridspec_kw=dict(width_ratios=[1.35,1]))
m=F.pattern("strips (maze)",0.2,rng); t=F.arrival(m,"none",rng)/3600
X=np.arange(F.NX)*F.CELL/1000; Y=np.arange(F.NY)*F.CELL/1000
a1.imshow((m<1).T,origin='lower',extent=[0,X[-1],0,Y[-1]],cmap='Greys',alpha=0.55,aspect='auto')
cs=a1.contour(X,Y,np.where(np.isfinite(t),t,np.nan).T,levels=np.arange(0,12.5,0.5),cmap='YlOrRd',linewidths=0.9)
a1.clabel(cs,levels=[2,4,6,8,10],fmt='%g h',fontsize=7)
a1.add_patch(plt.Rectangle((X[-1]-0.08,Y[-1]/2-0.5),0.08,1.0,color='#1f4e79'))
a1.text(X[-1]-0.12,Y[-1]/2,'town',color='#1f4e79',ha='right',va='center',fontsize=8,fontweight='bold')
a1.annotate('wind / fire',xy=(0.9,0.25),xytext=(0.15,0.25),arrowprops=dict(arrowstyle='->',lw=1.2),fontsize=8)
a1.set_xlabel('km along wind'); a1.set_ylabel('km across wind')
a1.set_title('Arrival-time contours through a 20% "maze" of strips\n(each row blocks 60% of the width; no wind-aligned straight path)',fontsize=9)
# right panel from the results file
rows={}; reg=None
for ln in open('fuel_pattern_results.txt'):
    mm=re.match(r'=== spotting: (\w+)',ln)
    if mm: reg=mm.group(1); continue
    mm=re.match(r'(none|random|single break|strips \(seam\)|strips \(maze\)|confetti|big patches)\s+(\d+)%\s+([\d.na]+)',ln)
    if mm and reg in ('none','heavy'):
        rows.setdefault((reg,mm.group(1)),[]).append((int(mm.group(2)),float(mm.group(3)) if mm.group(3)!='nan' else 12.5))
style={'random':('#999','o'),'confetti':('#999','s'),'big patches':('#999','^'),'strips (seam)':('#d8874f','v'),
       'strips (maze)':('#b5541c','D'),'single break':('#1f4e79','x')}
for (reg,kind),pts in rows.items():
    if kind=='none': continue
    pts=sorted(pts); c,mk=style[kind]
    a2.plot([p[0] for p in pts],[p[1] for p in pts],marker=mk,color=c,lw=1.6 if reg=='none' else 1.1,
            ls='-' if reg=='none' else '--',ms=5,label=f"{kind}" if reg=='none' else None)
base_n=[p for (r,k),v in rows.items() if r=='none' and k=='none' for p in v][0][1]
base_h=[p for (r,k),v in rows.items() if r=='heavy' and k=='none' for p in v][0][1]
a2.axhline(base_n,color='black',lw=0.8); a2.axhline(base_h,color='black',lw=0.8,ls='--')
a2.axhline(12.5,color='#ccc',lw=0.6); a2.text(46,12.6,'never arrives (12 h)',fontsize=7,ha='right',color='#666')
a2.text(46,base_n+0.15,'untreated, no spotting',fontsize=7,ha='right'); a2.text(46,base_h+0.15,'untreated, heavy spotting',fontsize=7,ha='right')
a2.set_xlabel('treated fraction of the approach, %'); a2.set_ylabel('first arrival at town, hours')
a2.set_ylim(0,13.5); a2.set_xlim(5,47); a2.legend(fontsize=7,frameon=False,loc='upper left',title='solid: no spotting   dashed: heavy',title_fontsize=7)
a2.set_title('Time bought at the town, by pattern (5 km approach, ~1 km/h head)',fontsize=9)
for a in (a1,a2):
    for s in ('top','right'): a.spines[s].set_visible(False)
plt.tight_layout(); plt.savefig('fuel_pattern.png'); print('saved')
