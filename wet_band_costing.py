"""
What does a wet band cost? (follow-up to lake_line_check.py and the handoffs of 12 Dec 2026)

The wet band: sprinkler heads spread through a band of forest on a town's fire-facing side, fed by pipe
from a lake, switched on 2-3 hours before a front arrives (about 1 mm/h landing), or run by day through
a dangerous spell (about 0.3 mm/h). lake_line_check.py found that those rates hold C-7, C-3 and grass
to surface fire on the Bush Creek East afternoon.

This script prices it three ways (low / central / high), for one kilometre and for an illustrative town,
then asks how often a town-threatening fire has to come for it to pay. It also runs the Korean
village system's stated doses through the same fire model, because that system is the closest prior art.

Every unit cost has a source or is marked ESTIMATE. All money is 2025 Canadian dollars unless noted.

Run: python3 wet_band_costing.py   (needs lake_line_check.py and cffdrs_port.py beside it)
"""
import math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

CORNERS = ("low", "central", "high")

# ---------------------------------------------------------------- the design (from lake_line_check.py)
BAND_DEPTH_M = 300          # ESTIMATE: deep enough that embers landing just past the front land on wet fuel
ACTIVE_MMH = 1.0            # holds all three fuels to surface fire after 2 h, even at 60 km/h (lake_line_check)
PREVENT_MMH = 0.3           # by day, 10:00-20:00, holds them on the bad afternoon (lake_line_check, prevention)
LANDS = 0.7                 # ESTIMATE: share of sprayed water that lands in the band
LIFT_M = 200                # handoff 1's worked example: lake to the fire-facing slopes
NOZZLE_BAR = 5              # ESTIMATE: ordinary sprinkler heads
FRICTION_M = 50             # ESTIMATE: pipe friction over a few km at ~2.5 m/s
PUMP_EFF = 0.65             # pumps, motors and drives together

# the illustrative town (ESTIMATES): a lake town with its hills across town from the lake, like Salmon Arm
TOWN_BAND_KM = 5.0          # fire-facing edge to wet
ACTIVE_KM = 2.0             # zoned: only the stretch the head is aimed at runs at the active rate
FEED_KM = 3.0               # lake to the band, partly through town

# ---------------------------------------------------------------- unit costs, with sources
CAD_PER_USD = 1.38          # ESTIMATE, 2025 average
UNIT = {
    # In-band sprinkler system, per hectare. Source: vineyard/orchard overhead frost-protection sprinklers,
    # "$1,000 to $2,000 per acre" installed (vitiscribe.com, USD). Forest factor for rough ground, buried
    # laterals and steel risers that survive a burnover: 1x / 1.5x / 3x (ESTIMATE).
    "band_per_ha": {c: v * CAD_PER_USD / 0.4047 for c, v in
                    zip(CORNERS, (1000 * 1.0, 1500 * 1.5, 2000 * 3.0))},
    # Feed main per metre, before allowances. Source: City of Camrose Water Distribution Master Plan (2025$):
    # 350 mm $740/m new ground; 350 mm $1,940/m where streets are dug and restored. High: the restored
    # rate x1.5 for pipe rated to ~30 bar and rock (ESTIMATE).
    "main_350_per_m": dict(zip(CORNERS, (740.0, 1940.0, 1940.0 * 1.5))),
    # Pumping capacity per L/s, before allowances. Source: Camrose (2025$) $7,300 per L/s at municipal
    # pressures. Our head is ~3x a municipal one: x1 / x2 / x3 (ESTIMATE).
    "pump_per_lps": dict(zip(CORNERS, (7300.0, 14600.0, 21900.0))),
    # Mobile diesel generator, 1 MW class. Source: Power Generation Enterprises (Q1 2026): new
    # $195,000-$325,000; used $52,000-$145,000. Two units (one spare). USD -> CAD.
    "genset_1mw": dict(zip(CORNERS, (100000 * CAD_PER_USD, 195000 * CAD_PER_USD, 325000 * CAD_PER_USD))),
    # Storage per m3, for the gravity-tank option. Source: Camrose (2025$) $1,000/m3 before allowances;
    # Squamish DCC report (2024$): a 0.74 ML reservoir at $1,329,782 (~$1,800/m3).
    "tank_per_m3": dict(zip(CORNERS, (1000.0, 1400.0, 1800.0))),
}
ALLOWANCE = 1.5             # engineering 15% + contingency 35% (Camrose applies x1.5 to every line)
DIESEL_L_PER_KWH = 0.264    # 500 kW set at full load, 35 US gal/h (Power Generation Enterprises)
DIESEL_PER_L = 1.85         # ESTIMATE, BC, late 2026
GRID_PER_KWH = 0.12         # ESTIMATE, BC commercial
CRF = 0.04 / (1 - 1.04 ** -50)   # capital recovery: 4% over 50 years (buried water mains: 50-100 year lives)
OM_SHARE = 0.015            # ESTIMATE: yearly upkeep and test runs, share of capital


def flow_m3s(km, mmh):
    return mmh / 1000 / 3600 * BAND_DEPTH_M * km * 1000 / LANDS


def pipe_mm(q, v=2.5):
    return 2000 * math.sqrt(q / (math.pi * v))


def power_mw(q):
    head = LIFT_M + NOZZLE_BAR * 10.2 + FRICTION_M
    return q * 1000 * 9.81 * head / PUMP_EFF / 1e6


def capital(corner, band_km, active_km, feed_km):
    q_active = flow_m3s(active_km, ACTIVE_MMH)
    q_prevent = flow_m3s(band_km, PREVENT_MMH)
    q_design = max(q_active, q_prevent)
    band = band_km * BAND_DEPTH_M * 1000 / 10000 * UNIT["band_per_ha"][corner] * ALLOWANCE
    # main priced at the 350 mm rate, scaled by diameter for other sizes (cost ~ diameter, ESTIMATE)
    d = pipe_mm(q_design)
    main = feed_km * 1000 * UNIT["main_350_per_m"][corner] * (d / 350) * ALLOWANCE
    pumps = q_design * 1000 * UNIT["pump_per_lps"][corner] * ALLOWANCE
    n_sets = math.ceil(power_mw(q_design)) + 1
    gensets = n_sets * UNIT["genset_1mw"][corner]
    return dict(band=band, main=main, pumps=pumps, gensets=gensets, q=q_design, d=d,
                mw=power_mw(q_design), n_sets=n_sets, total=band + main + pumps + gensets)


def running(band_km, active_km):
    """Fuel for a 3-day fire (active stretch at 1 mm/h around the clock) and for two weeks of
    prevention (whole band at 0.3 mm/h, 10 h a day)."""
    mwh_fire = power_mw(flow_m3s(active_km, ACTIVE_MMH)) * 72
    mwh_prev = power_mw(flow_m3s(band_km, PREVENT_MMH)) * 10 * 14
    water_prev = flow_m3s(band_km, PREVENT_MMH) * 3600 * 10 * 14
    return dict(mwh_fire=mwh_fire, diesel_fire=mwh_fire * 1000 * DIESEL_L_PER_KWH,
                mwh_prev=mwh_prev, diesel_prev=mwh_prev * 1000 * DIESEL_L_PER_KWH,
                grid_prev=mwh_prev * 1000 * GRID_PER_KWH, water_prev=water_prev)


def korean_doses():
    """The Korean village system (Kim 2026, ICICT 2025 proceedings) sprays in 10-minute bursts over
    40 minutes. The chapter's figures read as 0.32 L/m2 total, but its per-minute rate implies 3.2 L/m2,
    so both are run: a 40-minute burst ending as the front arrives, Bush Creek East afternoon."""
    import lake_line_check as L
    out = []
    for wind in (40, 60):
        f0, g0, _, _ = L.run(wind)
        base = [L.fire(ft, f0, g0, wind) for ft, _ in L.FUELS]
        for total_mm in (0.32, 3.2):
            f, g, _, _ = L.run(wind, L.ARRIVAL - 40 / 60, spray_mmh=total_mm / (40 / 60))
            row = [L.fire(ft, f, g, wind) for ft, _ in L.FUELS]
            cells = " / ".join(f"{b['ROS']:.0f}{b['type'][0] if b['type'] != 'surface' else 's'}"
                               f" (was {b0['ROS']:.0f}{b0['type'][0] if b0['type'] != 'surface' else 's'})"
                               for b, b0 in zip(row, base))
            out.append(f"  {wind} km/h, {total_mm} mm in the 40 min before the front: C7 / C3 / O1B {cells}")
    return out


def main():
    lines = []
    pr = lambda s="": (print(s), lines.append(s))
    q1 = flow_m3s(1, ACTIVE_MMH)
    pr("THE WET BAND: what it costs (2025 CAD)")
    pr(f"Design: {BAND_DEPTH_M} m deep band; {ACTIVE_MMH} mm/h landing against a fire, {PREVENT_MMH} mm/h by day for "
       f"prevention; {LANDS:.0%} of the spray lands; lift {LIFT_M} m.")
    pr(f"One km of band at the active rate needs {q1 * 1000:.0f} L/s and about {power_mw(q1):.2f} MW of pumping.")
    pr("")
    pr(f"--- Illustrative town: {TOWN_BAND_KM:.0f} km of band, {ACTIVE_KM:.0f} km of it run at the active rate at once "
       f"(zoned on the forecast wind), fed {FEED_KM:.0f} km from the lake ---")
    caps = {c: capital(c, TOWN_BAND_KM, ACTIVE_KM, FEED_KM) for c in CORNERS}
    cc = caps["central"]
    pr(f"Design flow {cc['q'] * 1000:.0f} L/s -> feed main about {cc['d']:.0f} mm; pumping about {cc['mw']:.1f} MW "
       f"({cc['n_sets']} x 1 MW generator sets, one spare)")
    pr(f"{'':<34}{'low':>12}{'central':>12}{'high':>12}")
    for k, label in (("band", "sprinklers in the band"), ("main", "feed main from the lake"),
                     ("pumps", "pump station"), ("gensets", "generator sets"), ("total", "TOTAL")):
        pr(f"{label:<34}" + "".join(f"{caps[c][k] / 1e6:>11.1f}M" for c in CORNERS))
    pr(f"{'per km of band':<34}" + "".join(f"{caps[c]['total'] / TOWN_BAND_KM / 1e6:>11.1f}M" for c in CORNERS))
    pr("Allowance of 50% for engineering and contingency is included in every line but the generators.")
    pr("")
    pr("--- The same town, if the band sits beside the lake (feed 0.5 km) ---")
    near = {c: capital(c, TOWN_BAND_KM, ACTIVE_KM, 0.5) for c in CORNERS}
    pr(f"{'TOTAL':<34}" + "".join(f"{near[c]['total'] / 1e6:>11.1f}M" for c in CORNERS))
    pr("")
    tank = flow_m3s(ACTIVE_KM, ACTIVE_MMH) * 12 * 3600
    pr(f"--- Gravity-tank option: {tank:,.0f} m3 runs the {ACTIVE_KM:.0f} km active stretch for 12 h with no pumps ---")
    pr(f"{'new tank':<34}" + "".join(f"{tank * UNIT['tank_per_m3'][c] * ALLOWANCE / 1e6:>11.1f}M" for c in CORNERS))
    pr("A new tank costs more than the pumps it replaces; it pays only where a reservoir already sits above the band.")
    pr("")
    run = running(TOWN_BAND_KM, ACTIVE_KM)
    pr("--- Running costs ---")
    pr(f"A 3-day fire, {ACTIVE_KM:.0f} km active around the clock: {run['mwh_fire']:.0f} MWh, about "
       f"{run['diesel_fire']:,.0f} L of diesel (${run['diesel_fire'] * DIESEL_PER_L:,.0f})")
    pr(f"Two weeks of prevention, all {TOWN_BAND_KM:.0f} km by day: {run['mwh_prev']:.0f} MWh, {run['water_prev']:,.0f} m3 of water; "
       f"diesel {run['diesel_prev']:,.0f} L (${run['diesel_prev'] * DIESEL_PER_L:,.0f}) or grid ${run['grid_prev']:,.0f}")
    pr("")
    pr("--- Does it pay? Yearly cost (capital over 50 years at 4%, plus 1.5% upkeep) against damage it prevents ---")
    pr("Real anchors: Salmon Arm 1998 fire, 40 buildings destroyed, ~7,000 evacuated, >$10M to put out (BC Wildfire")
    pr("Service); Bald Range 2026, ~150 structures, >$300M insured (Insurance Bureau of Canada).")
    pr("Return period = how rarely a town-threatening fire can come and the band still pays for itself.")
    pr(f"{'cost corner':<12}{'per year':>10}   " + "   ".join(f"prevents ${d}M" for d in (25, 50, 150)))
    for c in CORNERS:
        yearly = caps[c]["total"] * (CRF + OM_SHARE)
        cells = "   ".join(f"1 in {d * 1e6 / yearly:>4.0f} yr" for d in (25, 50, 150))
        pr(f"{c:<12}{yearly / 1e6:>9.2f}M   {cells}")
    pr("'Prevents' is damage avoided per event, after embers that cross the band; ESTIMATE. For scale, a 1998-size")
    pr("loss of 40 buildings is roughly $25-50M today; a Bald Range-size loss is $300M+.")
    pr("")
    pr("--- The Korean village system's doses, run through the same fire model (prior-art check) ---")
    for l in korean_doses():
        pr(l)
    pr("(s = surface, p = passive crown, a = active crown; head spread in m/min)")
    with open("wet_band_costing_results.txt", "w") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
