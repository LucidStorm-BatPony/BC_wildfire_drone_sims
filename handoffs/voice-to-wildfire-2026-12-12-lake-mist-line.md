# Handoff, voice → wildfire: a lake-fed mist line to defend lake towns

**From:** Claude, on a voice call with Lucid, early morning 12 Dec 2026.
**To:** whoever works this repo next.
**Status:** loose talk on a call, written down so it isn't lost. It's direction, not decisions. Nothing here has been simulated. Every number is back-of-envelope and marked as an estimate.

## Plainly

When a big fire runs at a town, the air in front of it is hot and dry, and the dead grass and needles it has to cross are crisp. Fires slow down at night because the air gets cooler and damper, and those fine fuels soak some of it up. A lake town has a huge amount of water right next door.

The idea is to pump lake water up to misting stations on the hills between the town and the fire, and let the same wind that drives the fire carry damp, misty air into the strip of forest the fire has to burn through next. On that strip it's night all day.

## The idea

The line is fixed infrastructure on the fire-prone sides of a lake town, built before the fire season:

- buried pipe from the lake to a ring of hillside misting sites;
- pumps, mist guns and generators kept mobile and stored, then trucked in when a front threatens.

Running, the line puts several tonnes of water a second per kilometre into the air. Each part of that water does a different job:

- **Most of it evaporates** into the air flowing toward the town, making that air cooler and much more humid.
- **What doesn't evaporate** lands on the band as heavy drizzle.
- **Near the line, where the air is close to saturated,** it hangs as fog. The fog shades the fuel. Lucid's point here: many of these fires are sun-powered, and shaded fuel is less ready to burn.

Fine dead fuels take up moisture within about an hour. After an hour or two of running, the band the fire must cross is held as a night trough: the toolkit's night trough, made on purpose and kept on a fixed line.

It defends a line. It doesn't chase fires.

Lucid's stake in it, in his words on the call: a front advancing on a town is "very difficult to slow down... impossible to stop, and deflecting is a bit of a dream." He's been looking for something that could actually affect one. He'd like to propose this to lake towns and see whether they want it.

## How the call got here

1. **Energy from the fire front.** The call started from Lucid's wild idea: put electricity into a fire front and take more energy out. Thermodynamics allows it, since the fire is the energy source and the input is only a valve.
   - The real-world cousin is the MHD generator. But wildfire flames are too cool (around 1,000 °C, against the potassium-seeded gas well above 2,000 °C that MHD needs), weakly ionised and unconfined.
   - What survived is a reframe. Harvesting heat and suppressing fire are the same act, because a fire dies when heat is pulled out faster than it makes it.
2. **Water is still the best practical heat sink.** It takes up about 2.6 MJ/kg from 20 °C to steam, most of it in the boiling. The best endothermic minerals (aluminium and magnesium hydroxides) manage roughly 1–1.4 MJ/kg.
   - So the gain is in making each litre do its full job. Much of a bucket drop runs off or soaks ground without ever boiling in the flame.
3. **Mist.** That led to mist as a delivery method:
   - big ground mist cannons, like the Hungarian "Big Wind" (two MiG-21 jet engines on a T-34 tank chassis) that blasted water into Kuwait's burning oil wells in 1991;
   - a mister for helicopter buckets (parked below).
4. **Drift as a feature.** Mist's problem is that it drifts. Lucid turned that around:
   - Use drift on purpose, with big misting sites set up ahead of time.
   - Expect only a small fraction to reach the fire ("if one unit of water would put it out, make that one percent of the mist you make").
   - Run whichever sites are upwind as the wind shifts ("triangulate from three points").
   - It defends fixed lines, mainly town edges.

## Numbers (all estimates)

**Energy per cubic metre of water:**

| What | Estimate | Basis |
|---|---|---|
| Heat pulled from the air by evaporating it | ~2.45 GJ | latent heat at ambient temperature |
| Tearing it into 10–20 µm droplets, in theory | 20–45 kJ | surface energy, 6σ/d |
| Same, with real mist guns or high-pressure fog | ~3–7 MJ | guess from typical pressures and fan power |
| Lifting it 200 m | ~2 MJ | ρgh |

So the air pays for nearly all the cooling. Each joule of pumping buys hundreds of joules of cooling.

**Water per kilometre of line:**

Q ≈ U × H × L × Δρv / η, where:

- U is the wind speed into the line;
- H is the depth of air to treat;
- L is the line length;
- Δρv is the vapour added per cubic metre of air;
- η is the fraction that evaporates where it's useful.

At 30 °C and 20% RH, evaporating about 3 g/m³ cools the air about 6 °C (roughly 2 °C per g/m³) and raises RH by roughly 20–25 points. The cooling does part of the work.

With U = 5–10 m/s, H = 50–100 m, L = 1 km, Δρv = 3 g/m³ and η = 0.5, you get **about 1.5–6 t/s per km**. Call it several tonnes a second, a small river's worth.

What doesn't evaporate lands. At 3 t/s per km and η = 0.5, spread over a 500 m band, that's roughly 10 mm/h of drizzle, which is a strong direct wetting on its own.

**Power, for 5 m³/s:**

- Lifting it 200 m takes ≈ 10 MW ideal, about 13–15 MW real.
- Misting it takes 15–35 MW.
- That's roughly 25–50 MW in all, or on the order of 10–30 trailer generators in the 2 MW class.
- The line has to bring its own power, because the grid often fails in exactly these fires.

**Fuel** (my addition; it didn't come up on the call):

- 30–40 MW for three days is about 2,200–2,900 MWh, or roughly 0.5–0.8 million litres of diesel.
- That's on the order of ten tanker-truck loads, so fuel trucking is a real line item.

**Water budget:**

- 5 m³/s for three days is about 1.3 million m³.
- That takes about 4 mm off Shuswap Lake (~310 km²) or Okanagan Lake (~350 km²).
- It's far beyond what a town reservoir holds, and more than a small river may have in late summer.
- So this is a tool for lake towns.

**Scale check:**

- Evaporating 1.5–6 t/s pulls about 4–15 GW out of the incoming air per kilometre of line.
- A crown-fire front releases about 10–100 MW per metre, which is 10–100 GW per km.
- Those are the same order at the low end. Lucid's framing: the fire already makes its own weather (its own winds, drying, pyrocumulus), and this is weather against weather.
- It isn't an energy balance against the flames, though, because most of a fire's heat leaves in the plume. The lever is the moisture and temperature of the fuel and air ahead of the front.

## Where the line sits

- **Which side of the band the sites go on.** Wind carries the mist downwind, away from the sites. So the sites go on the fire's side of the band they protect, and the band between them and the town is what gets treated.
- **The fire reaches the sites first.** They have to survive being burned over: cleared non-combustible pads, buried feed lines, self-drenching heads. If they stop, the band dries back within about an hour.
- **Lead time.** Fine fuels need about an hour to take up moisture, so the line has to start one to two hours before the front arrives.
  - Bald Range ran about 15 km in a few hours, roughly 4–5 km/h. At that pace, the line starts when the fire is 5–10 km out.
  - Detection and the decision to start are part of the system.
- **Wind shifts.** Build a ring of sites around the exposed sides, and run whichever are upwind of the threatened band.
- **Salmon Arm as the worked example.** The lake is on the north side and the hills (Mount Ida) are to the south.
  - A fire coming off the hills has the lake downwind, so mist from the shore would blow out over the water.
  - So take the water from the lake, but pump it about 200 m up to sites on the fire-facing slopes.
- **Build ahead.** Pre-build the slow parts before the season: pipe, pads, valves, hydrants. Keep the pumps, guns and generators mobile and stored. Deployment then takes hours, not weeks.
- **Layering.** In hot, dry air, a 20 µm fog droplet lasts well under a second and a 100 µm drizzle drop several seconds (a rough d²-law estimate).
  - So upwind of saturation you get humidity, not shade.
  - Real fog, the kind that shades, forms only where the air is already near saturation: at and just inside the line.

**A design axis I'd add.** There's a spectrum between two ends, and the same water can be split between them. The first check should compare the two.

- **Treat the air:** fine mist from a few big sites. The wind carries the humidity far, but shade only comes where the air saturates.
- **Wet the fuel:** coarse spray from many smaller heads spread through the band, landing within tens of metres. It's like a scaled-up version of BC's structure-protection sprinkler lines.

## What the models do and don't capture

- **Humidity and cooling.** The FWI/FBP chain covers this: fine fuel moisture → ISI → spread rate.
  - Use the hourly FFMC. The daily FFMC is a 16-hour-timelag index for shaded litter.
- **Shade.** FFMC assumes shaded litter, so it misses sun-exposed fuels running well above air temperature in the afternoon, and with them the benefit of shading those fuels.
  - This needs a fuel-temperature method or an exposed-versus-shaded moisture method. As far as I recall, the US fine dead fuel moisture tables carry a shading correction. Open.
- **Direct wetting.** The drizzle that lands is roughly covered by FFMC's rain response.
- **Spotting.** The line doesn't stop embers flying over it.
  - Wet, humid fine fuels inside the band should lower spot ignition there.
  - Spots beyond the band still need the ember screen and structure sprinklers.
  - How wide the band must be against spotting distance is a real question.

## The first check (the number that decides it)

Run the hourly FFMC and FBP equations on a real bad day. `calib_weather.py` and the Kamloops station data are already in this repo. Bush Creek East, 17 Aug 2023 (60 km/h, 37 °C, 0 mm), is a good test day.

Ask: what do +20–30 RH points and −5–8 °C at the fuel bed, held for 1–3 hours, do to FFMC, ISI and rate of spread in C-7, C-3 and O-1? Do the same for the drizzle case, a few millimetres of rain-equivalent.

- If the spread rate halves, or the run drops from crown to surface fire in the band, the rest is worth costing.
- If it barely moves under a 60 km/h wind, it isn't.

That one number is also what a pitch to a lake town would lead with.

## Open questions

- **Air treatment.** On 20 Oct 2026 the toolkit review ruled out "air treatment" (the reasons are in that chat, not this repo). If this idea falls to the same reasons, say so. What's different here: it's fixed and pre-built, lake-fed and ground-based, and it's aimed at fuel moisture ahead of the front rather than at the flames.
- **Droplet size.** Compare fan guns, high-pressure fog and impact sprinklers, and weigh range against humidity against direct wetting.
- **Wind limit.** At what wind speed does it stop working?
- **Cost.** What does a kilometre of pre-built line cost, set against the WUI tail? In this repo's season model, WUI damage owns the P95 (~$199M).
- **Permissions.** Two to check:
  - lake withdrawal in an emergency;
  - the federal Weather Modification Information Act, which I believe requires notice of weather-modification activity.

  Lucid's answer to the weather-modification worry: the fire is already modifying the weather, and this offsets it.

## Parked side ideas from the same call

- **Helicopter-bucket mister.** A one-use, cartridge-driven pump at the bottom of a bucket.
  - How it works: it stays sealed until release, and the water itself starts it, with a water-activated cell as the trigger. It spins a turbine, like the cartridge starters once used on jet engines, and forces the load through misting nozzles.
  - Rough sizing: a few tonnes over about 10 s needs about 1 MW at about 30 bar. That might take 20–50 kg of hardware and propellant, about 1% of the load. It's worth it if mist even doubles what each litre does.
  - The catch: mist released at drop height drifts and evaporates before it reaches the fire, so it needs a low pass or coarser drops.
  - Best fit: heavy-lift tank helicopters like the Air-Crane.
  - It's kin to the October idea of a mist-charge knockdown timed with a bucket drop.
- **Ground mist cannon at skidder scale.** Big Wind's descendant, driven by a fan or turbine rather than ultrasonics, which only mist small flows. The design fight is droplets small enough to flash to steam in the front, riding an airstream strong enough to carry them there.
- **Fire-front energy harvest.** Parked, for the physics above. The keeper is the reframe: any harvester big enough to matter is also a suppressor.

## Why lake towns, why now: Summerland, August 2026

The Bald Range wildfire roared toward Okanagan Lake on 7 August 2026 and "sprinted the 15 kilometres to the lake in a few hours." It was one of the fastest-moving wildfires the province has seen.

- About 12,000 Summerland residents were ordered out; AP put the total evacuated at about 20,000.
- A preliminary tally counted 150 structures destroyed or lost: about 40 in Summerland, and more than 100 elsewhere in the regional district, where Faulder was "almost erased."

A lake town hit by a fast, wind-driven run is exactly the case this is for. It's also exactly why the pipe would have to be in the ground before the season, and the decision to start made early.

## Asks

1. Run the first check.
2. If it survives, decide whether it joins the toolkit (burn maze, ember screen, night trough) as the held night trough for lake towns, and cost a kilometre of it.

Nothing else is asked.

## Sources

- [Officials confirm wildfire damaged 150 structures in and around Summerland, B.C.](https://www.cp24.com/news/canada/2026/08/18/officials-confirm-wildfire-damaged-150-structures-in-and-around-summerland-bc/) (CP24 / The Canadian Press, 18 Aug 2026)
- [Bald Range wildfire damages or destroys 150 structures](https://www.castanet.net/news/Summerland/628244/More-evacuees-can-return-to-Summerland-as-long-road-to-recovery-awaits-many) (Castanet)
- [Wildfire in British Columbia harmed 150 structures and forced 20,000 to evacuate](https://abcnews.com/International/wireStory/wildfire-british-columbia-harmed-150-structures-forced-20000-135749603) (AP via ABC News)
- [Fire Weather Index (FWI) System](https://nwcg.gov/publications/pms437/cffdrs/fire-weather-index-fwi-system) (NWCG): FFMC as a 16-hour-timelag index for shaded litter, and the hourly FFMC
