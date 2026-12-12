# Handoff 2, voice → wildfire: the lake mist line, added later on the same call

**From:** Claude, on a voice call with Lucid, 12 Dec 2026, about 05:30.
**To:** whoever works this repo next.
**Status:** this adds to `voice-to-wildfire-2026-12-12-lake-mist-line.md`, which is left as sent. It's loose talk again: direction, not decisions. Numbers are estimates unless a source is given.

## Plainly

Keep everything that can burn or break down at the lake, on the town side, and send only water up the hill. A nozzle with water running through it stays cool, the way a pot with water in it doesn't burn on the stove. So the hillside part can be just buried pipe and steel heads that the fire passes over.

And before any town spends money on it, prove it on a research burn: half the plot with the mist and half without.

## 1. Nothing on the hill that can burn

- **Power stays at the lake.** Keep fuel, generators and pumps down at the lake, on the town side of the defended line, and send only pressurised water up the buried pipe.
- **Mist from pressure alone.** At the sites, use high-pressure fog nozzles. They make the mist from water pressure alone, so the hill has no power, fuel or moving parts. What the fire burns over is steel and pipe.
- **The diesel worry.** This answers the danger Lucid raised of a spark or backfire lighting a truckload of diesel.
  - Diesel's flash point sits above ordinary air temperatures (roughly 40–55 °C, depending on grade), so a stray spark won't light the liquid.
  - A front heating fuel tanks on the hill would light them, though. Down at the lake, out of the burn, that risk is gone.

## 2. The heads cool themselves

Lucid's realisation: "If this is just a nozzle in the ground that pumps water, well, you can protect it by pumping water."

- **Flowing water keeps the head cool.** As long as water runs through it, a nozzle stays near water temperature. It's the same principle as rocket engines that run their fuel through the nozzle walls.
- **Buried pipe barely notices.** Surface-fire heat reaches only a few centimetres into mineral soil (deeper under heavy fuel). A pipe at frost depth is far below that.
- **The one failure that matters is the flow stopping mid-burnover.** A dry head is the one that warps. So each line gets a gravity tank or a backup pump, and can't run dry while the front passes.

## 3. The catch this creates: the pressure budget (my addition)

**How much pressure.** Pressure-only fine fog needs high pressure at the head; high-pressure fog systems typically run around 70 bar. Add about 20 bar per 200 m of lift, plus pipe friction, and the pumps at the lake have to deliver roughly 90–100 bar.

**What that means for the pipe:**

- 90–100 bar is pipeline-class steel. Municipal plastic or ductile-iron water mains are typically rated for around 10–25 bar.
- The flow is big too. Carrying 5 m³/s (the first handoff's working figure) at a sensible 3–4 m/s needs a pipe about 1.3–1.5 m across, which is penstock scale.
- The hydraulic power at 5 m³/s and 100 bar is about 50 MW, the top of the first handoff's 25–50 MW range.

**Ways out:**

- coarser, lower-pressure heads, which give more direct wetting and less humidity (the "wet the fuel" end of the first handoff's design axis);
- more, smaller pipes;
- or accepting steel line pipe.

This trade belongs in the costing.

## 4. Sites that power themselves? Answered no

Lucid asked whether a site that's going to be burned over could harvest the fire's heat to protect itself and run more misting.

A burnover lasts only a minute or two at any one spot. Take a fire-facing Stirling engine with lake water as its cold side, at very roughly a couple of hundred kilowatts. It would only run for that minute or two: in principle enough to help the site defend itself, but nowhere near enough for days of misting.

With pressure-only heads (section 1), the sites need no power anyway.

## 5. The pipe has to last

Lucid's concern: for this to work, the pipe has to last a very long time.

- **Design life.** Buried water mains are designed for 50–100 years, and steel pipelines with cathodic protection last decades.
- **Light duty.** This line would sit drained most of the year below frost depth, and run a few days a decade. It should age gently. That's an estimate; check it for the high-pressure version.
- **Filling time.** A drained line has to be filled before use. A kilometre of 1.4 m pipe holds about 1,500 m³, which takes about 5 minutes at 5 m³/s, plus time for air release. It's small, but it's part of the lead time.

## 6. Scale and money

Lucid's read: doing this for most lakeside towns is a distributed megaproject, and a big ask of the Canadian government.

- **Cost per town.** My very rough guess is tens of millions of dollars: pipe, pumping and mobile power. That's unverified, and the pressure budget above pushes it up.
- **What it weighs against.** In this repo's season model, WUI damage is a pure tail term (P95 ~$199M per season in this zone). Summerland lost about 150 structures in a single run.
- **Funding correction.** On the call I named the federal Disaster Mitigation and Adaptation Fund.
  - It exists ($3.7B since 2018), but its application period is closed and it's fully allocated, with projects running to 2035.
  - The current federal community wildfire program is Resilient Communities through FireSmart, delivered by CIFFC. It funds fuel reduction near homes and infrastructure, municipal plans and training. Its scale is like the Canada–Quebec agreement: $22M over three years, shared.
  - A mist line needs infrastructure-scale money: a new or successor federal program, or provincial capital.

## 7. Prove it before any town pays

Lucid made two points:

- No town should put out millions without at least some sign that it'll work.
- Real proof by a real fire would mean building enough lines that the next town hit already has one.

So prove it on a research burn first:

1. **The order:** the model run from the first handoff, then an experimental burn, then the first town.
2. **Where the burn could happen.** Canada already lights crown fires on purpose for research.
   - The International Crown Fire Modelling Experiment ran from 1997 at what's now the Fort Providence Wildfire Experimental Site. That's about 50 km north of Fort Providence, NWT: roughly 300 ha, mostly 10 m jack pine.
   - Its team is led by NWT government staff, with partners from several provinces and over a dozen countries. Stocks et al. (2004) report the crown fire results, and its authors include Canadian Forest Service researchers.
   - The site's other name is the Canadian Boreal Community FireSmart Project, which suggests community-protection testing has been done there. It's worth finding out what was tested, and whether the site is still in use; its page is no longer updated.
3. **The test design.** Run a mist line across half of a burn plot and use the other half as the control, with the same ignition and the same weather. Measure spread rate, crown-to-surface transition and spotting in each half.
4. **Who to pitch.** The Canadian Forest Service and the NWT site's team, once the model run says it's worth lighting.

## 8. What changes for the first check

Add two things to the model run:

- what droplet sizes are realistic at heads the pressure budget can afford;
- the fill and lead time.

Nothing else new is asked.

## Sources

- [Fort Providence Wildfire Experimental Site](https://www.gov.nt.ca/ecc/en/services/wildfire-operations/fort-providence-wildfire-experimental-site) (Government of the Northwest Territories)
- [Stocks et al. 2004, Crown fire behaviour in a northern jack pine–black spruce forest](https://sites.ualberta.ca/~flanniga/publications/2004%20Stocks%20et%20al%20CJFR%20-%20Crown%20fire%20behaviour.pdf) (Canadian Journal of Forest Research)
- [Disaster Mitigation and Adaptation Fund](https://housing-infrastructure.canada.ca/dmaf-faac/index-eng.html) (Housing, Infrastructure and Communities Canada)
- [Canada and Quebec support community resilience to wildfires](https://www.canada.ca/en/natural-resources-canada/news/2026/08/canada-and-quebec-support-community-resilience-to-wildfires.html) (Natural Resources Canada, Aug 2026)
