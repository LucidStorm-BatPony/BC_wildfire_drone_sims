# Assumptions Ledger

Every load-bearing number in these simulations, with sources, brackets, and
known bias directions. The season model should be read against the **bracket**,
not the central value. Where sources disagree, that disagreement is the error
bar. Corrections and better sources welcome: ben.watson.research@proton.me

Legend for bias direction: how the *source type* tends to lean.
Agency figures lean conservative (budget-defensive); vendor figures lean
favourable (sales); academic figures vary with study region and era.

---

## 1. Aircraft capital cost — $1.5M per airframe (bracket $1.0–2.7M)

No public Thunder Wasp price exists. Bracket built by lift-parity substitution:

| Anchor | Value | Source type | Lean |
|---|---|---|---|
| BCWS lift comparison: 3 Thunder Wasps ≈ 1 medium helicopter (1,100–1,600 kg) | parity ratio 3:1 | agency (via CTIF/CBC) | neutral |
| Medium utility helicopter purchase price | ~$3–8M | market | neutral |
| Implied lift-parity Wasp price | $1.0–2.7M | derived | — |
| Amortization used in model | 4 yr straight-line | assumption | conservative (short life) |

**Status: placeholder pending vendor figures. First number to replace in any
calibration engagement.**

## 2. Aircraft seasonal operating cost — $200K/aircraft/season (bracket $120–400K)

| Anchor | Value | Source type | Lean |
|---|---|---|---|
| Medium helicopter operating cost (AB 412, S64F, Mediterranean 2021) | €2,500–3,600/h | agency stats | neutral |
| Crewed survey helicopter | ~$3,000/h | industry press | neutral |
| Transport Canada SFOC crewing ratio: 1 operator : 5 drones | labour ÷5 vs crewed | regulatory fact | hard floor |
| Single 220 hp turboshaft fuel burn | ~60–80 L/h | engineering estimate | neutral |
| Implied model rate at ~300 flight-h/season | ~$670/h all-in | derived | conservative vs crewed ¼-rate |

## 3. Prescribed-fire treatment value — $2,500/ha (bracket $1,000–7,000)

The load-bearing assumption of the burn-program channel. Three independent lines:

| Anchor | Value | Source type | Lean |
|---|---|---|---|
| Rx burn cost, Sierra Nevada review | $62–1,235/ha | academic | region-cheap vs BC |
| Rx burn cost, Stanford SIEPR | $100–1,000/acre (~$250–2,500/ha) | academic/policy | neutral |
| Fuel-treatment benefit:cost, USFS/PERC 2026 | $3.75 saved per $1 (property+smoke+carbon); $5–6:1 suppression-only | agency-adjacent | may lean favourable |
| Benefit:cost, California-wide analysis | 2.1–3.7 : 1 | policy institute | conservative inputs |
| Implied value/ha (BC-plausible cost $500–1,200 × B:C 2–6) | $1,000–7,000 | derived | — |
| Cost-curve note (Queensland GLM, 527 burns) | cost/ha falls with burn size and water proximity, rises near buildings | academic | — |

The Queensland cost drivers matter structurally: a drone holding force enables
larger burns and near-community burns and carries its own water access — i.e.
the network moves prescribed fire *down its own cost curve*, which the model
does not currently credit (conservative omission).

## 4. Fire-season calibration targets

| Anchor | Value | Source |
|---|---|---|
| BC fires/season (recent) | ~1,370–1,530 | BCWS |
| Held under 4 ha | ~85% | BCWS 2025 |
| Provincial suppression cost | $0.5–1B+/yr | BC budget reporting |
| July 2026 siege | ~100 starts/24 h observed; warnings to 150/day | BCWS |
| Lightning holdover fraction | ~15% smolder days–weeks | published fire science (WSU/NSF) |
| Bush Creek East timeline | ignited Jul 12 2023; wind-driven run Aug 17–18 | public record |

## 5. Fire behaviour and tactics parameters

| Parameter | Value used | Basis | Confidence |
|---|---|---|---|
| Head ROS distribution | lognormal, median 1.2 m/min, tail to 40 | calibrated to BCWS outcome stats | medium |
| Byram intensity ceiling for drops | ~2,500 kW/m | fire-behaviour literature | medium |
| Overnight intensity collapse | enables ~3× containment ceiling | diurnal fire behaviour | medium-high |
| Kill cliff (drops vs fire age) | 1 drop <30 min → 4+ by 60–120 min | drop-coverage geometry + growth | medium; needs operational validation |
| Rekindle clock after drop | ~20–30 min severe conditions | literature + assumption | low-medium |
| Spotting rates (ember screen) | 2 / 8 / 20 spots/km/h scenario classes | literature spans wide | scenario, not prediction |
| Smoldering CO emission factor | ~2–3× flaming, ~200 g/kg | emissions literature | high |
| Night drainage dispersion | Pasquill class F, valley-capped | flat-terrain formulas hand-adapted | low-medium; flagged |
| Sniffer detection thresholds | 20 ppb single / 8 ppb dual-species | sensor specs + background variability | medium; woodstove confounder quantified in `stove_confound_sim.py` |
| Herding steering authority | ~10°/h full shoulder, saturating | flank/head ROS geometry | low; negative result robust to range tested |
| Fuel-pattern spread shape | head : flank : back = 1 : 0.18 : 0.10 (length-to-breadth ~3), head 0.3 m/s | wind-driven surface run | medium |
| Spread rate in treated fuel | 5% of untreated | thinned or recently burned ground | low-medium; the burn-maze result leans on it |
| Fuel-pattern spotting distance | mean 100 / 300 / 1,500 m with the 2 / 8 / 20 spot classes | scenario classes | scenario, not prediction |

## 6. Known conservative omissions (model undervalues the network)

- No credit for burn-cost reduction from the holding force (§3 note).
- No credit for the distributed wind-sensing network (early frontal detection).
- No credit for crew-risk elimination (zero aviation personnel airborne at night).
- Scout tier priced at heavy-lift rates in the single-tier chase baseline.

## 7. Known optimistic risks (model may overvalue the network)

- Cost placeholders (§1–2) could be low; single-vendor supply.
- Detection latency assumes functioning IR overwatch; weather-degraded nights untested.
- Water-source distance treated as favourable; ember-screen capacity halves if cycle doubles.
- Airspace/regulatory constraints on night autonomous swarms not modelled.
- $2,500/ha value assumes treatments intersect future fire paths (placement quality).


## 8. Season model v3 constants (added October 2026)

Constants introduced by the calibrated rebuild. The first block is fitted or locked by backtest; the second is bracketed judgement.

| Constant | Value | How set |
|---|---|---|
| Escape-rate logit | -5.31 + 3.24·(lightning fraction) + 0.035·(days > 32 °C) | Fit to 11 modern zone years; LOO MAE 3.6 pts |
| P(extreme regime) | 2/11 per season; rate 13–16% | Observed: 2018, 2021 |
| Routine escape size | lognormal μ 3.60, σ 1.76, capped 5,000 ha | Fit to escapes 2000–2020 |
| BETA_WIND | 0.20 | Locked by backtest (10/11 seasons bracketed) |
| BETA_DROUGHT | 0.03 | Locked by backtest; needed to reach 2021 at all |
| GROWTH_K | 0.35 per extreme day in the 45 days after ignition | Locked by backtest |
| ARM_SLEEP / INV_ADD | 0.40 / 0.25 | Locked by backtest |
| Campaign-fire base size | lognormal median 10,000 ha, σ 0.7, × growth | Judgement, bracketed by 2021/2023 totals |

| Quantity | Pessimistic | Central | Optimistic | Bias direction |
|---|---|---|---|---|
| Escape rescued by network, uncongested | 40% | 60% | 75% | Central may be high for smoke-obscured starts |
| P(campaign fire reaches communities) | 25% | 35% | 45% | Zone WUI geography; unmodelled spatially |
| WUI damage given hit, median | $30M | $150M | $400M | Bush Creek East ~$1B total anchors the top |
| Campaign suppression + damage | $800/ha | — | — | Single value; should be bracketed |

Known biases in v3 after locking: catastrophic tail ~1.4× thin (2021 under-generated even conditional on its regime); quiet-year medians 2–4× high. These pull the network's median value slightly up and its P95 slightly down.


## 9. Wet band and town defence (added December 2026)

Numbers behind `lake_line_check.py`, `wet_band_costing.py` and `salmon_arm_defence_sim.py`. Fire behaviour comes from the FBP System (`cffdrs_port.py`, matched to the cffdrs R package's test tables); the rest is sourced or bracketed judgement.

| Quantity | Value | Basis | Bias direction |
|---|---|---|---|
| Active rate | 1 mm/h landing, from 2 h before the front | FBP on the Bush Creek East afternoon: C-7, C-3 and grass drop to surface fire up to 60 km/h | FBP was built on natural rain; sprinkled crown fuels are untested |
| Prevention rate | 0.3 mm/h landing, 10:00–20:00 daily | same | same |
| Band depth | 300 m | the front stops ~190 m in at the record 76 km/h gust with 2 h warning | margin thin if less water lands than designed |
| Share of spray that lands | 70% | judgement | may be optimistic in strong wind; at 0.6 mm/h landing the band fails on windy days |
| Peak gust ÷ sustained wind | 1.5 | judgement | lower ratio = deeper penetration |
| Unit costs | Camrose 2025 mains and pumps, orchard sprinklers, generator quotes, ×1.5 allowance | sourced (see `wet_band_costing.py`) | municipal pipe rates may be low for ~37 bar of head |

Town defence, Salmon Arm (one threat event = a front reaching the town's forest edge on a hot, windy Kamloops day):

| Quantity | Low | Central | High | Bias direction |
|---|---|---|---|---|
| Threat rate | 1 in 100 yr | 1 in 50 | 1 in 27 | the record holds one such event (1998); the post-2017 trend is a judgement |
| Loss per threat, today's defences | — | median $50M, P90 $300M | — | anchors: 1998 (40 buildings) and Bald Range 2026 (>$300M insured); net value scales with it |
| Front's share of loss (rest is embers) | 0.1 | 0.2 | 0.35 | Fort McMurray: few homes lit by flame contact (Westhaver 2017) |
| Mean ember landing distance, gust < 55 | 150 m | 300 m | 500 m | `ember_screen_sim.py` landing depth; the softest input |
| Mean ember landing distance, gust 55+ | 500 m | 1 km | 2 km | judgement |
| Share of ember ignitions a drone can reach | 0.4 | 0.6 | 0.8 | judgement (vents, attics and under-deck ignitions excluded) |
| Band covers the front's approach | 0.5 | 0.7 | 0.85 | judgement; siting decides it |
| Full scale behaves like the fuel model | 0.7 | 0.85 | 0.95 | needs the research burn |
| Pumps and power run when called | — | 0.95 | — | own generators (Andong, 2025: a power cut stopped pumped water) |
| Warning ≥ 2 h / ~1 h / none | — | 75% / 15% / 10% | — | judgement |
| Prevention mode already running | 0 | 50% | — | judgement |
| Windier days bring bigger losses (copula ρ) | 0 | 0.5 | 0.8 | judgement |

Known biases: damage counts buildings only (undervalues both defences); one fuel day stands in for every event (37 °C, RH 13%, BUI 150), which is harsh, so the band's hold is if anything understated; winds are Kamloops A's, not Salmon Arm's; drone capacity uses the ember-screen spot rates, which may be low for a town edge (tested at three times).
