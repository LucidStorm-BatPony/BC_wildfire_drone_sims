"""herding_sim.py — recovered from session transcript Sept 2026. Author: Ben Watson (Lucid), Salmon Arm BC.
See README.md for the result this sim supports. numpy only."""
import numpy as np
rng=np.random.default_rng(31)
# ==========================================================================
# HERDING — steering a fire you cannot stop.
# Premise: head ROS 25-35 m/min (past any containment ceiling). You cannot
#   stop or slow the head; you CAN kill one SHOULDER of the head arc so the
#   live head re-centers off the suppressed side. Sustained shoulder
#   suppression = sustained track deflection.
# Physics bound on steering authority: the live head migrates laterally at
#   ~flank ROS while advancing at head ROS -> max turn rate
#   c_max ~ atan(R_f/R_h) per unit run ~ 8-13 deg/h at full shoulder
#   suppression. THE load-bearing assumption; flagged.
# Cost of "full shoulder": suppressed sector front ~ 600-1200 m as fire
#   grows; drop covers ~70 m, rekindle ~25 min severe -> N_req(t) aircraft
#   for full suppression, partial N gives proportional authority.
# Wind: direction wanders AR(1), sigma_h per hour (fires are steered by a
#   noisy hand already; herding must beat the noise).
# Scenario: ignition 15 km upwind of a community (bearing 0). Safe ground
#   (lake/old burn/last year's Rx) spans bearings [+14, +30 deg] at 12 km.
#   Herd right. Run until fire crosses the 15 km arc. Community hit if
#   |impact bearing| < 4 deg (2.1 km half-width).
# ==========================================================================
DT=0.25  # h
def run(N,n_rep=2000,Rh=30.,sigw=12.,cmax=10.):
    hits=0; lat=[]; ach=[]; sorties=[]
    for _ in range(n_rep):
        psi=0.; wind=0.; x=0.; brg_pos=np.zeros(2); t=0.; ac_h=0.
        pos=np.zeros(2)
        while pos[0]<15e3 and t<40:
            wind=0.85*wind+rng.normal(0,sigw*np.sqrt(DT))     # wind wander (deg)
            breadth=max(400.,0.18*pos[0])                      # widens with run
            Nreq=np.ceil(breadth*0.9/70*(60/25)*DT*4)/DT/4     # a/c for full shoulder
            Nreq=max(Nreq,4.)
            auth=min(N/Nreq,1.0)*cmax*DT                       # deg this step
            psi=psi+auth                                       # herd right (+)
            head=wind+psi
            step=Rh*60*DT
            pos+= step*np.array([np.cos(np.radians(head)),np.sin(np.radians(head))])
            ac_h+=min(N,Nreq)*DT; t+=DT
        brg=np.degrees(np.arctan2(pos[1],pos[0]))
        if abs(brg)<4: hits+=1
        lat.append(pos[1]/1e3); ach.append(psi); sorties.append(ac_h)
    return hits/n_rep,np.mean(lat),np.mean(ach),np.mean(sorties)
print("fire past stopping: 30 m/min head, community dead ahead at 15 km,")
print("safe ground (lake/old burn) at +14 to +30 deg. wind wander sigma 12 deg/h\n")
print(f"{'aircraft on shoulder':>21}{'P(community hit)':>18}{'mean lateral (km)':>19}{'deflection (deg)':>17}{'a/c-hours':>11}")
for N in [0,4,8,12,16]:
    ph,lt,af,ah=run(N)
    print(f"{N:>21}{ph:>18.1%}{lt:>19.1f}{af:>17.1f}{ah:>11.0f}")
print("\nsensitivity — steering authority c_max (THE assumption), N=12:")
for cm in [5.,10.,15.]:
    ph,lt,af,ah=run(12,cmax=cm)
    print(f"  c_max {cm:>4.0f} deg/h: P(hit) {ph:>6.1%}, lateral {lt:>5.1f} km")
print("\nsensitivity — wind wander, N=12, c_max 10:")
for sw in [6.,12.,20.]:
    ph,lt,af,ah=run(12,sigw=sw)
    print(f"  sigma {sw:>4.0f} deg/h: P(hit) {ph:>6.1%}, lateral {lt:>5.1f} km")


# ==========================================================================
# PART B — with wind-restoring force (the honest version).
# Unsuppressed, the head re-centers on the wind in tau~1.5 h -> heading obeys
# dpsi/dt = authority - psi/tau. Deflection SATURATES at authority*tau,
# physically capped near the head-arc half-width (~25 deg hard cap).
# ==========================================================================
def run_r(N,n_rep=2000,Rh=30.,sigw=12.,cmax=10.,tau=1.5):
    hits=0; lat=[]; ach=[]; ah_=[]
    for _ in range(n_rep):
        psi=0.; wind=0.; pos=np.zeros(2); t=0.; ac=0.
        while pos[0]<15e3 and t<40:
            wind=0.85*wind+rng.normal(0,sigw*np.sqrt(DT))
            breadth=max(400.,0.18*pos[0])
            Nreq=max(np.ceil(breadth*0.9/70*(60/25)),4.)
            auth=min(N/Nreq,1.0)*cmax
            psi=psi+ (auth - psi/tau)*DT
            psi=np.clip(psi,-25,25)
            head=wind+psi; step=Rh*60*DT
            pos+=step*np.array([np.cos(np.radians(head)),np.sin(np.radians(head))])
            ac+=min(N,Nreq)*DT; t+=DT
        brg=np.degrees(np.arctan2(pos[1],pos[0]))
        if abs(brg)<4: hits+=1
        lat.append(pos[1]/1e3); ach.append(psi); ah_.append(ac)
    return hits/n_rep,np.mean(lat),np.mean(ach),np.mean(ah_)
print("\nPART B — with wind-restoring force (deflection saturates):")
print(f"{'aircraft':>9}{'P(community hit)':>18}{'lateral (km)':>14}{'steady defl':>12}{'a/c-h':>7}")
for N in [0,4,8,12,16]:
    ph,lt,af,ah=run_r(N)
    print(f"{N:>9}{ph:>18.1%}{lt:>14.1f}{af:>12.1f}{ah:>7.0f}")
print("\ngeometry sensitivity (N=12): community offset vs natural track")
for off,lbl in [(0,'dead ahead'),(6,'6 deg off'),(12,'12 deg off')]:
    # equivalent: needed lateral = 15km*tan(off+4) to clear
    ph,lt,af,ah=run_r(12)
    need=15*np.tan(np.radians(off+4))
    print(f"  community {lbl:>11}: need {need:4.1f} km lateral, herding gives ~{lt:.1f} km -> {'CLEARS' if lt>need else 'FAILS'}")
