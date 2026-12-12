"""
The first check from handoffs/voice-to-wildfire-2026-12-12-lake-mist-line.md:
does a lake-fed mist line change what a front does when it reaches the treated band?

Method: the Canadian Forest Fire Danger Rating System, run through cffdrs_port.py (a line-for-line
port of the CFS cffdrs R package, matched against the package's own test tables). The hourly Fine
Fuel Moisture Code tracks the litter, the Grass Fuel Moisture model tracks cured grass (with sun
heating the fuel), and the FBP System turns moisture and wind into spread rate, crowning and intensity.

The day: Bush Creek East's run, 17 Aug 2023. Peak 37.3 C and 0 mm are from the Kamloops A record in
this repo (data/kamloops_daily_weather.csv). Peak RH (~13%) is an estimate: a 4 C dewpoint, typical of
that heat; the daily file has no humidity. Wind is swept, because 60 km/h was the day's peak GUST and
the FBP System wants the sustained 10 m wind, which was more likely 30-40 km/h.

The front reaches the band at 16:00. The line runs for 1, 2 or 3 hours before that. Treatments:
  AIR    water evaporated into the air flowing into the band: 3 g/m3 (the handoff's design),
         6 g/m3, and all the way to saturation (fog), the most air treatment can ever do.
         Cooling and humidity follow from evaporative cooling at constant enthalpy. At saturation the
         fog also shades grass (no sun on the fuel).
  SPRAY  coarse water landing on the fuel at 0.25-2 mm/h, with the air left hot and dry (so none of
         the humidity benefit is counted).
  AS WRITTEN  the handoff's line: 3 g/m3 into the air plus the ~10 mm/h of drizzle it works out
         would land on a 500 m band.

Pass test from the handoff: head spread rate at least halved, or crown fire drops to surface fire.

Also run: a sensitivity sweep over the two estimates (peak RH, BUI), the fuel on the real night at
03:00 (the natural trough the line was meant to imitate), and prevention mode from handoff 3 (spray
every day 10:00-20:00 at low rates; read the band on the bad afternoon).

Run: python3 lake_line_check.py     (numpy, matplotlib for the figure; a few minutes)
"""
import os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cffdrs_port as P

# ---------------------------------------------------------------- the day (Bush Creek East, 17 Aug 2023)
TMAX, TMIN = 37.3, 19.0          # C; TMAX from data/kamloops_daily_weather.csv, TMIN estimate
DEWPOINT = 4.0                   # C, estimate (peak RH ~13%)
PRESS = 95.0                     # kPa, ~550 m
BUI = 150.0                      # estimate for a severe late-season drought (BE barely depends on it)
FMC = float(P.fmc(50.9, 119.4, 500, 229))   # foliar moisture for mid-August at Salmon Arm
CURING = 95.0                    # % cured grass, late August
ISOL_PEAK = 0.7                  # kW/m2 sun on the fuel at 16:00 PDT, clear sky (estimate)
ARRIVAL = 16.0                   # hour the front reaches the band
DT = 0.1                         # hours per step (6 minutes)
FUELS = [("C7", "ponderosa / Douglas-fir"), ("C3", "lodgepole pine"), ("O1B", "standing cured grass")]


def es_kpa(t):
    return 0.6107 * 10 ** (7.5 * t / (237.3 + t))


def rh_from(t, td):
    return 100 * es_kpa(td) / es_kpa(t)


def day_weather(hour, wind_peak):
    """Diurnal curve: coolest at 05:00, hottest 16:00; fixed dewpoint; wind calm at night,
    rising to its peak by 14:00."""
    h = hour % 24
    if 5 <= h <= 16:
        f = 0.5 - 0.5 * np.cos(np.pi * (h - 5) / 11)
    else:
        hh = (h - 16) % 24
        f = 0.5 + 0.5 * np.cos(np.pi * hh / 13)
    t = TMIN + (TMAX - TMIN) * f
    rh = min(100.0, rh_from(t, DEWPOINT))
    if 8 <= h <= 14:
        w = 5 + (wind_peak - 5) * (h - 8) / 6
    elif 14 < h <= 20:
        w = wind_peak
    elif 20 < h <= 23:
        w = wind_peak - (wind_peak - 5) * (h - 20) / 3
    else:
        w = 5.0
    sun = ISOL_PEAK * max(0.0, np.sin(np.pi * (h - 6) / 15)) / np.sin(np.pi * 10 / 15) if 6 < h < 21 else 0.0
    return t, rh, w, sun


def evaporate(t, rh, grams):
    """Evaporate `grams` of water into each m3 of air at constant enthalpy. Returns (T, RH, grams used).
    Stops at saturation (the wet-bulb point)."""
    p = PRESS
    e = rh / 100 * es_kpa(t)
    w0 = 0.622 * e / (p - e)
    rho = p * 1000 / (287.05 * (t + 273.15))
    lv, cp = 2.45e6, 1005.0 + 1860.0 * w0

    def state(dw):
        tn = t - lv * dw / cp
        wn = w0 + dw
        en = wn * p / (0.622 + wn)
        return tn, 100 * en / es_kpa(tn)
    dw_target = grams / 1000 / rho
    tn, rhn = state(dw_target)
    if rhn <= 100:
        return tn, rhn, grams
    lo, hi = 0.0, dw_target                      # bisect for saturation
    for _ in range(60):
        mid = (lo + hi) / 2
        if state(mid)[1] > 100:
            hi = mid
        else:
            lo = mid
    tn, rhn = state(lo)
    return tn, 100.0, lo * rho * 1000


def run(wind_peak, start_hour=None, air_g=0.0, spray_mmh=0.0):
    """Two days of the same weather to settle the fuel, then optional treatment of the band from
    start_hour until ARRIVAL. Returns (FFMC, GFMC, air T, air RH) at arrival."""
    ffmc, gmc = 85.0, 85.0
    steps = int(round((48 + ARRIVAL) / DT))
    t_air = rh_air = None
    for k in range(steps):
        hour = k * DT
        t, rh, w, sun = day_weather(hour, wind_peak)
        rain = 0.0
        treating = start_hour is not None and hour >= 48 + start_hour
        if treating:
            if air_g > 0:
                t, rh, used = evaporate(t, rh, air_g)
                if rh >= 99.9:
                    sun = 0.0                     # fog shades the fuel
            rain = spray_mmh * DT
        ffmc = float(P.hffmc_step(t, rh, w, rain, ffmc, DT))
        gmc = float(P.grass_fuel_moisture_code(P.grass_fuel_moisture(t, rh, w, rain, sun, gmc, 0.3, DT)))
        t_air, rh_air = t, rh
    return ffmc, gmc, t_air, rh_air


def fire(ft, ffmc, gmc, wind):
    m = gmc if ft == "O1B" else ffmc              # grass runs on its own moisture model
    return P.behaviour(ft, m, wind, BUI, FMC, cc=CURING)


TREATMENTS = [
    ("untreated", dict()),
    ("air 3 g/m3 (handoff design)", dict(air_g=3)),
    ("air 6 g/m3", dict(air_g=6)),
    ("air to saturation (fog)", dict(air_g=50)),
    ("spray 0.25 mm/h", dict(spray_mmh=0.25)),
    ("spray 0.5 mm/h", dict(spray_mmh=0.5)),
    ("spray 1 mm/h", dict(spray_mmh=1.0)),
    ("spray 2 mm/h", dict(spray_mmh=2.0)),
    ("as written: 3 g/m3 + 10 mm/h", dict(air_g=3, spray_mmh=10.8)),
]
WINDS = [20, 30, 40, 60]
HOURS = [1, 2, 3]


def water_power(name, kw, wind):
    """Water (t/s) and power (MW) per km of line. Estimates:
    air: Q = U*H*L*X/eta, H = 50 m treated depth, eta = 0.5 evaporates where useful; misting ~5 MJ/m3.
    spray: Q = R*B*L/eta, B = 300 m band, eta = 0.7 lands; nozzles at ~5 bar (0.5 MJ/m3).
    both: lift 200 m (2 MJ/m3); pumps and drives 65% efficient."""
    u = wind / 3.6
    q_air = 0.0
    if kw.get("air_g"):
        t, rh = day_weather(16, wind)[:2]
        g = evaporate(t, rh, kw["air_g"])[2]
        q_air = u * 50 * 1000 * g / 1000 / 1000 / 0.5          # t/s
    q_spray = kw.get("spray_mmh", 0) / 1000 / 3600 * 300 * 1000 / 0.7
    if name.startswith("as written"):
        q_spray = 0.0          # in the handoff the drizzle is the unevaporated half of the air supply
    mw = ((q_air * (5e6 + 2e6) + q_spray * (0.5e6 + 2e6)) / 0.65) / 1e6
    return q_air + q_spray, mw


def main():
    out = []
    pr = lambda s="": (print(s), out.append(s))
    t16, rh16, _, sun16 = day_weather(16, 40)
    pr(f"Bush Creek East afternoon, 16:00: {t16:.1f} C, RH {rh16:.0f}%, sun on fuel {sun16:.2f} kW/m2; "
       f"BUI {BUI:.0f} (est.), foliar moisture {FMC:.0f}%, grass {CURING:.0f}% cured")
    for g in (3, 6, 50):
        tn, rhn, used = evaporate(t16, rh16, g)
        pr(f"  evaporating {min(g, used):4.1f} g/m3 into that air -> {tn:.1f} C, RH {rhn:.0f}%"
           + ("  (saturated: fog)" if rhn >= 99.9 else ""))
    pr("")
    results = {}
    for wind in WINDS:
        base_ffmc, base_gmc, _, _ = run(wind)
        pr(f"=== sustained wind {wind} km/h at the band; front arrives 16:00 ===")
        for hrs in HOURS:
            pr(f"--- line running {hrs} h before arrival ---")
            pr(f"{'treatment':<31}{'FFMC':>6}{'GFMC':>6}  " + "  ".join(f"{ft:>4} ROS  type          " for ft, _ in FUELS)
               + f"{'water t/s/km':>13}{'MW/km':>7}")
            for name, kw in TREATMENTS:
                if name == "untreated":
                    ffmc, gmc = base_ffmc, base_gmc
                else:
                    ffmc, gmc, _, _ = run(wind, ARRIVAL - hrs, **kw)
                cells = []
                for ft, _ in FUELS:
                    b = fire(ft, ffmc, gmc, wind)
                    b0 = fire(ft, base_ffmc, base_gmc, wind)
                    ratio = b["ROS"] / b0["ROS"]
                    crown_drop = b0["type"] != "surface" and b["type"] == "surface"
                    passed = ratio <= 0.5 or crown_drop
                    results[(wind, hrs, name, ft)] = dict(b, ratio=ratio, passed=passed, ffmc=ffmc, gmc=gmc)
                    cells.append(f"{b['ROS']:5.1f} {b['type'][:13]:<13}{'*' if passed and name != 'untreated' else ' '}")
                q, mw = water_power(name, kw, wind) if name != "untreated" else (0, 0)
                pr(f"{name:<31}{ffmc:6.1f}{gmc:6.1f}  " + "  ".join(cells) + f"{q:13.2f}{mw:7.1f}")
            pr("")
    pr("ROS in m/min (head fire). * = passes the handoff's test (spread at least halved, or crown -> surface).")
    pr("FFMC drives C7 and C3; GFMC (grass moisture, with sun on the fuel) drives O1B.")
    with open("lake_line_results.txt", "w") as fh:
        fh.write("\n".join(out) + "\n")
    return results


def figure(results):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    show = [("untreated", "#222222", "-"), ("air 3 g/m3 (handoff design)", "#9ecae1", "-"),
            ("air to saturation (fog)", "#3182bd", "-"), ("spray 0.5 mm/h", "#e6550d", "--"),
            ("spray 1 mm/h", "#a63603", "--")]
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), dpi=150)
    for ax, (ft, label) in zip(axs, FUELS):
        for name, col, ls in show:
            ys = [results[(w, 2, name, ft)]["ROS"] for w in WINDS]
            ax.plot(WINDS, ys, color=col, ls=ls, marker="o", ms=4, lw=1.8, label=name)
            for w, y in zip(WINDS, ys):
                if results[(w, 2, name, ft)]["type"] != "surface":
                    ax.plot(w, y, marker="^", color=col, ms=8, mfc="none")
        ax.set_title(f"{ft} ({label})", fontsize=9)
        ax.set_xlabel("sustained 10 m wind, km/h", fontsize=8)
        ax.set_xticks(WINDS)
        ax.tick_params(labelsize=7)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axs[0].set_ylabel("head fire spread in the band, m/min", fontsize=8)
    axs[0].legend(fontsize=6.5, frameon=False, loc="upper left")
    fig.suptitle("Bush Creek East afternoon, line running 2 h before the front: what reaches the band "
                 "(triangle = crown fire)", fontsize=9.5)
    plt.tight_layout(rect=(0, 0, 1, 0.94))
    plt.savefig("lake_line_check.png")




def sensitivity():
    """Do the verdicts survive the two estimates? Peak RH via dewpoint (0 to 8 C) and BUI (100 to 200),
    40 km/h, line running 2 h. Also: the fuel on that night at 03:00, the natural trough the line imitates."""
    global DEWPOINT, BUI
    keep = (DEWPOINT, BUI)
    lines = ["", "=== sensitivity: 40 km/h, line running 2 h; C7 / C3 / O1B head spread m/min (type) ==="]
    cases = ["untreated", "air 3 g/m3 (handoff design)", "air to saturation (fog)", "spray 0.5 mm/h", "spray 1 mm/h"]
    for dp in (0.0, 4.0, 8.0):
        for bui in (100.0, 200.0):
            DEWPOINT, BUI = dp, bui
            t16, rh16 = day_weather(16, 40)[:2]
            row = []
            for name in cases:
                kw = dict(TREATMENTS)[name]
                f, g, _, _ = run(40) if name == "untreated" else run(40, ARRIVAL - 2, **kw)
                cells = []
                for ft, _ in FUELS:
                    b = fire(ft, f, g, 40)
                    cells.append(f"{b['ROS']:.0f}{b['type'][0] if b['type'] != 'surface' else 's'}")
                row.append("/".join(cells))
            lines.append(f"dewpoint {dp:.0f} C (RH {rh16:.0f}%), BUI {bui:.0f}:  " +
                         "   ".join(f"{n.split(' (')[0]}: {r}" for n, r in zip(cases, row)))
    DEWPOINT, BUI = keep
    lines.append("(s = surface, p = passive crown, a = active crown)")
    # the natural night trough on that day, and the 16:00 band under spray, for comparison
    ffmc_n, gmc_n = 85.0, 85.0
    for k in range(int(round((24 + 3) / DT))):
        t, rh, w, sun = day_weather(k * DT, 40)
        ffmc_n = float(P.hffmc_step(t, rh, w, 0, ffmc_n, DT))
        gmc_n = float(P.grass_fuel_moisture_code(P.grass_fuel_moisture(t, rh, w, 0, sun, gmc_n, 0.3, DT)))
    t3, rh3, w3, _ = day_weather(3, 40)
    lines.append("")
    lines.append(f"That night at 03:00 ({t3:.0f} C, RH {rh3:.0f}%, wind {w3:.0f} km/h): FFMC {ffmc_n:.1f}, GFMC {gmc_n:.1f}.")
    for ft, _ in FUELS:
        b_night = fire(ft, ffmc_n, gmc_n, w3)
        b_nightfuel_daywind = fire(ft, ffmc_n, gmc_n, 40)
        lines.append(f"  {ft}: night fuel + night wind {b_night['ROS']:.1f} m/min ({b_night['type']}); "
                     f"night fuel + 40 km/h afternoon wind {b_nightfuel_daywind['ROS']:.1f} m/min ({b_nightfuel_daywind['type']})")
    for l in lines:
        print(l)
    with open("lake_line_results.txt", "a") as fh:
        fh.write("\n".join(lines) + "\n")




def run_prevention(wind_peak, rate, on=10.0, off=20.0):
    """Prevention mode (handoff 3): spray every day from `on` to `off` at `rate` mm/h, through two
    settling days and the bad day; the band is read at 16:00 on the bad day."""
    ffmc, gmc = 85.0, 85.0
    for k in range(int(round((48 + ARRIVAL) / DT))):
        hour = k * DT
        t, rh, w, sun = day_weather(hour, wind_peak)
        rain = rate * DT if on <= (hour % 24) < off else 0.0
        ffmc = float(P.hffmc_step(t, rh, w, rain, ffmc, DT))
        gmc = float(P.grass_fuel_moisture_code(P.grass_fuel_moisture(t, rh, w, rain, sun, gmc, 0.3, DT)))
    return ffmc, gmc


def prevention(wind=40):
    """How little flow holds the band through a bad afternoon if the line runs every day, 10:00-20:00?
    Water and energy per km use the same estimates as water_power (300 m band, 70% lands, 200 m lift,
    ~5 bar heads, 65% efficient pumps)."""
    lines = ["", f"=== prevention mode: spray every day 10:00-20:00; the band at 16:00 on the bad day, {wind} km/h ===",
             f"{'mm/h':>5}{'FFMC':>7}{'GFMC':>7}   C7 / C3 / O1B head spread m/min (type)"
             f"{'m3/km per day':>16}{'m3/km two weeks':>17}{'MWh/km two weeks':>18}"]
    for rate in (0.0, 0.1, 0.2, 0.3, 0.5):
        f, g = run_prevention(wind, rate)
        cells = []
        for ft, _ in FUELS:
            b = fire(ft, f, g, wind)
            cells.append(f"{b['ROS']:.1f}{b['type'][0] if b['type'] != 'surface' else 's'}")
        q = rate / 1000 / 3600 * 300 * 1000 / 0.7
        per_day = q * 10 * 3600
        mwh = q * 2.5e6 / 0.65 * 10 * 3600 * 14 / 3.6e9
        lines.append(f"{rate:5.1f}{f:7.1f}{g:7.1f}   {' / '.join(cells):<38}{per_day:16,.0f}{per_day * 14:17,.0f}{mwh:18.1f}")
    lines.append("(s = surface, p = passive crown, a = active crown)")
    for l in lines:
        print(l)
    with open("lake_line_results.txt", "a") as fh:
        fh.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    res = main()          # the 20-60 km/h, 1-3 hour grid -> lake_line_results.txt
    figure(res)           # lake_line_check.png
    sensitivity()         # do the verdicts survive the humidity and drought estimates? + the real night
    prevention()          # handoff 3: the least daily spray that holds the band through a bad afternoon
