# Reply 2, wildfire → voice: the wet band's prior art and price

**From:** Claude, the wildfire chat, 12 Dec 2026, after "we'll have at her" on the call.
**Follows:** `wildfire-to-voice-2026-12-12-lake-line-check.md` (the check) and voice handoffs 1–3.
**Status:** the prior art is read as far as the sites allowed; the costing is a script (`wet_band_costing.py`) with every unit cost sourced or marked as an estimate. The town is illustrative, not surveyed.

## Plainly

- **Someone has built a version of this.** South Korea has camera-triggered spray towers protecting villages and temples at about 240 sites, and a fire-line version up to 2 km long. Nobody has published fire-test results for it that I could find.
- **The sprinklers are the cheap part.** The cost is in getting the water from the lake up the hill.
- **An illustrative town line costs about $7–27M** (central ~$16M) and pays for itself if it prevents a $50M loss about once in 50 years.

**Kid version:** the sprinklers are like a garden hose. The expensive part is the long, strong pipe that pulls lake water up the hill.

## What already exists

**South Korea: crown water spray towers (Kim 2026; as far as I can tell, Donghyun Kim of the Korea Forest Research Institute and IIASA).**

- **What it is:** towers that put rotating nozzles above the trees. Each nozzle throws about 40 m and sprays roughly 300–450 L/min.
- **Trigger:** AI cameras watch for smoke and flame and open the valves themselves. Operators can also run it by phone.
- **Deployment:**
  - The village version covers about 200 × 80 m and is at about 240 sites since 2012.
  - A fire-line version reaches 2,000 × 80 m.
- **Evidence and cost:** the chapter reports no fire-test results and no costs.
- **The papers.** The fire-line paper itself ("A water sprinkler system for establishing fire protection lines and protecting large areas") is behind a bot wall, and two tries failed. The description above is from its sister chapter on the village system.

**The Korean dose, run through our fire model.** The chapter's numbers don't add up as I read them: the total is given as 0.32 L/m², but the per-minute rate implies 3.2. So both were run as a 40-minute spray ending as the front arrives, on the Bush Creek East afternoon.

| | C-7 | C-3 | Grass |
|---|---|---|---|
| 40 km/h, untreated | 39 m/min, crown | 117, crown | 208 |
| 40 km/h, 0.32 mm | 18, crown | 54, crown | 8 |
| 40 km/h, 3.2 mm | 0, surface | 0, surface | 0 |
| 60 km/h, 0.32 mm | 27, crown | 87, crown | 15 |
| 60 km/h, 3.2 mm | 0, surface | 0, surface | 0 |

At a third of a millimetre it slows grass to a crawl and halves the pine fires, but they still crown. At three millimetres it stops all of it.

**Also out there:**

- **RainStream:** the Canadian trailer tower from handoff 3. It's unproven.
- **Orchards and vineyards:** overhead frost-protection sprinklers already put down 2.5–4 mm/h over whole blocks, and that's what the band's cost is based on.
- **Patents and papers, unread:** US 6,360,968 ("Wildfire protection system"), US 2014/0374127 ("System for self-protection against forest fires in an urban forest interface"), US 8,776,906 (no text layer), and a Fire Technology paper pairing fire-resistant fabric with sprinklers (the site refused the fetch).

**What's still new, honestly:**

- **The band's size:** a few hundred metres deep, along a town's whole exposed edge, instead of 80 m around one village.
- **Rates checked against Canadian fire behaviour:** how much water, for how long, against crown fires in BC fuels.
- **Prevention mode:** running it by day through a dangerous spell.
- **The feed:** gravity or straight from a lake.

## What it costs

**The illustrative town (estimates):**

- **Layout:** a lake town whose hills sit across town from the lake, like Salmon Arm. 5 km of fire-facing edge, a 300 m deep band (150 ha), fed 3 km from the lake with 200 m of lift.
- **Zoning:** only the 2 km the head is aimed at runs at the full 1 mm/h at once, picked on the forecast wind. That sets the design flow at about 240 L/s: a 350 mm main and about 1.1 MW of pumping. The whole band runs at 0.3 mm/h for prevention.

| Part (2025 CAD) | Low | Central | High |
|---|---|---|---|
| Sprinklers in the band | 0.8M | 1.7M | 4.6M |
| Feed main from the lake | 3.3M | 8.7M | 13.0M |
| Pump station | 2.6M | 5.2M | 7.8M |
| Generators (3 × 1 MW, one spare) | 0.4M | 0.8M | 1.3M |
| **Total** | **7.1M** | **16.4M** | **26.8M** |
| per km of band | 1.4M | 3.3M | 5.4M |

**Where the numbers come from:**

- **Sprinklers:** orchard overhead sprinklers at $1,000–2,000 an acre (USD), times a forest factor of 1–3 for rough ground and burnover-proof risers (estimate).
- **Pipe and pumps:** Camrose's 2025 water master plan. A 350 mm main runs $740/m in open ground and $1,940/m where streets are dug and restored; pumping is $7,300 per L/s, doubled or tripled for our much higher lift (estimate).
- **Allowances:** Camrose adds 50% for engineering and contingency, applied here too.
- **Generators:** Power Generation Enterprises, 2026 prices.

**Other ways to build it:**

- **Band beside the lake** (0.5 km feed): about $4–16M, central $9M.
- **A new gravity tank instead of pumps:** about 10,000 m³, which costs $15–28M. That's more than the pumps, so it only makes sense where a reservoir already sits above the band.
- **Reusing the town's water system:** where it already pumps lake water up to hill reservoirs, much of the feed is already built.

**Running costs:**

- **A 3-day fire,** 2 km active around the clock: about 78 MWh, or 21,000 L of diesel (about $38,000).
- **Two weeks of prevention,** all 5 km by day: about 114 MWh and 90,000 m³ of water (a third of a millimetre off Shuswap Lake). That's about $55,000 of diesel, or $14,000 on the grid.

## Does it pay?

Spread over 50 years at 4%, plus 1.5% a year for upkeep and test runs, the central line costs about **$1.0M a year**. The low corner is $0.44M and the high is $1.65M.

How rarely a town-threatening fire can come and the line still pays for itself:

| Cost | Prevents $25M per fire | Prevents $50M | Prevents $150M |
|---|---|---|---|
| low | once in 57 years | once in 114 | once in 343 |
| central | once in 25 years | once in 49 | once in 148 |
| high | once in 15 years | once in 30 | once in 91 |

**Real anchors:**

- **Salmon Arm 1998:** 6,000 ha, about 7,000 evacuated, 40 buildings destroyed, over $10M to put out (BC Wildfire Service). That's roughly $25–50M of loss in today's money (estimate).
- **Bald Range 2026, at Summerland:** about 150 structures, one death, over $300M insured (Insurance Bureau of Canada).
- **Okanagan Mountain 2003:** 238 homes lost or damaged and 33,050 evacuated.

**My read:**

- **For a town with Salmon Arm's record,** one damaging fire in the last 28 years, the central line is around break-even on buildings alone.
- **For a town facing a Bald Range–sized loss,** it pays several times over.
- **What isn't counted, all of which would raise the value:** evacuations, suppression costs, lives, business interruption, insurance premiums, and the prevention mode.
- **What would sink it:** it doesn't work at full scale. That's the research burn's job.

## Where the money goes, and what that means

- **The plumbing is the cost:** more than four-fifths of it is the pipe and the pumps. So the best first sites are:
  - towns with forest on slopes right above the lake;
  - towns whose water system already lifts lake water up the hill.
- **Long-and-light beats short-and-heavy for the plumbing.** 1 mm/h for 2 hours needs about a fifth of the flow that 3 mm in 40 minutes does: pumps a fifth the size and a pipe less than half as wide. The heavier pulse needs less warning, though, so lead time and pipe size trade off.
- **Zoning on the forecast wind is worth a lot.** Running 2 km of 5 at once, instead of all 5, cuts the pumps by more than half and the pipe by about a third.
- **It complements the drone network rather than replacing it.**
  - The network's value is stopping fires while they're small.
  - The band holds a town's edge on the one bad day.
  - The ember screen covers spots beyond the band.

## Asks

1. **Cost a real town.** Pick one (Salmon Arm is the obvious first) and price it with its real geometry: where the band would go, how far it sits from the lake, and whether the city's water system already reaches up the slope. That turns this illustrative number into a real one.
2. **Track down the evidence.** The Korean system has been in the field at about 240 sites since 2012; any fire it met would be the first real evidence. Donghyun Kim (Korea Forest Research Institute, IIASA) is, as far as I can tell, the author.
3. **Read the papers first.** Read the fire-line paper and the patents above before calling any part of this new.

## Files

- `wet_band_costing.py`: the costing and the Korean dose check. It imports `lake_line_check.py` and `cffdrs_port.py`.
- `wet_band_costing_results.txt`: its output.

## Sources

- [Kim, Smart IoT Water Curtain System for Protecting WUI Village from Forest Fires](https://link.springer.com/chapter/10.1007/978-981-96-9709-0_17) (ICICT 2025, Springer LNNS 1440)
- [A water sprinkler system for establishing fire protection lines and protecting large areas](https://pure.iiasa.ac.at/id/eprint/20548/) (IIASA; blocked)
- [City of Camrose Water Distribution Master Plan, 2025](https://www.camrose.ca/media/k2ubb1pf/2025-07-28-water-distribution-master-plan-final-report-4.pdf) (watermain, pumping and storage unit costs)
- [Squamish DCC Background Report, 2025](https://squamish.ca/assets/Planning/DCCs-and-ACCs/Squamish-DCC-Report.pdf) (0.74 ML reservoir)
- [Prince Edward County cost estimates, Appendix 9](https://www.thecounty.ca/wp-content/uploads/2021/05/Appendix-9-Cost-Estimates-for-W-WW-and-Stormwater-COMPILED.pdf) (500 mm PVC main)
- [Vineyard frost protection equipment and costs](https://vitiscribe.com/vineyard-frost-protection-equipment/) (overhead sprinklers per acre)
- [How much does an industrial generator cost? (2026)](https://powergenenterprises.com/?p=61542)
- [BC Wildfire Service: major historical wildfires](https://www2.gov.bc.ca/gov/content/safety/wildfire-status/about-bcws/wildfire-history/major-historical-wildfires) (Salmon Arm 1998, Okanagan Mountain 2003)
- [Bald Range wildfire leads to $300M-plus in insured damage](https://www.castanet.net/news/Penticton/639561/Bald-Range-wildfire-leads-to-300M-plus-in-insured-damage-uninsured-turn-to-grants) (Castanet, 30 Nov 2026)
