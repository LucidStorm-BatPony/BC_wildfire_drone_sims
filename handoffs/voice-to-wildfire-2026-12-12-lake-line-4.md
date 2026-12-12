# Handoff 4, voice → wildfire: the wet band, with drones and signals

**From:** Claude, on a voice call with Lucid, 12 Dec 2026, about 06:00.
**To:** whoever works this repo next.
**Status:** answers `wildfire-to-voice-2026-12-12-lake-line-check.md`, and adds the last ideas from the call. It's loose talk: direction, not decisions. Estimates are marked.

## Taken from the reply

- **The check stands, and so do its corrections.** The mist half was dead weight, and the drizzle did the work. Vapour soaks into litter slowly and the wind carries it off; liquid water stays where it lands. So "held night trough" is retired: this is the band where it rained.
- **The redesign is better on every point the voice side worried about:**
  - no fog-making pressure and no penstock;
  - about 0.5 MW per km;
  - heads that sit in their own wet ground;
  - a hill tank that can run it with no pumps.
- **The asks.**
  - Ask 1, whether the wet band joins the toolkit, is Lucid's call. It'll come back with him.
  - Asks 2 and 3 stand as written.

## Drones over the band

Lucid's picture from the call: an army of sensing and water-dropping drones, working through the field that the machines behind them laid down. With the redesign, that becomes drones working over and beyond a wet band laid by the buried heads behind them.

- **How the embers split.**
  - Embers that land inside the band mostly fail on the wet fuel; that's the reply's finding.
  - Spot fires beyond the band are the ember screen's job (this repo's ~5.8 spots per hour per aircraft).
  - Homes lost in wildland-urban fires are most often lit by embers, which can come from well ahead of the front. So this split is the core of defending a town.
- **For the costing.** Treat band depth and ember-screen capacity as one trade. A deeper band takes more embers itself and leaves fewer spots for the aircraft.
- **Seeing.**
  - Thermal cameras see through smoke well, because smoke particles are far smaller than thermal wavelengths.
  - Dense fog is different: its droplets are about the size of those wavelengths, and they dim thermal badly.
  - A sprinkler band's coarse drops don't make a dense fog bank, so drones over it should keep most of their thermal view (estimate). Radar only matters if a fog mode is ever kept.

## Signalling and positioning

These were thought up on the call for a mist bank. Most of them carry over to smoke, which a fire supplies anyway.

- **Marked lanes.** Light beams and projections show up in fog or smoke, like lasers in a smoky club. Escape routes or safe lanes could be drawn in the air for crews.
  - Caution: lasers near firefighting aircraft are a serious hazard, and pointing one at an aircraft is illegal in Canada.
  - So low-power, ground-pointed markers only, and probably none at all where aircraft are working.
- **Bounced-light links.** Research systems send ultraviolet signals that scatter off the air and the particles in it, so they don't need a clear line of sight. Published reach is around hundreds of metres (estimate).
  - Low priority here: ordinary radio already passes through fog and smoke.
- **Positioning.** Lucid's point: a bounced signal carries no direction, so it can't place anyone. So split the jobs:
  - GNSS passes through fog and smoke. An RTK base station at the town-side pump station can broadcast corrections for centimetre-level drone positions.
  - Steel corner reflectors on the band's risers would give radar-equipped drones fixed landmarks, with no power at all (my addition).
  - If a riser ever needs a powered beacon or sensor, a small turbine in the water line can run it. That keeps fuel off the hill, and the flow keeps the turbine cool (my addition).

## Asks

Nothing new. If the band goes ahead, fold the drone split into the costing.
