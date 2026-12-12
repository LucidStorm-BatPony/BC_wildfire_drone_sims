"""
Salmon Arm: drones alone, the wet band alone, both, or neither.
(follow-up to wet_band_costing.py, and to handoff 4: "fold the drone split into the costing")

The question: when a fire front comes at Salmon Arm's forest edge on a windy day, how much of the loss does
each defence prevent, on which days does each one work, and is the band worth its price there?

Every piece comes from something already in this repo, a source, or is marked ESTIMATE:
  how often      the real fire record around Salmon Arm (data/perimeters.csv, data/incidents.csv)
  what day       Kamloops A hot, dry, windy days, 2015-2026 (data/kamloops_daily_weather.csv)
  the front      the FBP System (cffdrs_port.py) on the Bush Creek East afternoon (lake_line_check.py):
                 how far a front gets into a band that has been sprinkled for a given lead time
  embers         spot fires per km of front per hour (ember_screen_sim.py) landing at exponentially
                 distributed distances; embers that land in the wet band fail
  drones         wind envelope from unified_season_sim_v3.py; ~5.8 spot fires an hour per aircraft (README)
  damage         Salmon Arm 1998 and Bald Range 2026 as anchors; most homes lit by embers (Westhaver 2017)
  cost           wet_band_costing.py unit costs, with Salmon Arm's published water-system facts

Loss in a threat event = D x [ F_FRONT x (front reaches houses) + (1 - F_FRONT) x (ember ignitions left) ]
where D is the loss with today's defences (crews, FireSmart, sprinkler kits), drawn from the anchors.

Run: python3 salmon_arm_defence_sim.py      (numpy and matplotlib; about a minute)
Writes salmon_arm_defence_results.txt and salmon_arm_defence.png
"""
import csv, math, os, sys
from statistics import NormalDist

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cffdrs_port as P
import lake_line_check as L
import wet_band_costing as W

SA_LAT, SA_LON = 50.70, -119.272     # Salmon Arm city centre

# ======================================================================= 1. how often a front comes
# Threat event: a wind-driven front reaching the town's forest edge. The record (printed by fire_record()):
# large fires came within ~15 km in 4 fire years of 107 (1934, 1939, 1973, 1998), and one of them, 1998,
# reached the edge and burned 40 buildings.
THREAT_PER_YEAR = {"low": 1 / 100,      # the 1919-2025 record: one in 107 years
                   "central": 1 / 50,   # ESTIMATE: that record doubled for the hotter, drier seasons since 2017
                   "high": 1 / 27}      # ESTIMATE: every large fire within 15 km reaches the edge


def km_from_town(lat, lon):
    dy = (lat - SA_LAT) * 111.2
    dx = (lon - SA_LON) * 111.2 * math.cos(math.radians(SA_LAT))
    return math.hypot(dx, dy)


def fire_record():
    """Large fires near Salmon Arm in the repo's data. A perimeter's 'edge' distance is its centre
    distance less the radius of a circle of the same area: rough, and it understates how close a long,
    narrow fire came (1998 reached the town; its equal-area edge reads ~4 km)."""
    near = []
    compass = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    for r in csv.DictReader(open(os.path.join(HERE, "data", "perimeters.csv"))):
        ha = float(r["size_ha"])
        lat, lon = float(r["lat"]), float(r["lon"])
        d = km_from_town(lat, lon)
        edge = d - math.sqrt(ha / 100 / math.pi)
        if ha >= 1000 and edge <= 15:
            bearing = math.degrees(math.atan2((lon - SA_LON) * math.cos(math.radians(SA_LAT)), lat - SA_LAT)) % 360
            near.append((int(r["year"]), ha, edge, compass[int((bearing + 22.5) // 45) % 8]))
    years = [int(r["year"]) for r in csv.DictReader(open(os.path.join(HERE, "data", "perimeters.csv")))]
    big_starts = []
    for r in csv.DictReader(open(os.path.join(HERE, "data", "incidents.csv"))):
        try:
            ha = float(r["size_ha"])
        except ValueError:
            continue
        d = km_from_town(float(r["lat"]), float(r["lon"]))
        if ha >= 1000 and d <= 20:
            big_starts.append((int(r["year"]), ha, d, r["cause"]))
    return sorted(near), (min(years), max(years)), sorted(big_starts)


# ======================================================================= 2. what day it comes on
GUST_FACTOR = 1.5     # ESTIMATE: daily peak gust over the sustained 10 m wind the FBP System wants


def bad_days(min_gust=40):
    """Gusts on Kamloops A days that can drive a run at a town: June-September, 30 C or hotter, dry
    (0.2 mm or less), peak gust at least min_gust km/h."""
    out = []
    for r in csv.DictReader(open(os.path.join(HERE, "data", "kamloops_daily_weather.csv"))):
        try:
            m = int(r["date"][5:7]); t = float(r["tmax_c"]); p = float(r["precip_mm"] or 0); g = float(r["gust_kmh"])
        except ValueError:
            continue
        if 6 <= m <= 9 and t >= 30 and p <= 0.2 and g >= min_gust:
            out.append(g)
    return np.array(sorted(out))


# ======================================================================= 3. the band against the front
BAND_RATE = 1.0       # mm/h landing (wet_band_costing ACTIVE_MMH)
END_HOURS = 6.0       # follow the front for 6 h after it reaches the band (16:00-22:00; wind drops after 20:00)


def band_penetration(wind_peak, lead_h, rate=BAND_RATE, prevent=False):
    """How far a front gets into the band, in metres, for the worst of the three fuels.
    The band sprinkles `rate` mm/h from lead_h hours before the front arrives at 16:00 and keeps going
    (lead 0: switched on as the front arrives). With prevent=True it has also been running in prevention
    mode (0.3 mm/h, 10:00-20:00) every day of the spell, as in lake_line_check.run_prevention().
    The whole band is wetted together, so the fuel the front meets at time t has been wetted since
    16:00 - lead_h; the front's depth is the integral of its spread rate. Same day, weather and moisture
    models as lake_line_check.run()."""
    ffmc, gmc = 85.0, 85.0
    t_arrive = 48 + L.ARRIVAL
    start = t_arrive - lead_h
    steps = int(round((t_arrive + END_HOURS) / L.DT))
    depth = {ft: 0.0 for ft, _ in L.FUELS}
    for k in range(steps):
        hour = k * L.DT
        t, rh, w, sun = L.day_weather(hour, wind_peak)
        if hour >= start - 1e-9:
            rain = rate * L.DT
        elif prevent and 10.0 <= hour % 24 < 20.0:
            rain = W.PREVENT_MMH * L.DT
        else:
            rain = 0.0
        ffmc = float(P.hffmc_step(t, rh, w, rain, ffmc, L.DT))
        gmc = float(P.grass_fuel_moisture_code(P.grass_fuel_moisture(t, rh, w, rain, sun, gmc, 0.3, L.DT)))
        if hour >= t_arrive - L.DT - 1e-9:                 # the front is in the band (state at 16:00 onward)
            for ft, _ in L.FUELS:
                if depth[ft] < 5000:
                    depth[ft] += L.fire(ft, ffmc, gmc, w)["ROS"] * L.DT * 60
    return max(depth.values()), depth


_PEN = {}


def penetration_table(gusts, rates=(BAND_RATE,), leads=(2, 1, 0), prevents=(False, True)):
    for g in sorted(set(gusts)):
        for lead in leads:
            for rate in rates:
                for pv in prevents:
                    if (g, lead, rate, pv) not in _PEN:
                        _PEN[(g, lead, rate, pv)] = band_penetration(g / GUST_FACTOR, lead, rate, pv)[0]


def pen_lookup(gust_arr, lead_arr, prev_arr, rate):
    return np.array([_PEN[(g, l, rate, bool(v))] for g, l, v in zip(gust_arr, lead_arr, prev_arr)])


# ======================================================================= 4-6. embers, drones, damage
def envelope(g):
    """unified_season_sim_v3.envelope: full below 40 km/h, falling to half at 55, grounded at 55+."""
    g = np.asarray(g, dtype=float)
    return np.where(g < 40, 1.0, np.where(g < 55, 1 - (g - 40) / 15 * 0.5, 0.0))


BASE = dict(
    # embers (ember_screen_sim.py spot rates per km of front per hour; its landing depth Exp(300 m))
    lam_heavy=8.0, lam_ext=20.0,
    L_heavy=300.0,        # mean landing distance, gust under 55 km/h (ember_screen_sim.py)
    L_ext=1000.0,         # ESTIMATE: gust 55+; crown-fire spotting of 1-2 km is common, longer is rare
    ext_gust=55.0,        # extreme spotting from this gust on (same wind that grounds the drones)
    ember_x=1.0,          # multiplier on those spot rates (a town edge may see more than open forest)
    front_km=2.0,         # ESTIMATE: width of the head at the town edge
    active_km=2.0,        # the band's zoned active stretch (wet_band_costing ACTIVE_KM); a wider head
                          # than this gets only active_km / front_km of its width wetted
    # drones (unified_season_sim_v3.py, README, ember_screen_sim.py)
    n_drones=12,          # ESTIMATE: the regional network's surge to Salmon Arm on the day
    avail=0.88, mu=5.8, p_kill=0.97, surge=1.35,
    phi=0.6,              # ESTIMATE: share of ember ignitions a drone can see and reach (yards, decks,
                          # roofs, brush) rather than inside vents, attics or under decks
    fill_points=False,    # option: drones refill from the band's main at the edge (shorter cycle)
    # damage
    d_median=50e6,        # ESTIMATE: a 1998-size loss (40 buildings) is roughly $25-50M today
    d_p90=300e6,          # Bald Range 2026: ~150 structures, >$300M insured
    rho=0.5,              # ESTIMATE: windier days bring bigger losses (Gaussian copula on gust rank)
    f_front=0.2,          # ESTIMATE: share of loss from the front itself; "few homes caught fire due to
                          # direct contact with the flames or heat" at Fort McMurray (Westhaver 2017)
    # the band
    depth=300.0,          # m (wet_band_costing BAND_DEPTH_M)
    coverage=0.7,         # ESTIMATE: chance the front hits the banded stretch, not another edge
    p_lead2=0.75,         # ESTIMATE: 2 h or more of warning (the fire is burning upwind before its run)
    p_lead1=0.15,         # ESTIMATE: about 1 h; the rest (0.10) is no warning (an ignition at the edge)
    p_prev=0.5,           # ESTIMATE: prevention mode already running that afternoon (declared danger)
    reliable=0.95,        # ESTIMATE: pumps and power run when called, own generators (the Andong lesson)
    trust=0.85,           # ESTIMATE: full scale behaves as the fuel model says (no lunge across the
                          # band, no failure of the upwind edge in drift); the research burn's job
    rate=BAND_RATE,       # landing rate during the event; 0.6 tests wind drift
    min_gust=40,
)


def lognormal_from(median, p90):
    return math.log(median), math.log(p90 / median) / NormalDist().inv_cdf(0.9)


def simulate(p=None, n=200_000, seed=11):
    """Monte Carlo over threat events, common random numbers across the four arms."""
    p = dict(BASE, **(p or {}))
    rng = np.random.default_rng(seed)
    days = bad_days(p["min_gust"])
    nd = len(days)
    # normal score of each day's gust rank (ties broken at random once), for the damage copula
    order = np.lexsort((rng.random(nd), days))
    z_day = np.empty(nd)
    z_day[order] = [NormalDist().inv_cdf((i + 0.5) / nd) for i in range(nd)]
    idx = rng.integers(0, nd, n)
    g = days[idx]
    mu_d, sig_d = lognormal_from(p["d_median"], p["d_p90"])
    z = p["rho"] * z_day[idx] + math.sqrt(1 - p["rho"] ** 2) * rng.standard_normal(n)
    D = np.exp(mu_d + sig_d * z)

    ext = g >= p["ext_gust"]
    Lm = np.where(ext, p["L_ext"], p["L_heavy"])
    lam = np.where(ext, p["lam_ext"], p["lam_heavy"]) * p["ember_x"]
    env = envelope(g)
    navail = rng.binomial(p["n_drones"], p["avail"], n)

    def drone_kill(rflux, mu):
        A = lam * p["front_km"] * rflux * p["phi"]                 # spots a drone could reach, per hour
        cap = navail * mu
        frac = np.minimum(1.0, cap / (p["surge"] * np.maximum(A, 1e-9)))
        return env * p["p_kill"] * frac                            # share of those spots killed

    # band: covered? warned or already wet? running? does the fuel model's hold survive full scale?
    u = rng.random(n)
    lead = np.where(u < p["p_lead2"], 2, np.where(u < p["p_lead2"] + p["p_lead1"], 1, 0))
    prev = rng.random(n) < p["p_prev"]
    penetration_table(days, rates=(p["rate"],))
    pen = pen_lookup(g, lead, prev, p["rate"])
    covered = rng.random(n) < p["coverage"]
    running = rng.random(n) < p["reliable"]
    trusted = rng.random(n) < p["trust"]
    holds = pen < p["depth"]
    works = covered & running & trusted & holds
    # where the band holds, the head's embers come from the band's outer edge (or as deep as the front got),
    # so only those landing past the band reach town: exp(-(depth - penetration) / mean landing distance)
    rflux = np.exp(-(p["depth"] - np.minimum(pen, p["depth"])) / Lm)
    share = works * min(1.0, p["active_km"] / p["front_km"])       # share of the head the band stops
    front = 1 - share                                              # share of the head that reaches houses
    flux = share * rflux + (1 - share)                             # ember ignitions in town vs today

    f = p["f_front"]
    k0 = drone_kill(1.0, p["mu"])
    mu_both = p["mu"] * (2.0 if p["fill_points"] else 1.0)         # ESTIMATE: half the water cycle
    kb = drone_kill(flux, np.where(works, mu_both, p["mu"]))
    loss = {
        "none": D,
        "drones": D * (f + (1 - f) * (1 - p["phi"] * k0)),
        "band": D * (f * front + (1 - f) * flux),
        "both": D * (f * front + (1 - f) * flux * (1 - p["phi"] * kb)),
    }
    return dict(loss=loss, gust=g, works=works, holds=holds, covered=covered, running=running, trusted=trusted,
                lead=lead, prev=prev, pen=pen, ext=ext, D=D, p=p)


ARMS = ("none", "drones", "band", "both")


def summary(res):
    out = {}
    for a in ARMS:
        x = res["loss"][a]
        out[a] = dict(mean=x.mean(), p90=np.percentile(x, 90), p_over100=(x > 100e6).mean())
    return out


# ======================================================================= 7. Salmon Arm's costs
LAKE_M = 347.0          # Shuswap Lake, m (City 2020 Water Quality Report)
ZONE5_TOP_M = 615.0     # the City's highest reservoir, Zone 5 (same report)
BAND_MID_M = 620.0      # ESTIMATE: the band above the highest homes, which sit below Zone 5's reservoir
METFORD_M = 567.0       # Metford Dam, earth-fill, 15.8 ML, East Canoe Creek (Water Conservation Plan)
METFORD_ML = 15.8
WTP_SUSTAINED_MLD = 36.0                      # realistic plant output without expansion (Water Conservation Plan)
PEAK_DAY_MLD, AVG_PEAK_MLD = 27.6, 22.0       # record (30 Jun 2021) and average maximum day since 2010
CITY_STORAGE_ML = 17.34                       # concrete reservoirs (Water Conservation Plan)
FEED_KM_SA = 3.0        # ESTIMATE: lake to the south and east slopes, partly through town (needs a map)
BAND_KM_SA, ACTIVE_KM_SA = 5.0, 2.0           # ESTIMATE: placeholder length for the south and east edges


def sa_costs(corner, depth=300.0, option="lake"):
    """Capital for Salmon Arm. 'lake': own lake intake, pumps and generators (lift to ~620 m).
    'metford': gravity from Metford Dam, no pumps or generators, only for a band lying below ~500 m."""
    keep = (W.BAND_DEPTH_M, W.LIFT_M)
    W.BAND_DEPTH_M, W.LIFT_M = depth, BAND_MID_M - LAKE_M
    try:
        c = W.capital(corner, BAND_KM_SA, ACTIVE_KM_SA, FEED_KM_SA)
    finally:
        W.BAND_DEPTH_M, W.LIFT_M = keep
    if option == "metford":
        c = dict(c, pumps=0.0, gensets=0.0, total=c["band"] + c["main"])
    return c


def yearly(capital):
    return capital * (W.CRF + W.OM_SHARE)


def friction_m(q_m3s, d_mm, length_m, c=130.0):
    """Hazen-Williams head loss in a full pipe (C = 130, ductile iron or PVC)."""
    return 10.67 * length_m * q_m3s ** 1.852 / (c ** 1.852 * (d_mm / 1000) ** 4.87)


# ======================================================================= 8. report
def main():
    lines = []
    pr = lambda s="": (print(s), lines.append(s))
    money = lambda x: f"${x / 1e6:,.1f}M"

    near, (y0, y1), starts = fire_record()
    pr("SALMON ARM TOWN DEFENCE: neither, drones alone, the wet band alone, or both")
    pr("")
    pr(f"--- 1. How often a front comes at the town (fire record {y0}-{y1}) ---")
    pr("Fires of 1,000 ha or more whose perimeter came within ~15 km (rough equal-area edge):")
    for yr, ha, edge, side in near:
        pr(f"  {yr}  {ha:7,.0f} ha, edge ~{edge:4.1f} km, to the {side}")
    yrs = sorted({yr for yr, _, _, _ in near})
    pr(f"  -> {len(yrs)} fire years in {y1 - y0 + 1} ({', '.join(map(str, yrs))}); one (1998) reached the town")
    pr("  Three of the four came from the south-to-west side; 1939's were north, across the lake.")
    pr("Starts of 1,000 ha or more within 20 km (incident record from 1950): "
       + "; ".join(f"{yr} {ha:,.0f} ha at {d:.0f} km ({c})" for yr, ha, d, c in starts))
    pr("Threat rate used: " + ", ".join(f"{k} once in {1 / v:.0f} years" for k, v in THREAT_PER_YEAR.items()))
    pr("")

    days = bad_days(BASE["min_gust"])
    pr(f"--- 2. The day it comes on: {len(days)} hot, dry, windy days at Kamloops A (Jun-Sep, 30 C+, dry, gust 40+) ---")
    for lo, hi, lab in ((40, 55, "drones degraded (40-55)"), (55, 200, "drones grounded (55+)")):
        k = ((days >= lo) & (days < hi)).sum()
        pr(f"  gust {lab:<24} {k:4d} days  {k / len(days):5.0%}")
    pr(f"  median gust {np.median(days):.0f} km/h, highest {days.max():.0f}")
    pr("")

    pr("--- 3. The band against the front (FBP; Bush Creek East afternoon; front arrives 16:00) ---")
    pr("How deep the front gets into the band, worst of C-7 / C-3 / grass, followed for 6 h. The band runs at")
    pr("1 mm/h landing from the warning on; 'prevention' = it was also running 0.3 mm/h by day through the spell.")
    penetration_table(days, rates=(BAND_RATE, 0.6))
    cell = lambda v: f"{v:.0f} m" if v < 1000 else "through"
    pr(f"{'peak gust':>9}{'sustained':>10}{'2 h warning':>13}{'1 h':>8}{'none':>9}"
       f"{'none, prevention on':>21}{'2 h, 0.6 lands':>16}")
    for target in (40, 48, 55, 65, days.max()):
        gg = min(days, key=lambda x: abs(x - target))
        v = [_PEN[(gg, l, BAND_RATE, False)] for l in (2, 1, 0)] + [_PEN[(gg, 0, BAND_RATE, True)],
                                                                   _PEN[(gg, 2, 0.6, False)]]
        pr(f"{gg:>9.0f}{gg / GUST_FACTOR:>10.0f}{cell(v[0]):>13}{cell(v[1]):>8}{cell(v[2]):>9}"
           f"{cell(v[3]):>21}{cell(v[4]):>16}")
    pr("km/h. A 300 m band holds where the depth is under 300 m. 'through' = it crosses within minutes.")
    pr("'0.6 lands' = wind and evaporation cut the water landing from 1.0 to 0.6 mm/h.")
    for lab, key in (("2 h warning", (2, BAND_RATE, False)), ("1 h warning", (1, BAND_RATE, False)),
                     ("no warning, prevention on", (0, BAND_RATE, True))):
        ok = [g_ for g_ in sorted(set(days)) if _PEN[(g_,) + key] < 300]
        top = max(ok) if ok else None
        pr(f"300 m holds with {lab}: " + ("every gust in the record" if top == days.max()
                                            else f"up to {top:.0f} km/h gusts" if top else "never"))
    pr("")

    res = simulate()
    s = summary(res)
    base = s["none"]["mean"]
    g, works = res["gust"], res["works"]
    flying = g < BASE["ext_gust"]
    pr("--- 4. One threat event: loss by defence (central assumptions, 200,000 simulated events) ---")
    pr(f"{'':<10}{'mean loss':>12}{'vs today':>10}{'P90 loss':>11}{'P(>$100M)':>11}"
       f"{'flying days':>13}{'grounded days':>15}")
    for a in ARMS:
        x = res["loss"][a]
        f_ = x[flying].mean() / res["loss"]["none"][flying].mean()
        gr = x[~flying].mean() / res["loss"]["none"][~flying].mean()
        pr(f"{a:<10}{money(x.mean()):>12}{x.mean() / base:>10.0%}{money(s[a]['p90']):>11}"
           f"{s[a]['p_over100']:>11.1%}{f_:>13.0%}{gr:>15.0%}")
    pr(f"'flying days' = gust under 55 ({flying.mean():.0%} of events); 'grounded' = 55+ ({(~flying).mean():.0%}).")
    pr(f"The band works in {works.mean():.0%} of events: front hits the banded stretch {res['covered'].mean():.0%} x "
       f"fuel wet enough to hold (warning or prevention) {res['holds'].mean():.0%} x pumps and power run "
       f"{res['running'].mean():.0%} x full scale behaves like the fuel model {res['trusted'].mean():.0%}.")
    p0 = res["p"]
    m = ~flying
    rf = np.exp(-(p0["depth"] - np.minimum(res["pen"][m], p0["depth"])) / p0["L_ext"])
    sh = res["works"][m] * min(1.0, p0["active_km"] / p0["front_km"])
    fr = (res["D"][m] * p0["f_front"] * (1 - sh)).sum()
    em = (res["D"][m] * (1 - p0["f_front"]) * (sh * rf + 1 - sh)).sum()
    pr(f"On grounded days, with both, {em / (fr + em):.0%} of what's left is embers landing in town "
       f"and {fr / (fr + em):.0%} is the front.")
    pr("")

    pr("--- 5. Per year: expected loss avoided (central assumptions) ---")
    pr(f"{'threat rate':<26}" + "".join(f"{a:>12}" for a in ARMS[1:]) + f"{'band, given drones':>21}")
    for k, lamb in THREAT_PER_YEAR.items():
        av = {a: lamb * (base - s[a]["mean"]) for a in ARMS[1:]}
        marg = lamb * (s["drones"]["mean"] - s["both"]["mean"])
        pr(f"{k + f' (1 in {1 / lamb:.0f} yr)':<26}" + "".join(f"{money(av[a]):>12}" for a in ARMS[1:])
           + f"{money(marg):>21}")
    lamb = THREAT_PER_YEAR["central"]
    pr("Chance of at least one $100M+ loss in the next 50 years (central threat rate): "
       + ", ".join(f"{a} {1 - math.exp(-50 * lamb * s[a]['p_over100']):.0%}" for a in ARMS))
    pr("")

    pr("--- 6. What Salmon Arm's band would cost (5 km placeholder, 2 km zoned active, 300 m deep) ---")
    q = W.flow_m3s(ACTIVE_KM_SA, W.ACTIVE_MMH)
    q_prev = W.flow_m3s(BAND_KM_SA, W.PREVENT_MMH)
    pr(f"Active stretch needs {q * 1000:.0f} L/s ({q * 86.4:.1f} ML/day if run around the clock); prevention mode "
       f"{q_prev * 1000:.0f} L/s for 10 h ({q_prev * 36:.1f} ML/day).")
    pr(f"A. Own lake intake, pumps and generators. Lift ~{BAND_MID_M - LAKE_M:.0f} m (lake {LAKE_M:.0f} m to a band "
       f"around {BAND_MID_M:.0f} m, just above Zone 5's {ZONE5_TOP_M:.0f} m reservoir), feed {FEED_KM_SA:.0f} km:")
    ca = {c: sa_costs(c) for c in W.CORNERS}
    pr(f"{'':<34}{'low':>10}{'central':>10}{'high':>10}")
    for key, lab in (("band", "sprinklers"), ("main", "feed main"), ("pumps", "pumps"), ("gensets", "generators"),
                     ("total", "TOTAL")):
        pr(f"   {lab:<31}" + "".join(f"{money(ca[c][key]):>10}" for c in W.CORNERS))
    pr(f"   {'per year (50 yr at 4% + 1.5%)':<31}" + "".join(f"{money(yearly(ca[c]['total'])):>10}" for c in W.CORNERS))
    pr(f"   Pumping ~{ca['central']['mw']:.1f} MW at ~{(BAND_MID_M - LAKE_M) + W.NOZZLE_BAR * 10.2 + W.FRICTION_M:.0f} m "
       f"of head: in practice two pump stages, as the City's own zones step up the hill.")
    pr("B. Through the City's drinking-water system: not for the active band.")
    pr(f"   The plant's realistic output is ~{WTP_SUSTAINED_MLD:.0f} ML/day; hot days have reached {PEAK_DAY_MLD} ML/day "
       f"(record) and average {AVG_PEAK_MLD:.0f} at the yearly peak,")
    pr(f"   leaving {WTP_SUSTAINED_MLD - PEAK_DAY_MLD:.0f}-{WTP_SUSTAINED_MLD - AVG_PEAK_MLD:.0f} ML/day spare against the band's "
       f"{q * 86.4:.1f}. The band alone would empty all {CITY_STORAGE_ML} ML of concrete storage in")
    pr(f"   ~{CITY_STORAGE_ML * 1000 / (q * 3600):.0f} h, the same storage the hydrants fight house fires from.")
    cm = {c: sa_costs(c, option="metford") for c in W.CORNERS}
    d_main = cm["central"]["d"]
    hf = friction_m(q, d_main, FEED_KM_SA * 1000)
    d_big = d_main * 1.25
    hf_big = friction_m(q, d_big, FEED_KM_SA * 1000)
    pr(f"C. Gravity from Metford Dam ({METFORD_M:.0f} m, {METFORD_ML} ML, the City's little-used unfiltered source): "
       f"no pumps, no power.")
    pr(f"   {METFORD_ML} ML runs the 2 km active stretch for ~{METFORD_ML * 1000 / (q * 3600):.0f} h: one event per fill, "
       f"no prevention mode.")
    pr(f"   Gravity has to cover the nozzles' {W.NOZZLE_BAR} bar and the pipe's friction: {hf:.0f} m over "
       f"{FEED_KM_SA:.0f} km in the {d_main:.0f} mm main,")
    pr(f"   so the band must lie below ~{METFORD_M - W.NOZZLE_BAR * 10.2 - hf:.0f} m (below ~"
       f"{METFORD_M - W.NOZZLE_BAR * 10.2 - hf_big:.0f} m with a {d_big:.0f} mm main, ~25% more pipe cost).")
    pr("   Metford is on East Canoe Creek, toward Canoe on the town's east side; 1998 came from the southwest.")
    pr("   Same pipe as A, no pumps or generators (a map of South Canoe decides whether it reaches):")
    pr(f"   {'TOTAL':<31}" + "".join(f"{money(cm[c]['total']):>10}" for c in W.CORNERS))
    pr(f"   {'per year':<31}" + "".join(f"{money(yearly(cm[c]['total'])):>10}" for c in W.CORNERS))
    pr("")

    pr("--- 7. Does the band pay at Salmon Arm? (avoided loss per year minus cost per year, central costs) ---")
    no_prev = summary(simulate(dict(p_prev=0.0)))      # Metford can't run prevention mode
    pr(f"{'threat rate':<26}{'A alone':>11}{'A + drones':>12}{'C alone':>11}{'C + drones':>12}")
    for k, lamb in THREAT_PER_YEAR.items():
        a_alone = lamb * (base - s["band"]["mean"]) - yearly(ca["central"]["total"])
        a_marg = lamb * (s["drones"]["mean"] - s["both"]["mean"]) - yearly(ca["central"]["total"])
        c_alone = lamb * (base - no_prev["band"]["mean"]) - yearly(cm["central"]["total"])
        c_marg = lamb * (no_prev["drones"]["mean"] - no_prev["both"]["mean"]) - yearly(cm["central"]["total"])
        pr(f"{k + f' (1 in {1 / lamb:.0f} yr)':<26}{money(a_alone):>11}{money(a_marg):>12}{money(c_alone):>11}{money(c_marg):>12}")
    be = lambda avoided_per_event, cost: avoided_per_event / cost
    pr("Break-even (the band pays if a threat comes at least once in this many years):")
    for lab, av, cst in (("A alone", base - s["band"]["mean"], ca),
                         ("A on top of drones", s["drones"]["mean"] - s["both"]["mean"], ca),
                         ("C alone", base - no_prev["band"]["mean"], cm),
                         ("C on top of drones", no_prev["drones"]["mean"] - no_prev["both"]["mean"], cm)):
        pr(f"   {lab:<22}" + "   ".join(f"{c} cost: 1 in {be(av, yearly(cst[c]['total'])):>3.0f}" for c in W.CORNERS))
    pr("Not counted, all of which raise the value: evacuation, suppression, lives, business interruption,")
    pr("insurance premiums, and the prevention mode's effect on fires starting inside the band.")
    pr("")

    pr("--- 8. Band depth against drone capacity (handoff 4's trade) ---")
    pr("Loss per event as a share of today's. 0 m = no band (the drone columns are then drones alone).")
    pr(f"{'depth':>7}{'band alone':>12}{'+ 12 drones':>13}{'+ 3 drones':>12}{'+ 3, embers x3':>16}{'cost A /yr':>12}")
    depth_rows = []
    for d in (0, 100, 200, 300, 500):
        if d == 0:
            r12, r3, r3x = s, summary(simulate(dict(n_drones=3))), summary(simulate(dict(n_drones=3, ember_x=3.0)))
            row = (d, 1.0, r12["drones"]["mean"] / base, r3["drones"]["mean"] / base,
                   r3x["drones"]["mean"] / r3x["none"]["mean"], 0.0)
        else:
            r12 = summary(simulate(dict(depth=d)))
            r3 = summary(simulate(dict(depth=d, n_drones=3)))
            r3x = summary(simulate(dict(depth=d, n_drones=3, ember_x=3.0)))
            row = (d, r12["band"]["mean"] / base, r12["both"]["mean"] / base, r3["both"]["mean"] / base,
                   r3x["both"]["mean"] / r3x["none"]["mean"], yearly(sa_costs("central", depth=d)["total"]))
        depth_rows.append(row)
        pr(f"{d:>5} m{row[1]:>12.0%}{row[2]:>13.0%}{row[3]:>12.0%}{row[4]:>16.0%}{money(row[5]):>12}")
    pr("With the repo's ember-screen spot rates, even 3 aircraft keep up on the days they can fly; the")
    pr("trade only bites if the town edge sees several times those rates.")
    pr("Each step deeper (band alone, lake-pumped, central): loss saved per event against added cost per year")
    prev = depth_rows[0]
    for row in depth_rows[1:]:
        saved = (prev[1] - row[1]) * base
        added = row[5] - prev[5]
        pr(f"   {prev[0]:>3} -> {row[0]:>3} m: ${saved / 1e6:4.1f}M per event for +${added / 1e6:.2f}M/yr; "
           f"pays if a front comes once in {saved / added:.0f} years or more often")
        prev = row
    pr("")

    pr("--- 9. What moves the answer (one assumption at a time; loss per event vs today) ---")
    sens = [
        ("central", {}),
        ("front share 0.1 (embers do more)", dict(f_front=0.1)),
        ("front share 0.35", dict(f_front=0.35)),
        ("drones reach 40% of ignitions", dict(phi=0.4)),
        ("drones reach 80% of ignitions", dict(phi=0.8)),
        ("heavy spotting 150 m", dict(L_heavy=150.0)),
        ("heavy spotting 500 m", dict(L_heavy=500.0)),
        ("extreme spotting 500 m", dict(L_ext=500.0)),
        ("extreme spotting 2 km", dict(L_ext=2000.0)),
        ("extreme spotting from gust 45", dict(ext_gust=45.0)),
        ("band covers 50% of approaches", dict(coverage=0.5)),
        ("band covers 85%", dict(coverage=0.85)),
        ("full-scale trust 0.7", dict(trust=0.7)),
        ("full-scale trust 0.95", dict(trust=0.95)),
        ("no prevention mode", dict(p_prev=0.0)),
        ("wind drift: 0.6 mm/h lands", dict(rate=0.6)),
        ("6 drones", dict(n_drones=6)),
        ("24 drones", dict(n_drones=24)),
        ("embers x3, 6 drones", dict(ember_x=3.0, n_drones=6)),
        ("embers x3, 6 drones, refill at band", dict(ember_x=3.0, n_drones=6, fill_points=True)),
        ("head 4 km wide (band zones 2 km)", dict(front_km=4.0)),
        ("no wind-loss link (rho 0)", dict(rho=0.0)),
        ("strong wind-loss link (rho 0.8)", dict(rho=0.8)),
        ("campaign days only (gust 50+)", dict(min_gust=50)),
    ]
    pr(f"{'':<36}{'drones':>8}{'band':>7}{'both':>7}{'band given drones':>19}")
    sens_rows = []
    for lab, kw in sens:
        r = summary(simulate(kw))
        b0 = r["none"]["mean"]
        row = (lab, r["drones"]["mean"] / b0, r["band"]["mean"] / b0, r["both"]["mean"] / b0,
               (r["drones"]["mean"] - r["both"]["mean"]) / b0)
        sens_rows.append(row)
        pr(f"{lab:<36}{row[1]:>8.0%}{row[2]:>7.0%}{row[3]:>7.0%}{row[4]:>18.0%} cut")
    pr("'band given drones' = extra loss the band removes when the drones are already there.")
    pr("")

    pr("--- 10. For the season model: loss multiplier on a town hit, by the day's peak gust ---")
    pr(f"{'gust':<14}{'v3 drones':>11}{'drones':>9}{'band':>7}{'both':>7}")
    mult_rows = []
    for lo, hi in ((40, 48), (48, 55), (55, 200)):
        m = (g >= lo) & (g < hi)
        if not m.any():
            continue
        e = float(envelope((lo + min(hi, 60)) / 2)) if hi < 200 else 0.0
        v3 = 1 - 0.6 * e * 0.65                     # v3: defended with p = 0.6 x envelope, damage x 0.35
        row = [res["loss"][a][m].mean() / res["loss"]["none"][m].mean() for a in ARMS[1:]]
        mult_rows.append(((lo, hi), v3, row))
        pr(f"{f'{lo}-{hi if hi < 200 else ''} km/h':<14}{v3:>11.2f}" + "".join(f"{v:>8.2f}" if i == 0 else f"{v:>7.2f}"
                                                                         for i, v in enumerate(row)))
    pr("v3 = unified_season_sim_v3's town-defence factor at a 4-deep base (1 - 0.6 x envelope x 0.65).")
    with open(os.path.join(HERE, "salmon_arm_defence_results.txt"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return dict(res=res, s=s, depth_rows=depth_rows, sens_rows=sens_rows, mult_rows=mult_rows, ca=ca, cm=cm,
                no_prev=no_prev)


def figure(out, path=os.path.join(HERE, "salmon_arm_defence.png")):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ink, ink2, grid, axis_c = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
    col = {"drones": "#257de0", "band": "#f47230", "both": "#00b894"}       # validated slots 1-3, light
    name = {"drones": "Drones alone", "band": "Band alone", "both": "Both"}
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": axis_c,
                         "axes.labelcolor": ink2, "xtick.color": ink2, "ytick.color": ink2,
                         "axes.spines.top": False, "axes.spines.right": False})
    fig, axs = plt.subplots(1, 3, figsize=(16, 5.6), gridspec_kw=dict(width_ratios=[1.15, 1, 1.1]))

    # A: loss per threat event by the day's wind
    res = out["res"]
    g = res["gust"]
    masks = [("Drones can fly\n(gust under 55, 74%)", g < 55), ("Drones grounded\n(gust 55+, 26%)", g >= 55),
             ("All threat days", np.ones_like(g, bool))]
    ax = axs[0]
    w = 0.26
    for i, a in enumerate(("drones", "band", "both")):
        vals = [res["loss"][a][m].mean() / res["loss"]["none"][m].mean() * 100 for _, m in masks]
        xs = np.arange(3) + (i - 1) * w
        ax.bar(xs, vals, w, color=col[a], edgecolor="white", linewidth=2, label=name[a], zorder=3)
        for x, v in zip(xs, vals):
            ax.text(x, v + 1.5, f"{v:.0f}", ha="center", va="bottom", fontsize=9, color=ink)
    ax.axhline(100, color=ink2, lw=1, ls=(0, (4, 3)), zorder=2)
    ax.text(2.45, 108, "today's defences = 100", ha="right", va="bottom", fontsize=8.5, color=ink2)
    ax.set_xticks(range(3), [m for m, _ in masks])
    ax.set_ylim(0, 128)
    ax.set_yticks(range(0, 101, 20))
    ax.set_ylabel("Loss per threat event, % of today's")
    ax.set_title("What's left of the loss, by the day's wind", loc="left", color=ink, fontsize=11.5)
    ax.yaxis.grid(True, color=grid, lw=0.8, zorder=0)
    ax.legend(frameon=False, loc="upper left", fontsize=9, ncol=3, bbox_to_anchor=(0, 1.02))

    # B: band depth against the drones
    ax = axs[1]
    rows = out["depth_rows"]
    d = [r[0] for r in rows]
    series = [("band", [r[1] * 100 for r in rows], "Band alone", "-"),
              ("both", [r[2] * 100 for r in rows], "Band + 12 drones", "-"),
              ("both", [r[4] * 100 for r in rows], "Band + 3 drones,\nembers x3", (0, (4, 2)))]
    for a, ys, lab, ls in series:
        ax.plot(d, ys, color=col[a], lw=2, ls=ls, marker="o", ms=7, mec="white", mew=1.5, zorder=3)
        ax.text(d[-1] + 12, ys[-1], lab, va="center", fontsize=9, color=ink)
    ax.axvline(300, color=axis_c, lw=1, zorder=1)
    ax.text(305, 101, "300 m: with 2 h warning, the\nfront stops ~190 m in on the\nwindiest day on record", fontsize=8.5,
            color=ink2, va="top")
    ax.set_xticks(d, [f"{x} m\n${c / 1e6:.1f}M" if x else "none\n$0" for x, *_, c in rows])
    ax.set_xlim(-30, 650)
    ax.set_ylim(40, 105)
    ax.set_ylabel("Loss per threat event, % of today's")
    ax.set_xlabel("Band depth, and its cost per year (lake-pumped, central)", color=ink2)
    ax.set_title("A deeper band, with and without drones", loc="left", color=ink, fontsize=11.5)
    ax.yaxis.grid(True, color=grid, lw=0.8, zorder=0)

    # C: does it pay?
    ax = axs[2]
    s, npv = out["s"], out["no_prev"]
    yr = lambda c: yearly(c["central"]["total"])
    cases = [("band", s["none"]["mean"] - s["band"]["mean"], yr(out["ca"]), "-", "A: lake pumps, band alone"),
             ("both", s["drones"]["mean"] - s["both"]["mean"], yr(out["ca"]), "-", "A: lake pumps, added to drones"),
             ("band", npv["none"]["mean"] - npv["band"]["mean"], yr(out["cm"]), (0, (4, 2)), "C: Metford gravity, alone"),
             ("both", npv["drones"]["mean"] - npv["both"]["mean"], yr(out["cm"]), (0, (4, 2)),
              "C: Metford gravity, added to drones")]
    n_years = np.linspace(20, 110, 200)
    for a, av, cost, ls, lab in cases:
        net = (av / n_years - cost) / 1e6
        ax.plot(n_years, net, color=col[a], lw=2, ls=ls, label=lab, zorder=3)
    ax.axhline(0, color=ink2, lw=1, zorder=2)
    for k, lamb in THREAT_PER_YEAR.items():
        ax.axvline(1 / lamb, color=axis_c, lw=1, zorder=1)
        ax.text(1 / lamb, -1.07, {"low": "the record\n1 in 100", "central": "central\n1 in 50",
                                  "high": "high\n1 in 27"}[k], ha="center", va="bottom", fontsize=8.5, color=ink2,
                bbox=dict(fc="white", ec="none", pad=1))
    ax.set_xlim(112, 18)
    ax.set_ylim(-1.1, 1.05)
    ax.set_xlabel("A front comes at the town once in this many years", color=ink2)
    ax.set_ylabel("Net value per year, $M (buildings only)")
    ax.set_title("Does the band pay at Salmon Arm?", loc="left", color=ink, fontsize=11.5)
    ax.yaxis.grid(True, color=grid, lw=0.8, zorder=0)
    ax.legend(frameon=False, loc="upper left", fontsize=8.5, bbox_to_anchor=(0.0, 0.97))
    ax.text(110, 0.06, "pays", color=ink2, fontsize=9, va="bottom")
    ax.text(110, -0.06, "costs more than it saves", color=ink2, fontsize=9, va="top")

    fig.suptitle("Salmon Arm town defence: a fire front on a hot, windy day (central assumptions, 200,000 events)",
                 x=0.01, ha="left", color=ink, fontsize=13)
    fig.text(0.01, 0.005, "salmon_arm_defence_sim.py. Loss = today's loss (1998 and Bald Range anchors) x what reaches "
             "the houses: the front (20%) and embers (80%). Drones grounded at 55 km/h gusts, when spotting also goes "
             "long. Estimates throughout; see the results file.", fontsize=8, color=ink2, ha="left")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(path, dpi=150, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    figure(main())
