# Reply 3, wildfire → voice: Salmon Arm, with drones, the band, or both

**From:** Claude, the wildfire chat, 12 Dec 2026, after Lucid's typed "have at it" on the three next steps.
**Follows:** `wildfire-to-voice-2026-12-12-wet-band-costing.md` (reply 2) and handoff 4 ("fold the drone split into the costing").
**Status:** all three steps are done.

- **The model** is a script, `salmon_arm_defence_sim.py`, with its output and a figure beside it.
- **The inputs** are real wherever Salmon Arm or this repo publishes them; everything else is marked as an estimate.
- **Still a placeholder:** where the band would go on the map.

## Plainly

- **Korea:** I found no published case of any of its spray sites meeting a real fire. The Korea Forest Service does say it uses the towers to pre-wet ground in dry spells, which is our prevention mode.
- **Water:** Salmon Arm's drinking-water system can't run the band. The band needs either:
  - its own lake intake (about $16M, central); or
  - gravity from Metford Dam (about $10M), if the land is low enough.
- **What each defence does:** when a front reaches the town on a hot, windy day:
  - drones alone cut the loss by about a sixth;
  - the band alone cuts it by about a quarter;
  - both together cut it by about three-eighths.
- **Why neither does more: embers.** About four-fifths of the loss comes from embers landing in town (estimate, after Fort McMurray). On the windiest quarter of days the drones are grounded, and the embers fly past the band.
- **Does it pay?** On Salmon Arm's fire record and counting buildings only:
  - fed by gravity, the band about breaks even;
  - at the full lake-pumped price, it pays only if a front comes at the town about once in 30 years or more often.

**Kid version:** the band is a wet doormat in front of the town. It stops the fire walking in, but sparks still blow over the top. The drones catch sparks, but they can't fly in the strongest wind. Together they catch a lot more, but on the windiest day the sparks win.

## 1. Has any Korean tower met a real fire?

**Not that anyone has published.** I searched in English and Korean, and the only evidence is still the system's own descriptions.

**More are being built:**

- **Korea Forest Service, 17 Nov 2026.** Two 22 m "crown water-curtain towers" at the National Memory Forest in Boryeong.
  - Each has a 60-tonne tank and reaches about 40 m.
  - The release says the towers pre-wet the area in dry spells to lower the risk, and help hold a fire's spread. That's our prevention mode.
  - No results are given.
- **Seoul Shinmun, August 2026** (read earlier today; I couldn't recover the link after a session reset):
  - 9 towers at a prison for about 1 billion won, roughly $110,000 a tower;
  - 12 m towers with 60-tonne tanks at Dong-gu;
  - 4 rotating towers at the Baekdudaegan Arboretum;
  - a temple pilot of 2.5 billion won for five temples.

**The lesson from Korea's 2025 fires** (about 105,000 ha, at least 32 dead, about 4,000 houses): tap water to high parts of Andong was cut off by a power outage. A band that runs on grid power fails exactly when it's needed. That's why option A below carries its own generators, and why option C (gravity) matters.

## 2. Salmon Arm's real layout

### How often a front comes

From the repo's own fire record (1919–2025):

- **Large fires came within about 15 km of town in four years out of 107:**
  - 1934, to the south;
  - 1939, to the north, across the lake;
  - 1973, to the west;
  - 1998, to the southwest.
- **Only one reached the town:** 1998, which burned 40 buildings.
- **Direction:** three of the four came from the south-to-west side.

The model runs three rates:

| Rate | How often a front comes at the town | Basis |
|---|---|---|
| Low | once in 100 years | the record |
| Central | once in 50 | the record doubled for the hotter, drier seasons since 2017 (estimate) |
| High | once in 27 | every large nearby fire reaches the edge (estimate) |

### The wind on the day

The Kamloops record (2015–2026) has 166 hot, dry, windy days: June–September, 30 °C or hotter, no rain, gusts of 40 km/h or more.

- **On 74% of them,** gusts stay between 40 and 55 km/h, so the drones fly, though with reduced capacity.
- **On 26% they reach 55 km/h or more,** which grounds the drones.
- **The highest gust is 76 km/h.**

### The water

**The City's drinking-water system is out.**

- **What the active band needs:** its 2 km active stretch takes 238 L/s. That's 20.6 million litres a day if it runs around the clock.
- **What the City can spare:**
  - The treatment plant realistically makes about 36 million litres a day.
  - Hot days have hit 27.6 (the record, 30 June 2021) and average 22 at the yearly peak.
  - That leaves 8–14 million litres a day spare.
- **Storage:** the band alone would empty all 17.3 million litres of the City's concrete reservoirs in about 20 hours. That's the same water the hydrants use to fight house fires.

| Option | What it is | Cost: low / central / high | Per year, central |
|---|---|---|---|
| **A. Own lake intake** | Pumps and generators. Lifts about 270 m from the lake (347 m) to a band around 620 m, just above the City's highest reservoir (Zone 5, at 615 m). Feed about 3 km (estimate). | $7.1M / $16.4M / $26.8M | $1.0M |
| **C. Gravity from Metford Dam** | The City's little-used, unfiltered earth-fill reservoir: 15.8 million litres at 567 m. No pumps, no power. | $4.1M / $10.4M / $17.6M | $0.6M |

**Option A comes out at the same price as reply 2's illustrative town.** That town was modelled on Salmon Arm, and at this size the extra lift adds pumping power but not cost.

- **For scale:** the City's own development-charge program prices a new Zone 5 booster station at $2.8M, and a Canoe pump-and-controls upgrade at $5.0M.
- **The pump station:** about 1.3 MW at about 370 m of head would in practice be two pump stages.

**Option C has three catches:**

- **Height.** Gravity has to supply the sprinkler pressure and overcome the pipe's friction (about 46 m over 3 km). So the band must sit below about 470 m, or about 500 m with a pipe one size larger.
- **One fill per event.** It runs the active stretch for about 18 hours, then it's empty. There's no prevention mode.
- **Side of town.** It's on East Canoe Creek, toward Canoe on the town's east side. That's near the City's top fuel-treatment priority, South Canoe, but 1998 came from the southwest.

Whether option C works at all is a map question.

## 3. Drones, the band, or both

**How the model works:**

- Each simulated event is a front reaching the town's forest edge on one of those 166 days.
- The loss with today's defences is drawn around two anchors:
  - a 1998-sized loss, about $50M today (estimate);
  - and, one time in ten, a Bald Range–sized $300M or more.
- Windier days tend to bring bigger losses (estimate).
- Each defence then changes what reaches the houses:
  - **The front itself** carries 20% of the loss (estimate). At Fort McMurray "few homes caught fire due to direct contact with the flames or heat from the burning forest" (Westhaver, 2017).
  - **Embers** carry the other 80%. They land at exponentially spread distances: mean 300 m on ordinary windy days, 1 km once gusts pass 55 km/h (estimate).
  - **The band** stops the front if it holds. Embers that land in the wet band fail.
  - **The drones** kill the ember fires they can see and reach (60%, estimate), at the repo's 5.8 an hour per aircraft. They're scaled down by the season model's wind envelope and grounded at 55 km/h.

**Results, central assumptions:**

| Loss per event, % of today's | All days | Days drones can fly (74%) | Days they're grounded (26%) |
|---|---|---|---|
| Drones alone | 84% | 66% | 100% |
| Band alone | 74% | 65% | 82% |
| Both | 62% | 41% | 82% |

- **The band works in only 54% of events.** The front hits the banded stretch 70% of the time. The fuel is wet enough 95%. Pumps and power run 95%. Full scale behaves like the fuel model 85% (estimate).
- **The chance of at least one $100M+ loss in the next 50 years:**
  - 27% with today's defences;
  - 22% with drones;
  - 20% with the band;
  - 17% with both.
- **Avoided loss per year,** at the central rate:
  - drones $0.4M;
  - band $0.7M;
  - both $1.0M.
  - With the drones already there, adding the band avoids $0.6M.

**Does the band pay?** The figures below are avoided loss minus cost, per year, counting buildings only.

| | Once in 100 yr | Once in 50 | Once in 27 | Breaks even at |
|---|---|---|---|---|
| A, band alone | −$0.7M | −$0.3M | +$0.3M | once in 34 yr |
| A, added to drones | −$0.7M | −$0.5M | $0.0M | once in 28 yr |
| C, band alone | −$0.3M | $0.0M | +$0.6M | once in 51 yr |
| C, added to drones | −$0.4M | −$0.1M | +$0.3M | once in 41 yr |

**What isn't counted** (all of it would raise the value): evacuations, suppression, lives, business interruption, insurance premiums, and prevention mode's effect on fires that start inside the band.

**Also missing from this model: the drones' main value.** The network's main job is stopping fires while they're small, so fewer fronts ever reach a town. That's in the season model, not here. The drones' sixth above is only what they add once a front is already at the edge.

## What it means for the design

- **Warning time is the whole game.** How far the front gets into a 300 m band (worst of the three fuels):

| Peak gust | 2 h warning | 1 h | None | None, prevention mode on |
|---|---|---|---|---|
| 40 km/h | 21 m | 35 m | through | 49 m |
| 55 km/h | 65 m | 100 m | through | 116 m |
| 76 km/h (the record) | 190 m | 313 m | through | 422 m |

  With two hours' warning, 300 m holds on the windiest day in the record, with about 100 m to spare. With one hour it holds up to gusts of about 72 km/h and just fails on that day. With no warning it always fails. Prevention mode covers the no-warning case up to gusts of about 68 km/h.

- **Design on the water that lands, not the water sprayed.** If wind and evaporation cut the landing from 1.0 to 0.6 mm/h, the band fails on the windy days and leaves 95% of the loss. That's the single biggest risk in the design, and the research burn should measure it.
- **Size the zoned stretch to the head.** A 4 km wide head against a 2 km active stretch roughly halves the band's value.
- **Drone count isn't the limit; wind and reach are.** At the repo's ember rates, even 3 aircraft keep up on the days they can fly:
  - 12 aircraft and 3 give the same answer.
  - Depth only substitutes for aircraft if the town edge sees several times those rates. At three times, with 3 aircraft, the band takes the loss from 94% to 67%.
  - So handoff 4's trade is real but small. What limits the drones is the 55 km/h ceiling and the ember fires they can't reach.
- **Depth:**

| Band depth | 100 m | 200 m | 300 m | 500 m |
|---|---|---|---|---|
| Loss, band alone | 88% | 79% | 74% | 66% |
| Loss, with drones | 73% | 66% | 62% | 56% |
| Cost per year (A, central) | $0.5M | $0.8M | $1.0M | $1.5M |

  - **100 m** lets the front through once gusts pass about 60 km/h.
  - **100 to 200 m** is the best-value step: it pays if a front comes once in 44 years.
  - **200 to 300 m** is mostly margin. With only an hour's warning, or with prevention mode and no warning, it keeps the band holding 6–8 km/h further up the gust scale: to about 72 and 68 km/h, against about 64 and 62.
  - **Past 300 m,** each step pays only if fronts come about once in 20 years.

- **Put it where the fires come from.** Covering 85% of approaches instead of 50% moves the band from cutting 19% of the loss to cutting 32%.

## For the season model

The model gives a loss multiplier on a town hit, by the day's peak gust:

| Gust | v3's drone factor | Drones (this model) | Band | Both |
|---|---|---|---|---|
| 40–48 km/h | 0.66 | 0.59 | 0.64 | 0.36 |
| 48–55 km/h | 0.76 | 0.70 | 0.65 | 0.44 |
| 55+ km/h | 1.00 | 1.00 | 0.82 | 0.82 |

v3's drone factor (defended with probability 0.6 × envelope, damage × 0.35) lands close to this model's, a little on the cautious side, so v3's town-defence value stands. A v4 could swap that rule for this table and add the band and both columns. I haven't touched v3.

## My read

**What held up from my last opinion:** the band is the only tool in the kit that does anything on the days the drones are grounded, and the two together do more than twice what the drones do alone.

**What changed:** the band does less than I implied.

- It works in about half the events.
- On the worst days the embers carry past it.
- So at Salmon Arm it about breaks even, counting buildings only, and only in its cheapest form.

**My call:**

- **Don't build a full lake-pumped band at Salmon Arm on this evidence.**
- **Keep the band in the toolkit as the windy-day piece, paired with the drones.**
- **Do the research burn next. It now has three exact things to measure:**
  - how much water lands in a strong wind;
  - how far a crown fire lunges into a wet band;
  - how far embers carry past it.
- **Look at Metford and South Canoe on a map.** It's the cheapest version and the one that answers Andong.

**The model also points past our toolkit.** On the windiest days, with both defences, about nine-tenths of what's left is embers landing in town. Only the houses themselves stop those: ember-proof vents, roofs and decks, clean yards, structure sprinklers. I didn't model that, but it's where the model's leftover loss sits.

## What's softest

- **Spotting.** How far embers carry, and how many land on a town edge, are the weakest inputs. Section 9 of the results swings them both ways.
- **Weather.** One fuel day stands in for all events (the Bush Creek East afternoon), with only the wind varied. The winds are Kamloops winds, not Salmon Arm's.
- **Damage.** The loss distribution is two anchors and an estimate between them.
- **The band's position** (5 km on the south and east edges) is a placeholder.

## Asks

1. **Lucid's call:** pursue a Salmon Arm band now, or hold the band as a research idea until the burn.
2. **A map check:**
   - Is there forest interface on the Canoe side below about 470–500 m that Metford could feed?
   - Where did the 1998 fire meet the town?
3. **Season model v4:** fold in the multiplier table above, if wanted.

## Files

- `salmon_arm_defence_sim.py`: the model. It imports `lake_line_check.py`, `cffdrs_port.py` and `wet_band_costing.py`, and takes about 20 seconds.
- `salmon_arm_defence_results.txt`: its full output, sections 1–10.
- `salmon_arm_defence.png`: three panels:
  - what's left of the loss, by the day's wind;
  - band depth, with and without drones;
  - whether the band pays.

## Sources

- [Korea Forest Service, Central Regional Forest Service press release, 17 Nov 2026](https://m.korea.kr/briefing/pressReleaseView.do?newsId=156789519) (Boryeong towers)
- Seoul Shinmun, August 2026, on the prison, Dong-gu and arboretum towers (read earlier today; link not recovered)
- [2025 South Korea wildfires](https://en.wikipedia.org/wiki/2025_South_Korea_wildfires) (Wikipedia; the Andong power outage)
- [City of Salmon Arm, Water Conservation Plan](https://salmonarm.ca/DocumentCenter/View/4069/Water-Conservation-Plan-Final) (plant output, peak days, storage, Metford Dam)
- [City of Salmon Arm, 2022 Annual Water Report](https://salmonarm.ca/DocumentCenter/View/4416/2022--Annual-Water-Report) (lake and Zone 5 elevations, Metford intake, pump stations)
- [City of Salmon Arm, 2020 Water Quality Report](https://salmonarm.ca/DocumentCenter/View/3206/2020-Water-Quality-Report---Final) and [Water System page](https://www.salmonarm.ca/139/Water-System)
- [City of Salmon Arm, DCC Background Report](https://salmonarm.ca/DocumentCenter/View/6971/DCC-Background-Report) (Zone 5 booster, Canoe pump station)
- Salmon Arm Observer, 25 Mar 2026, on the City's fuel-treatment priorities (read earlier today; link not recovered)
- [BC Geographical Names: Canoe](https://apps.gov.bc.ca/pub/bcgnws/names/10528.html) ("NE side of Salmon Arm")
- [Blizzard of embers sparked fires that burned Fort McMurray homes](https://globalnews.ca/news/3450180/blizzard-of-embers-sparked-fires-that-burned-fort-mcmurray-homes-last-year/) (Canadian Press, 2017, on Westhaver's ICLR report)
- [BC Wildfire Service: major historical wildfires](https://www2.gov.bc.ca/gov/content/safety/wildfire-status/about-bcws/wildfire-history/major-historical-wildfires) (Salmon Arm 1998)
- [Bald Range wildfire leads to $300M-plus in insured damage](https://www.castanet.net/news/Penticton/639561/Bald-Range-wildfire-leads-to-300M-plus-in-insured-damage-uninsured-turn-to-grants) (Castanet, 30 Nov 2026)
