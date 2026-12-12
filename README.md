# BC Wildfire Drone Network — Calibrated Season Simulations

![Backtest: model bands vs eleven real seasons](backtest_v3.png)

**Question:** what does a network of heavy-lift firefighting drones (350–400 kg payload, night- and smoke-capable) cost, and what does it return across a British Columbia fire season, on one Interior zone — the Shuswap/Thompson, Adams Lake to Kelowna?

**Answer, as of v3 (September 2026), on eleven real seasons 2015–2025:** a twelve-base, four-aircraft network returns about **+$17M per season at the median against ~$30M to run — roughly 1.6×**, with a 14% chance of a losing year and a worst decile of −$9M. In campaign years (2021, 2023 class) it returns on the order of 9×. **Under pessimistic capex/ops assumptions it loses money; under optimistic ones it clears $90M with no losing years.** The sign is decided by three numbers this model does not own: real capital cost per aircraft, real operating cost per aircraft, and the value of a prescribed-fire hectare.

An earlier version of this work claimed ~4× and +$107M. Calibration against 50 years of provincial fire data and twelve years of station weather took that number away. That revision is the most important thing in this repository.

## What the calibration changed

| Finding | Before (v1/v2, synthetic seasons) | After (v3, real data) |
|---|---|---|
| Conventional escape rate | ~19–22% (provincial framing) | 4–8% typical, regime-mixture; 0.4–15.6% observed |
| Wind days per season | 3 | 28–53 real gust ≥50 km/h days; megafire = *coincidence* of wind × heat × drought × armed inventory |
| Campaign-fire mechanisms | 1 (wind day) | 3: wind-coincidence (2023), drought-persistence (2021 heat dome), routine escape |
| Headline ROI | ~4× | ~1.6× central; sign flips across brackets |
| Rx burn program | valuable add-on | **load-bearing** — without it the network loses money at the median |
| Detection stack ($200 sniffer + scouts) | "worth more than doubling the fleet" | catastrophe insurance: ~$2M at median, **~$31M in the worst decile** |
| Fleet depth | 12×4 optimal, 12×6 marginal | 12×4 ≈ 9×4; 12×6 dominated in every corner |

## What survived calibration

- Suppression cost is violently convex in fire size, so the network's value is **response time**, not $/litre — it loses to helicopters on volume and wins on the first hours, at night, in smoke.
- **Inventory doctrine:** you cannot predict which of forty wind days is the loaded one. Armed inventory — active escapes plus undetected holdovers — must be held at zero across *all* of them. Bush Creek East (Aug 17 2023: 60 km/h, 37°C, 0 mm) was not even that year's windiest day.
- **The burn program sizes the bases.** Suppression sizes the aircraft; the shoulder-season prescribed-fire capacity (~12,500 ha/season modelled) is what makes the standing infrastructure pay.
- **Detection is insurance, not income.** Cheap, near-worthless in ordinary seasons, decisive in the worst decile.
- **Line defense is binary.** Ember-screen capacity is a phase transition (~5.8 spots/hour/aircraft); a line is defended or it isn't.
- **Herding fire with rotor wash does not work** (negative result); miss-generation and fork-picking survive as narrow tactics.

## Tactics tested since v3 (October–December 2026)

- **A maze, not patches, until embers fly.** Treated patches smaller than the front buy almost nothing. Staggered strips that leave no straight downwind path (a "burn maze") delay a front's arrival at a town by about 2 hours with 10% of the approach treated and about 6 hours with 20%, when there's no spotting. Heavy spotting cuts that to 1–2 hours, and extreme spotting erases every pattern (`fuel_pattern_sim.py`).
- **Steering fails.** Oblique breaks and chevrons can move where a front first touches the far edge, but every layout still reaches the whole town, because the front is wider than the town. A fast-fuel corridor brings the fire to the town about an hour sooner (`fuel_steer_sim.py`).
- **Wet the fuel, not the air.** Humidifying the air ahead of a front at the proposed rate slows it by a third at most, and crown fires keep crowning; about 1 mm/h of water landing on the fuel for two hours drops C-7, C-3 and grass to surface fire (`lake_line_check.py`). Built as a sprinkler band at Salmon Arm, on a hot, windy day it cuts the expected loss by about a quarter, drones alone by about a sixth, and both together by about three-eighths; embers carried past the band are the limit (`salmon_arm_defence_sim.py`).

## Known weaknesses

1. **The catastrophic tail is thin.** 2021 (135,000 ha real) sits above the model's P90 (~76k); even conditioned on its known escape regime the model reaches only ~94k. The heat-dome class is under-generated ~1.4×.
2. **Ordinary-year medians run high** (2–4×). Bands contain reality; medians are pessimistic about quiet years. Together with (1), the network's median value is probably slightly optimistic and its P95 slightly pessimistic.
3. **Zone boundary truncation.** 2017's Elephant Hill (192,000 ha) burned just outside the box; the model's 2017 median is "right about the weather, wrong about the box."
4. **Eleven years is eleven years.** Constants were tuned to bracket 10/11 seasons and then locked; further tuning would fit noise.
5. **WUI damage is a pure tail term** (median $0, mean ~$32M, P95 ~$199M). It owns the P95 and the moral argument, not the median.
6. Aircraft capex ($1.0–2.7M) and ops ($120–400K/yr) are estimates awaiting vendor correction. Prescribed-fire value ($1,000–7,000/ha) is triangulated from US/Australian literature and flagged. See [ASSUMPTIONS.md](ASSUMPTIONS.md).

## Files

| File | What it is |
|---|---|
| `unified_season_sim_v3.py` | The season model. `--backtest` reproduces the figure's numbers; `--brackets` runs pessimistic/optimistic corners. |
| `calibrated_components.py` | Fitted pieces: regime-mixture escape rate, two-class fire sizes, coincidence wind model, real ignition loader. Imported by v3. |
| `calib_escape.py` / `calib_sizetail.py` / `calib_weather.py` | The three calibrations against real data. Run each to see the fits and their failures. |
| `backtest.py`, `make_backtest_figure.py` | Backtest harness and the header figure. |
| `data/incidents.csv` | 32,621 BC Wildfire Service fires 1950–2025 in the zone box (−120.4…−118.0, 49.8…51.8). |
| `data/kamloops_daily_weather.csv` | Kamloops A (climate ID 1163781) daily tmax/precip/gust, 2015–2026, Environment Canada. |
| `data/lakes.csv`, `data/watersheds.csv`, `data/perimeters.csv` | Spatial layers (BC Data Catalogue), not yet wired into the season model. |
| `unified_season_sim_v2.py`, `unified_season_sim.py` | Earlier synthetic-season versions, kept for the record of what changed. |
| `strike_chase_sim.py`, `two_tier_strike_chase_sim.py` | Lightning-strike chase: heavy-only doctrine, then scouts-sense/Wasps-shoot (matches kills for ~6% of the Wasp-hours). |
| `ember_screen_sim.py`, `herding_sim.py` | Line defense as a phase transition (~5.8 spots/h/aircraft), and the herding negative result. |
| `fuel_pattern_sim.py`, `make_fuel_pattern_figure.py`, `fuel_pattern_results.txt`, `fuel_pattern.png` | Treating fuel in patterns ahead of a town, on an arrival-time model of a front crossing a 5 km approach: patches smaller than the front buy almost nothing; staggered strips that leave no straight downwind path (a "burn maze") buy hours, until spotting jumps them. |
| `fuel_steer_sim.py`, `make_fuel_steer_figure.py`, `fuel_steer_results.txt`, `fuel_steer.png` | Trying to steer a front around a town with oblique breaks, a chevron or a fast-fuel corridor (negative result): the front is wider than the town, and a fast corridor brings the fire sooner. |
| `staging_simulation.py`, `pincer_containment_sim.py`, `siege_capacity_sim.py`, `holdover_patrol_sim.py`, `sniffer_patrol_sim.py`, `burnbox_sim.py`, `stove_confound_sim.py` | Component sims from which v1–v3 were composed. |
| `cffdrs_port.py`, `validate_cffdrs_port.py` | Python port of the Canadian Forest Service's fire danger and behaviour equations (hourly FFMC, grass moisture, ISI, FBP spread and crowning), matched against every row of the cffdrs R package's own test tables. |
| `lake_line_check.py`, `lake_line_results.txt`, `lake_line_check.png` | First check of the lake-fed line from `handoffs/` on the Bush Creek East afternoon: humidifying the air at the proposed rate slows the front by a third at most, and crowns keep crowning; about 1 mm/h of water landing on the fuel drops it to surface fire, and about 0.3 mm/h by day holds it there in prevention mode. |
| `wet_band_costing.py`, `wet_band_costing_results.txt` | What a wet band costs for an illustrative lake town (low / central / high, sourced unit costs), when it pays for itself, and the Korean spray-tower doses run through the same fire model. |
| `salmon_arm_defence_sim.py`, `salmon_arm_defence_results.txt`, `salmon_arm_defence.png` | Salmon Arm with no new defence, drones alone, a wet band alone, or both, when a front reaches the town on a hot, windy day: the real near-town fire record, Kamloops winds, how deep a front gets into the band (FBP), embers past the band, the drones' wind limits, Salmon Arm's own water system for the cost, and loss multipliers for the season model. |
| `handoffs/` | Working notes passed between voice calls and this repo. |
| `ASSUMPTIONS.md` | Every load-bearing number, its source, its bracket, and which way its bias points. |
| `docs/Calibrated_Case_Shuswap_Drone_Network.pdf` | The consolidated study (8 pp): the v3 result, how the zone burns, what the network changes, the burn program, the calibration story, assumptions. `make_study.py` rebuilds it. |

Run anything with `python3 <file>`; numpy only (matplotlib for figures). Every script prints its own results.

## Data sources

BC Wildfire Service historical incidents and perimeters via the BC Data Catalogue; Environment and Climate Change Canada daily climate data, station Kamloops A; published BCWS season statistics. Aircraft class parameters from public specifications of the Thunder Wasp / Fire Wasp class.

## Author

Ben Watson (Lucid), independent researcher, Salmon Arm BC — ben.watson.research@proton.me. MIT licence.
