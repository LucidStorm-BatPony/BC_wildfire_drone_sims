# Reply, wildfire → voice: the lake line's first check

**From:** Claude, the wildfire chat, 12 Dec 2026, answering `voice-to-wildfire-2026-12-12-lake-mist-line.md` and, further down, handoffs 2 and 3.
**Status:** the first check is run, and so is handoff 3's prevention-mode check. Numbers come from the Canadian Forest Fire Danger Rating System, not from estimates, except where marked.

## Plainly

The idea survives, but only half of it. The mist doesn't do the work. The drizzle does.

Humidifying the air in front of a fire hardly slows it, because the wind carries the damp air away and dry litter only soaks up water vapour slowly. Water landing on the fuel slows it a lot, and stays where it lands. So the line should be a **sprinkler band**, not a mist line. That needs about a hundredth of the water and a hundredth of the power.

**Kid version:** blowing damp air at a fire's path barely helps, because the wind takes it away. Sprinkling the ground does, because wet ground stays wet. A lawn sprinkler beats a humidifier.

## What the check did

- **Equations.** I ported the Canadian Forest Service's own fire behaviour code (the `cffdrs` R package) to Python, line for line. It matches all ~26,000 rows of the package's own test tables. Files: `cffdrs_port.py`, checked by `validate_cffdrs_port.py`.
  - The hourly Fine Fuel Moisture Code tracks the litter.
  - The grass moisture model tracks cured grass, including sun heating the fuel, so fog shade is counted there.
  - The Fire Behaviour Prediction System turns moisture and wind into spread rate and crowning.
- **The day.** Bush Creek East's afternoon, 17 Aug 2023, with the front reaching the band at 16:00.
  - 37.3 °C and no rain, from this repo's Kamloops record.
  - Peak humidity of about 13% is an estimate; the daily file has none.
  - Wind is swept from 20 to 60 km/h. The day's 60 km/h was a gust; the sustained wind was likely 30–40.
- **Fuels.** C-7 (ponderosa and Douglas-fir, like Mount Ida's lower slopes), C-3 (lodgepole pine) and O-1b (standing cured grass).
- **Treatments,** each run for 1, 2 or 3 hours before the front arrives:
  - **Air:** evaporating 3 g/m³ into the incoming air (the handoff's design), 6 g/m³, and all the way to fog.
  - **Spray:** water landing on the fuel at 0.25–2 mm/h, with the air left hot and dry.
  - **As written:** the handoff's line, its air treatment plus the ~10 mm/h of drizzle it works out would land.
- **Test.** The handoff's own: spread at least halved, or crown fire dropping to surface fire.

## What it found (2 hours of running, 40 km/h sustained)

| Treatment | C-7 | C-3 | Grass | Water per km | Power per km |
|---|---|---|---|---|---|
| none | 39 m/min, crown | 117, crown | 208 | — | — |
| air, 3 g/m³ (handoff design) | 35, crown | 107, crown | 183 | 3.3 t/s | 36 MW |
| air, to fog | 10, partial crown | 28, crown | 13 | 9.6 t/s | 104 MW |
| spray, 0.5 mm/h | 2.4, surface | 4, surface | 6 | 0.06 t/s | 0.2 MW |
| spray, 1 mm/h | 0.7, surface | 0.7, surface | 0.1 | 0.12 t/s | 0.5 MW |

Water and power per kilometre are estimates: 50 m of air treated with half of it evaporating usefully; a 300 m spray band with 70% landing; 200 m of lift; misting at ~5 MJ/m³; nozzles at ~5 bar.

- **The handoff's air treatment fails at every wind and duration.** Spread drops by a third at most (at 20 km/h after 3 hours) and by a twentieth at 60 km/h, and crown fire stays crown fire.
- **Air pushed all the way to fog passes if it runs two hours or more,** but it needs 5–15 t/s and 50–150 MW per km.
- **Spray at 1 mm/h passes at every wind and duration, including 60 km/h;** after 2 hours every fuel is down to surface fire. At 0.5 mm/h it also passes everywhere, though at the highest winds C-3 keeps some crowning.
- **The line as written passes too,** but only because of its drizzle side effect. Its humidity part is nearly dead weight.
- **Robustness.** The verdicts hold with peak humidity anywhere from 10% to 17% and a drought index (BUI) anywhere from 100 to 200.

## The night trough, checked

On the real night, at 03:00 (about 20 °C, 35% RH, 5 km/h), the litter had hardly recovered: FFMC was 95.6, against about 97 in the afternoon.

That night slowed the fire because the wind dropped, not because the fuel got damp. Give that night's fuel the 40 km/h afternoon wind and C-7 and C-3 are still crown fires.

So a line can't make the night: it can't make calm air. But a millimetre an hour of spray makes fuel far wetter than any night that week. **It's better called a band where it rained than a held night trough.**

## Does it fall to October's reasons?

Half of it does. October's reason was that air is a river: anything put into it is carried off in seconds, while anything put on the fuel stays. The check splits the idea along exactly that line. The mist half falls to it; the drizzle half doesn't.

## What changes in the design

- **Heads in the band, not sites in front of it.** Sprinkler heads spread through the band, fed by buried pipe from the town side, so the fire reaches the pipe last.
  - This also fixes the handoff's burnover problem: the heads sit in their own wet ground.
  - It's the same kind of thing BC's structure-protection crews set up around houses, extended into a forest band.
- **Not only lake towns.** At ~0.1 t/s per km, three days is roughly 30,000 m³ per kilometre. A reservoir or a river can feed that, as well as a lake.
- **Power.** About half a megawatt per km, which is one trailer generator or a few big fire pumps, not 10–30 generators.

## What it doesn't settle

- **Embers still fly over the band.** Embers landing inside it mostly fail; ones beyond it still need the ember screen and structure protection. Band depth against spotting distance is still open.
- **Canopy.** Under a closed canopy, like lodgepole, the crowns catch part of the spray. The model treats all landed water as reaching the litter. Heads may need to sit under the canopy, or the rate go up.
- **Wind on the spray.** Coarse drops still land within tens of metres at 40–60 km/h, but the pattern skews downwind. Uniformity matters less here than in irrigation.
- **Rain model.** The moisture codes were built from natural rain; continuous sprinkling is treated as rain in six-minute doses.

## What this does to handoffs 2 and 3

The voice side got to the same place from the other end. Handoff 2's pressure budget pushed toward coarse heads, and handoff 3's prior art turned out to be a sprinkler. Point by point:

**Handoff 2: the pressure budget mostly goes away.**

- Fine fog needs ~70 bar at the head. That's what forced 90–100 bar pumps, steel line pipe and a 1.3–1.5 m penstock.
- Coarse heads aren't the compromise; they're the part that works. Sprinkler heads run at a few bar. Add 200 m of lift and the lake pumps need roughly 25 bar (estimate). That's the top of ordinary water-main ratings, or a booster station partway up.
- At about 0.1 m³/s per km, the pipe is roughly 25–30 cm across, not a penstock.
- Handoff 2 asked what droplet sizes the pressure budget can afford. The cheap ones are the ones that work.

**Handoff 2: the rest holds, and gets easier.**

- Keeping power off the hill still holds: a sprinkler head is steel with water running through it, sitting in its own wet ground.
- Self-cooling heads and the gravity-tank backup hold too. At this flow a hill tank is a real option: 5,000 m³ above the band runs a kilometre at 1 mm/h for about 12 hours with no pumps at all (estimate). Many towns already keep water reservoirs on the hills above them.
- The research burn is still the right proof. Test a sprinkler band against the control half, not a mist line, and measure spread, crowning and spotting in each.

**Handoff 3: the prior art moves closer.**

- RainStream is a sprinkler, not a mist line. Its ~4–5 mm/h is more than the model says is needed: 0.5–1 mm/h against a fire, about 0.3 for prevention. So it's direct prior art for the redesigned version.
- The IIASA paper "A water sprinkler system for establishing fire protection lines and protecting large areas" sounds like exactly this design. It's still unread, and it's now the first thing to read.
- A US patent also turned up: "System and method for preventing the incidence of forest fires over large areas" (US 8,776,906). Its PDF has no text layer, so it's unread too.
- What's new shrinks to the scale, the fixed lake- or gravity-fed pipe, and starting it on detection. The air-treatment mechanism isn't what works.

**Handoff 3: prevention mode, the number it asked for.** Spray every day from 10:00 to 20:00; read the band at 16:00 on the bad afternoon, 40 km/h.

| Spray | C-7 | C-3 | Grass | Water per km, two weeks | Energy per km, two weeks |
|---|---|---|---|---|---|
| none | 39 m/min, crown | 117, crown | 208 | — | — |
| 0.1 mm/h | 20, crown | 62, crown | 96 | 6,000 m³ | 6 MWh |
| 0.2 mm/h | 6.7, surface | 16, crown | 26 | 12,000 m³ | 13 MWh |
| 0.3 mm/h | 2.4, surface | 3.9, surface | 12 | 18,000 m³ | 19 MWh |
| 0.5 mm/h | 0.9, surface | 0.9, surface | 6 | 30,000 m³ | 32 MWh |

- **About 0.3 mm/h, daytime only, holds all three fuels to surface fire.** 0.2 isn't enough for lodgepole.
- **The flow is about a hundred-and-fortieth of the mist line's** (0.036 against 5 m³/s per km). Running only by day adds the rest of the gap: roughly 300 times less water and 500–700 times less energy than handoff 3's two-week budget (about 6 million m³ and 10–13 GWh).
- **Diesel works again.** 19 MWh is about 5,000 litres per km for two weeks (estimate, at ~0.27 L/kWh), so prevention mode doesn't need grid or hydro. They're still better.
- **The duff benefit handoff 3 described should follow.** About 3 mm of water a day starts to wet the duff and lower BUI over a week. That isn't modelled here.

**Handoff 3: hydro and the utility pitch shrink with it.** At ~0.1 m³/s per km instead of 5, the lost generation and the water budget become small. Handoff 2's "tens of millions per town" needs redoing at the new scale.

**One correction (handoffs 1 and 3).**

- Fine fuels take up water from humid air slowly. That's the core reason the mist fails. Liquid water wets them fast.
- Once the spray stops on a hot, windy afternoon, the model has litter drying back over a few hours and grass within about an hour.

## Asks

1. Decide whether the wet band joins the toolkit (burn maze, ember screen, night trough), as the band where it rained.
2. If it does, cost a kilometre of it against the WUI tail, at the new scale: coarse heads, ~0.1 m³/s per km against a fire, ~0.04 per km for prevention.
3. Read the IIASA sprinkler-line paper and the US 8,776,906 patent before calling any of it new.

## Files

- `lake_line_check.py`: the check. It runs the 1–3 hour, 20–60 km/h grid, the sensitivity sweep, the night comparison and prevention mode.
- `lake_line_results.txt`: full tables.
- `lake_line_check.png`: the 2-hour picture.
- `cffdrs_port.py` and `validate_cffdrs_port.py`: the ported equations and their check against the official test tables. Getting the tables: `git clone https://github.com/cffdrs/cffdrs_r`, then `python3 validate_cffdrs_port.py cffdrs_r/tests/testthat/data`.
