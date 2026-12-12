# Handoff 3, voice → wildfire: the lake mist line, part 3 (prior art, prevention mode, hydro power, the utility pitch)

**From:** Claude, on a voice call with Lucid, 12 Dec 2026, about 05:40.
**To:** whoever works this repo next.
**Status:** adds to handoffs 1 and 2 (`voice-to-wildfire-2026-12-12-lake-mist-line.md` and `…-2.md`), both left as sent. It's loose talk again: direction, not decisions. Numbers are estimates unless a source is given.

## Plainly

- Other people have built smaller versions of this, so it isn't crazy, but nobody has shown burn data yet.
- Once built, the line would probably spend more time preventing fires than fighting them. A nervous town just turns it on and keeps its woods damp through the dangerous weeks.
- Running it for weeks on diesel is impossible, so it wants grid or hydro power. In BC that points at BC Hydro, which also has its own reasons to care.
- BC Hydro's reported fire repair bills are smaller than you'd guess, though. A pitch to them has to rest on more than repairs.

## 1. Has anyone done this?

**RainStream, by Wildfire Innovations Inc. (Canada).**

- What it is:
  - a 30.5 m telescoping tower on a trailer;
  - a rotary rain head misting 1,800–3,800 L/min (30–63 L/s);
  - coverage of 3.25–8 ha, depending on wind.
- How it runs: a diesel pump, up to 40 h per tank. Two people set it up in under 40 minutes.
- How it's used: placed upwind as a "wall of water". A permanent, remotely activated version is planned.
- Proof so far: the coverage I found reports no real-fire deployments and no independent tests. Treat its claims as unproven.
- Scale: our 5 m³/s is about 80 of these towers at full flow. Its coverage figures work out to roughly 4–5 mm/h of rain-equivalent on the area covered. That's the same order as handoff 1's drizzle estimate, which is a useful cross-check.

**Two IIASA papers.** I have titles only; the repository blocked automated reading. Read these first:

- "A water sprinkler system for establishing fire protection lines and protecting large areas"
- "Smart IoT Water Curtain System for Protecting Wildland-Urban Interface (WUI) Village from Forest Fires"

**What none of these is:** a lake-fed, pre-built line sized to treat the air flowing into a kilometre of front, at several tonnes a second. What's new here is the scale, the fixed infrastructure, and the air-treatment mechanism.

## 2. Prevention mode, probably the main use

Lucid's point: once a line exists, it'll likely be used more to prevent fires than to stop them. If a town fears a fire might come close, it turns the line on and mists its woods for days so they soak up water.

**Run through the whole danger window.** Fine dead fuels take up moisture within hours, but they dry back about as fast once the mist stops; they're the 1-hour timelag class. So a prevention run has to last as long as the danger does, not just a few days ahead of it.

**Long, early runs beat last-minute ones:**

- Days of steady wetting start to reach the duff, the layer the DMC tracks (about a 12-day timelag under standard conditions).
- Duff moisture feeds BUI, and so how hard a fire burns.
- Wetter surface fuels and duff mean a less intense surface fire. That intensity is what lets a fire climb into the crowns.
- Live foliage changes slowly, so the gain is mostly in the dead fuels and the duff.

**It may not need full flow.** Holding fine fuels above a spread threshold on hot afternoons might take only a fraction of active-fire flow. That's worth its own check (section 5).

**Budget for two weeks at full flow (estimates):**

- water: about 6 million m³, roughly 2 cm off Shuswap Lake;
- energy: 10–13 GWh;
- on diesel, that's about 2.6–3.4 million litres, which is impossible as logistics;
- on the grid, very roughly $0.5–1M of electricity.

So prevention mode needs grid or hydro power. Diesel is only the backup for the active-fire case, when the grid often fails.

## 3. Hydro instead of diesel

Lucid asked whether Canada has a nuclear plant on a mountain lake. It doesn't: its operating plants (Bruce, Pickering, Darlington, Point Lepreau) sit on flat Great Lakes shores or the New Brunswick coast.

BC's answer is hydro: dams on reservoirs in forested mountains, with power on site.

- **Gravity does the pumping.** Where a reservoir sits above a town, the water comes down by gravity, gaining about 1 bar per 10 m of drop.
  - A 100 m head gives about 10 bar, enough for coarse heads with no pumps.
  - Fine fog at about 70 bar would still need boosters.
- **Revelstoke fits.** The town sits just downstream of Revelstoke Dam; it's the kind of place this suits.
- **The lost generation is small (estimate).** Taking 5 m³/s around a dam with Revelstoke's head costs about 6 MW, out of a plant of roughly 2,500 MW. Three days of that is about 430 MWh, or tens of thousands of dollars of power.
- **The objection.** Lucid's caution: it's a harder sell when a company is the one quoting losses than when governments and towns pay. The reply on the call: BC Hydro is a Crown corporation, so that company is the province, and the numbers are small.

## 4. The utility pitch

Lucid's read: the utility may be who to talk to first, since it has the incentive, the money and the power. The pitch has to work from the corporate view first, as "something they can bring to their bosses". The town's numbers go on top as extras.

**What BC Hydro has reported publicly:**

- **2024 season:** about $15M in response and repair costs, after losing 57 transmission structures and 53 distribution poles. This is the only dollar figure I found.
- **2023 season:** about 200 transmission structures and over 1,200 distribution poles replaced, and power restored to over 20,500 customers.
  - The Shuswap alone took about 430 poles, roughly 22–27 km of line and 4,000 customers, with more than 150 workers over several weeks.
- **2026 season:** 1,265 poles and 110 transformers replaced.
  - That includes about 150 poles from the Bradley Creek fire near Vernon and Spallumcheen.
  - The Big Bar complex damaged about 230 distribution poles and 200 transmission poles.
- **Vegetation management:** tripled to about $150M a year ($65.5M transmission, $89.5M distribution), not all of it for wildfire.
- **Evacuation credits:** customers evacuated for five days or more get an automatic bill credit.
- **Where the real numbers live:** in 2024 BC Hydro asked to rename its storm restoration account the "Routine Trouble and Storm Restoration Costs Regulatory Account", expanding its scope and breaking out storm restoration and evacuation relief costs. Its annual reports to the BCUC are public.

**My read (estimates):**

- **Repairs alone won't sell it.** A bad year's direct repair bill looks like tens of millions across the whole province, about the cost of one town's mist line.
- **Lost load is small next to that.** A burned town's lost load is real: a town of about 12,000 buys very roughly $10–15M of power a year. But losing 150 structures only dents that, and only for a while.
- **The corporate case would rest on:**
  - substations and transmission corridors near towns, since losing one blacks out a region;
  - liability: PG&E went bankrupt over fires its lines started, and a Crown corporation's exposure is different and worth checking;
  - evacuation credits and restoration costs, as tracked in that account.
- **Not every lake town is BC Hydro's:**
  - Summerland runs its own municipal electric utility;
  - much of the Okanagan is FortisBC, which is investor-owned and closer to the PG&E case;
  - the Shuswap is BC Hydro's.

## 5. What this adds to the checks

- **First check:** handoff 1's check stays first.
- **Prevention mode:** add one number. What flow does it take to hold fine fuel moisture above a spread threshold through a bad afternoon, compared with active-fire flow? That sets the cost of the main use.
- **For the pitch:**
  - pull that regulatory account's figures by year;
  - list the BC Hydro and FortisBC substations and transmission corridors within reach of each candidate lake town.

Nothing else is asked.

## Sources

- [RainStream tower](https://newatlas.com/good-thinking/rainstream-tower-forest-fire-sprinkler) (New Atlas)
- ["Rainstream" sprinkler system aims to help fight and prevent wildfires](https://edmonton.ctvnews.ca/rainstream-sprinkler-system-aims-to-help-fight-and-prevent-wildfires-1.7102672) (CTV Edmonton)
- [A water sprinkler system for establishing fire protection lines and protecting large areas](https://pure.iiasa.ac.at/20548) (IIASA; not read)
- [Smart IoT Water Curtain System for Protecting WUI Village from Forest Fires](https://pure.iiasa.ac.at/20998) (IIASA; not read)
- [BC Hydro: 2025 wildfire season](https://www.bchydro.com/news/press_centre/news_releases/2025/wildfire-season.html) (2023 and 2024 damage, the $15M figure)
- [BC Hydro: 2023 Shuswap restoration](https://www.bchydro.com/news/press_centre/news_releases/2023/shuswap-restoration.html)
- [BC Hydro: Bradley Creek wildfire damage, Aug 2026](https://www.bchydro.com/news/press_centre/news_releases/2026/bc-hydro-s-preliminary-assessments-show-extensive-damage-as-a-re.html)
- [BC Hydro: Big Bar and Brunswick wildfire update, July 2026](https://www.bchydro.com/news/press_centre/news_releases/2026/wildfire-assessment-update.html) (damage, evacuation bill credit)
- [BC Hydro: "New reality" emergency season report, Nov 2026](https://www.bchydro.com/content/dam/BCHydro/customer-portal/documents/corporate/media/new-reality-emergency-season-year-round-2026nov.pdf) (2026 poles and transformers, vegetation spending)
- [BC Hydro F2024 annual report to the BCUC](https://mycariboonow.com/wp-content/uploads/2025/01/2024-08-30-bch-f24-annual-report-to-bcuc.pdf) (regulatory account rename and scope)
- [Summerland Review: Electrical utility remains under municipal control](https://www.summerlandreview.com/news/electrical-utility-remains-under-municipal-control/)
