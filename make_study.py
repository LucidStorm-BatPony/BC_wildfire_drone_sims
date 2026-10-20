from reportlab.lib.pagesizes import letter
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle,
                                PageBreak, KeepTogether)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT

OUT = "docs/Calibrated_Case_Shuswap_Drone_Network.pdf"
FIG = ""
ACCENT = colors.HexColor("#8a3b0c"); RULE = colors.HexColor("#b5541c"); GREY = colors.HexColor("#555555")
LIGHT = colors.HexColor("#f6ede4")

ss = getSampleStyleSheet()
body = ParagraphStyle("body", parent=ss["Normal"], fontName="Times-Roman", fontSize=10.4, leading=13.9,
                      alignment=TA_JUSTIFY, spaceAfter=6)
lead = ParagraphStyle("lead", parent=body, fontSize=11.5, leading=15.5, fontName="Times-Roman")
h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold", fontSize=15, leading=18,
                    textColor=ACCENT, spaceBefore=16, spaceAfter=6, keepWithNext=1)
h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=11.5, leading=14,
                    textColor=colors.black, spaceBefore=10, spaceAfter=4, keepWithNext=1)
title = ParagraphStyle("title", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=22, leading=26,
                       alignment=TA_LEFT, textColor=ACCENT, spaceAfter=4)
subtitle = ParagraphStyle("subtitle", parent=body, fontName="Helvetica", fontSize=12, leading=15,
                          textColor=GREY, spaceAfter=10)
meta = ParagraphStyle("meta", parent=body, fontName="Helvetica", fontSize=9, leading=12, textColor=GREY,
                      alignment=TA_LEFT, spaceAfter=2)
caption = ParagraphStyle("caption", parent=body, fontName="Helvetica-Oblique", fontSize=8.5, leading=11,
                         textColor=GREY, alignment=TA_LEFT, spaceBefore=3, spaceAfter=10)
box = ParagraphStyle("box", parent=body, fontName="Times-Roman", fontSize=10.5, leading=14, alignment=TA_LEFT,
                     backColor=LIGHT, borderPadding=(8, 10, 8, 10), spaceBefore=6, spaceAfter=12)
bul = ParagraphStyle("bul", parent=body, leftIndent=14, bulletIndent=2, spaceAfter=4, alignment=TA_LEFT)
cell = ParagraphStyle("cell", parent=body, fontName="Helvetica", fontSize=8.5, leading=10.5, alignment=TA_LEFT, spaceAfter=0)
cellb = ParagraphStyle("cellb", parent=cell, fontName="Helvetica-Bold")

def P(t, s=body): return Paragraph(t, s)
def B(t): return Paragraph(t, bul, bulletText="\u2022")
def fig(name, w, cap):
    im = Image(FIG + name); r = im.imageHeight / im.imageWidth
    im.drawWidth = w; im.drawHeight = w * r
    return KeepTogether([im, P(cap, caption)])
def tbl(rows, widths, header=True):
    data = [[Paragraph(c, cellb if (header and i == 0) else cell) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, 0), 0.8, RULE),
          ("LINEBELOW", (0, -1), (-1, -1), 0.5, RULE), ("TOPPADDING", (0, 0), (-1, -1), 3),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 3), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT])]
    t.setStyle(TableStyle(st)); return KeepTogether([t])

def footer(canvas, doc):
    canvas.saveState(); canvas.setFont("Helvetica", 7.5); canvas.setFillColor(GREY)
    canvas.drawString(0.9 * inch, 0.55 * inch, "B. Watson - A Calibrated Case for a Heavy-Lift Drone Network in the Shuswap - September 2026")
    canvas.drawRightString(letter[0] - 0.9 * inch, 0.55 * inch, f"{doc.page}")
    canvas.restoreState()

S = []
# ------------------------------------------------------------------ title block
S += [P("A Calibrated Case for a Heavy-Lift Drone Network in the Shuswap", title),
      P("The economics and tactics of night-capable heavy-lift firefighting drones on one BC Interior zone, "
        "tested against fifty years of provincial fire data", subtitle),
      P("Ben Watson (Lucid) &nbsp;|&nbsp; independent researcher, Salmon Arm, BC &nbsp;|&nbsp; ben.watson.research@proton.me", meta),
      P("September 2026 &nbsp;|&nbsp; Model, code and data: github.com/LucidStorm-BatPony/BC_wildfire_drone_sims (MIT)", meta),
      Spacer(1, 10)]
S += [P("<b>Summary.</b> This study asks what a network of heavy-lift, night- and smoke-capable firefighting drones "
        "(350-400 kg payload, the Thunder Wasp / Fire Wasp class) would cost and return across a fire season on the "
        "Shuswap/Thompson zone, from Adams Lake to Kelowna. It began as a synthetic-season model that claimed a four-fold "
        "return. It was then calibrated against 32,621 recorded fires (1950-2025), twelve years of daily station weather, "
        "and eleven real seasons replayed day by day. The calibrated answer is smaller and far more useful: <b>about 1.6 times "
        "at the median, nine times in campaign years, and the sign of the result is decided by three numbers this model does "
        "not own</b> - the real capital and operating cost of the aircraft, and the value the province places on a prescribed-fire "
        "hectare. Two further findings survived calibration and got stronger. The prescribed-burn program is not an add-on; it is "
        "what keeps the network profitable in ordinary years. And the cheap detection layer - a $200 chemical sensor and a tier of "
        "small scouts - is worth almost nothing in a normal season and roughly $31M in the worst one. The model, its failures, and "
        "the data are public.", lead)]

# ------------------------------------------------------------------ 1
S += [P("1. The answer first", h1),
      P("On eleven real seasons (2015-2025), replayed with each year's actual ignitions and each day's actual Kamloops A weather, "
        "a twelve-base, four-aircraft network with full doctrine returns a median of <b>+$17M per season against roughly $30M "
        "to run</b>. In a given year it loses money about 14% of the time; its worst decile averages -$9M. In the campaign "
        "years - 2021 and 2023 - it returns on the order of nine times its cost. Figure 1 shows the whole distribution."),
      fig("v3_economics.png", 5.25 * inch,
          "Figure 1. Net value per season versus conventional response, five configurations and two bracket corners. "
          "Bars span the 5th to 95th percentile across 440 paired simulated seasons; dots are medians."),
      P("Three things in that figure matter more than the headline number."),
      B("<b>The burn program is load-bearing.</b> Remove it and the network loses $15M a season with a two-in-three chance of "
        "a losing year. Suppression sizes the aircraft; the shoulder-season prescribed-fire program sizes the bases."),
      B("<b>The detection stack is insurance, not income.</b> With and without it the median differs by $2M. In the worst decile "
        "the difference is $31M (-$9M against -$40M). It is the cheapest catastrophe insurance in the system."),
      B("<b>Depth beyond four aircraft per base does not pay.</b> Twelve bases of six aircraft is dominated in every bracket. "
        "Nine bases of four is within a million of twelve of four; the extra bases buy burn hectares, not suppression."),
      P("<b>And the sign flips between brackets.</b> Under pessimistic assumptions - aircraft at $2.7M, operating cost at "
        "$400K per aircraft-year, prescribed fire valued at $1,000 per hectare - the network loses $30M a season, four years in five. "
        "Under optimistic ones it clears $90M with no losing years. The central case sits between. This is not a weakness of the "
        "analysis; it is its most actionable result. The deciding unknowns are the vendor's real capital and operating numbers, and the "
        "province's valuation of a treated hectare. Anyone holding those numbers can turn this model into a yes or a no in an afternoon.", box)]

# ------------------------------------------------------------------ 2
S += [P("2. How the zone burns", h1),
      P("The reason the calibrated answer differs so much from the synthetic one is that the zone does not burn the way a "
        "textbook season model assumes. Four facts from the record reshaped the model."),
      P("Escape rates are low and regime-driven", h2),
      P("Province-wide framing suggests roughly a fifth of fires escape initial attack. In this zone the modern rate is "
        "<b>4-8% in a typical year</b>, ranging from 0.4% (2016) to 15.6% (2021). A two-covariate fit - lightning fraction and the "
        "number of days over 32 degrees C - predicts ordinary years to within a few points under leave-one-out validation. It cannot predict "
        "2018 or 2021 at all: held out, each is missed by eight to ten points, because nothing in the other years teaches the "
        "model that regime. The catastrophic seasons are a separate regime, not the tail of a smooth curve. The model now treats "
        "them that way, with a roughly two-in-eleven chance per season of entering it. One further finding deserves its own line: "
        "the zone's decade-average escape rate fell from 7% in the 1950s to 2.4% in the 2000s and has <b>climbed back to 7.8% in "
        "the 2020s</b>. Initial-attack performance has regressed to mid-century levels despite modern airtankers."),
      P("Fire sizes have an infinite-mean tail, and campaign fires are their own class", h2),
      P("Escaped fires in the zone have a median size of 25 hectares and a 90th percentile of 459. The tail is heavier than "
        "lognormal: a Hill estimate gives a tail exponent below one, meaning the distribution has no finite mean. No draw from "
        "that distribution reproduces the burned totals of 2021 (135,000 ha in the zone) or 2023 (87,000 ha). Campaign fires are "
        "not large routine escapes. They are generated by a different mechanism, and the model had to be rebuilt to contain one."),
      P("Wind days are common; the megafire is a coincidence", h2),
      P("The synthetic model assumed three dangerous wind days per season. The Kamloops A record shows <b>28 to 53 fire-season "
        "days per year gusting 50 km/h or more</b>. The Bush Creek East run of 17-18 August 2023 - 60 km/h gusts, 37.3 degrees C, no rain - "
        "was not even that year's windiest day; a June day gusting 76 km/h did nothing. What made 17 August fatal was the "
        "coincidence of moderate-plus wind with extreme heat, zero moisture, and a five-week-old holdover fire sitting armed in "
        "the fuel. The model now scores every real wind day on that coincidence, and the campaign-fire hazard is the product of the "
        "day's score and the inventory of armed fire on the landscape."),
      P("There is a third mechanism", h2),
      P("Even with the wind-coincidence channel, the model could not reach 2021 at any setting of its constants; pushing the "
        "wind constant up only produced campaign fires in 2022 and 2024 that never happened. The heat-dome fires - Sparks Lake, "
        "White Rock Lake - were not lit by a gust. They grew for six weeks in record-dry fuel under moderate wind. The model gained a "
        "<b>drought-persistence channel</b>: sustained extreme heat and dryness arm the inventory without a discrete wind event, and "
        "campaign fires grow in proportion to how many extreme days follow ignition. Three classes of fire now exist in the model: "
        "routine escapes, wind-coincidence campaigns (the 2023 class), and drought-persistence campaigns (the 2021 class)."),
      P("<b>Doctrine consequence.</b> Because you cannot know which of forty wind days is the loaded one, the armed inventory - "
        "active escapes plus undetected holdovers - has to be held at zero across all of them, not just the ones a forecast flags. "
        "The wind days are not rare. The vulnerability windows have to be.", box)]

# ------------------------------------------------------------------ 3
S += [P("3. What the network changes", h1),
      P("Heavy-lift drones lose to helicopters on cost per litre delivered and always will. They win on three things a "
        "helicopter cannot offer: they fly at night, they fly in smoke, and they can be pre-positioned in numbers close to the "
        "fuel. All three convert to the same currency - <b>response time</b> - and suppression cost is violently convex in fire size. "
        "A fire caught in its first hours is a one-drop problem; the same fire at dawn is a campaign."),
      P("Night and smoke", h2),
      P("Roughly 70% of the rescues in the staging simulation are night or smoke starts that conventional aviation reaches "
        "only at first light or when visibility clears. Night-vision-capable helicopter crews already exist in the province; what "
        "a drone network scales is that proven night doctrine into heavy smoke and rough geography, at a fleet size no crewed "
        "program could staff."),
      P("Scouts sense, Wasps shoot", h2),
      P("After a lightning barrage (the July 2026 siege produced about 100 starts in 24 hours with warnings to 150), the scarce asset "
        "is heavy-lift flight hours. A two-tier architecture - a dozen small infrared scouts at $20K each that verify strikes from a "
        "ranked list, and four heavy aircraft that fly only to confirmed coordinates - matches the kill count of an all-heavy chase "
        "(10.8 versus 11 ignitions) for <b>6 heavy-aircraft hours instead of 96</b>. The full scout tier costs under a third of one "
        "heavy aircraft. Mean kill age is about four hours, so the honest claim is 'killed in single-digit hours at known coordinates', "
        "not 'pre-smoke'. This is the same architecture BC Wildfire Service demonstrated with observation drones at Boston Bar."),
      P("Finding the sleepers", h2),
      P("Between a barrage and a wind day, the danger is the holdover: a lightning strike smoldering under duff for days or weeks. "
        "About 15% of lightning ignitions behave this way. Infrared alone finds roughly 15% of them per patrol night. A smoldering "
        "fire, however, is chemically loud - it emits carbon monoxide at two to three times the rate of flaming combustion, along "
        "with methoxyphenols from lignin pyrolysis, and both pool in nighttime drainage flow. A $200 pod carrying an electrochemical "
        "CO cell and a metal-oxide VOC sensor, gated so that both must fire together, lifts per-night detection to about 56% and "
        "cuts simulated wind-day megafire exposure from above 70% to low single digits (Figure 2). Rural woodstoves emit the same "
        "chemistry; because stoves are static and mapped, the pod alarms on novelty rather than concentration, and excluding all "
        "inhabited catchments outright still leaves exposure at 3-5%. A tier of sorbent-tube samplers, triggered on a fused alarm and "
        "analysed only when a claim is contested, would turn every detection into chain-of-custody evidence and every false alarm "
        "into calibration data."),
      fig("sniffer_exposure.png", 5.6 * inch,
          "Figure 2. Simulated probability that at least one undetected holdover is armed on the next wind day, by patrol sensor. "
          "The chemical coincidence gate is the largest single step in the system."),
      P("Defending a line is binary", h2),
      P("Against an ember shower, a picket of drones either holds a containment line or it does not: at extreme spotting intensity, "
        "sixteen aircraft on a five-kilometre line breach every time and twenty breach never. The capacity law is simple - each aircraft "
        "services about 5.8 spot fires per hour, limited almost entirely by the ten-minute water cycle - so a defended line needs roughly "
        "0.8 aircraft per kilometre in a moderate shower, 2.4 in a heavy one, and 4 in an extreme one, plus a third for margin. Water-source "
        "distance and detection latency are the two levers. There is no such thing as partially defending a line."),
      P("What does not work", h2),
      P("Steering a running fire with rotor wash does not work. With the wind restoring the head's track, deflection saturates; "
        "sixteen aircraft buy about 3.6 degrees and under two kilometres of lateral shift, and the aircraft count scales with the "
        "head's breadth. Two narrow tactics survive: shifting a fire off a community dead ahead (roughly one kilometre, which is "
        "sometimes enough), and choosing the branch at a terrain fork. Manipulating wind itself fails on momentum budgets by orders of "
        "magnitude. What survives from that line of inquiry is cheap: a network of $30 pressure and wind sensors giving 30 to 60 minutes of "
        "local frontal warning, and the enthalpy arithmetic - one 350 kg drop removes about 0.9 GJ of heat, more than a full flight of "
        "rotor work. Chemistry beats mechanics.")]

# ------------------------------------------------------------------ 4
S += [P("4. The burn program", h1),
      P("The same aircraft that hold a line in August can hold a burn boundary in April and October. In the model, a network of "
        "twelve bases treats about <b>12,500 hectares per season</b> of prescribed and cultural fire in the shoulder seasons, with the "
        "aircraft acting as a perimeter guarantee that roughly doubles the number of burnable days and holds escapes below one percent. "
        "Valued at the central $2,500 per hectare - triangulated from Stanford, US Forest Service, California and Queensland cost-benefit "
        "work, and flagged as the model's single most load-bearing external number - that program is the difference between a network "
        "that pays in ordinary years and one that does not."),
      P("The network hedges itself. Suppression value peaks in bad years; burn-program value peaks in good ones, because good "
        "years have more burnable days. The two channels are anti-correlated by construction, which is why the full-doctrine "
        "configuration has a lower probability of loss than any configuration that drops either."),
      P("This is also a second market. First Nations cultural fire programs and the province's prescribed-fire program are constrained "
        "less by intent than by the risk of escape on marginal days. An aircraft class that makes marginal days burnable is the enabling "
        "technology for both. The suppression case sells aircraft to fire services; the burn case sells them to everyone who has been "
        "waiting for a safe window.")]

# ------------------------------------------------------------------ 5
S += [P("5. What fifty years of data did to the model", h1),
      P("The first version of this model ran on synthetic seasons built from published anchors. It said the network returned four "
        "times its cost. The calibration program that followed had three parts, each run against real data, and each one changed "
        "the model."),
      tbl([["Finding", "Synthetic model (v1/v2)", "Calibrated model (v3)"],
           ["Conventional escape rate", "19-22% (provincial framing)", "4-8% typical; regime mixture, 0.4-15.6% observed"],
           ["Dangerous wind days per season", "3", "28-53 real gust days; hazard = coincidence score x armed inventory"],
           ["Campaign-fire mechanisms", "1 (wind day)", "3: routine, wind-coincidence (2023), drought-persistence (2021)"],
           ["Headline return", "about 4x; +$107M median", "about 1.6x; +$17M median; sign flips across brackets"],
           ["Prescribed-fire program", "valuable add-on", "load-bearing: without it, -$15M and 67% loss probability"],
           ["Detection stack", "'worth more than doubling the fleet'", "$2M at median; $31M in worst decile - catastrophe insurance"],
           ["Fleet depth", "12x4 optimal, 12x6 marginal", "12x4 = 9x4; 12x6 dominated in every corner"]],
          [1.55 * inch, 2.1 * inch, 3.05 * inch]),
      Spacer(1, 8),
      fig("backtest_v3.png", 6.7 * inch,
          "Figure 3. Backtest of the conventional-response arm against eleven real seasons. Each year is driven by its actual "
          "ignitions and daily weather; the band is the model's 10th to 90th percentile of burned area. Ten of eleven years fall inside it."),
      P("Figure 3 is the credibility of everything above it. The model's constants were tuned until it bracketed ten of eleven "
        "seasons, and then locked; with eleven data points, further tuning would fit noise. Its failures are on the figure. It "
        "under-predicts 2021 - even told that year's true escape regime, it reaches only about 94,000 hectares against 135,000, so "
        "its catastrophic tail is roughly 1.4 times too thin. Its medians in quiet years run two to four times high. Those two biases "
        "pull in opposite directions on the network's value: the median is probably slightly optimistic, the 95th percentile slightly "
        "pessimistic. Two of the apparent misses are informative rather than embarrassing. In 2020 the zone had 26 extreme-weather days "
        "and burned almost nothing, because the quietest ignition year on record left nothing armed - the coincidence thesis passing a test "
        "it was not designed for. In 2017 the model expects a large year and the zone recorded 5,000 hectares, because Elephant Hill's "
        "192,000 hectares burned just outside the study box.")]

# ------------------------------------------------------------------ 6
S += [P("6. Assumptions and brackets", h1),
      P("Every load-bearing number in the model carries a bracket, a source, and a bias direction. The full ledger is in the repository; "
        "the ones that decide the answer are these."),
      tbl([["Quantity", "Pessimistic", "Central", "Optimistic", "Source / status"],
           ["Aircraft capital cost", "$2.7M", "$1.5M", "$1.0M", "Public class pricing; awaiting vendor correction"],
           ["Operating cost per aircraft-year", "$400K", "$200K", "$120K", "Analogues; awaiting vendor correction"],
           ["Prescribed-fire value per hectare", "$1,000", "$2,500", "$7,000", "Stanford SIEPR, USFS/PERC, CA, QLD studies"],
           ["Escape rescued by network (uncongested)", "40%", "60%", "75%", "Staging simulation; response-time convexity"],
           ["Campaign fire reaches communities", "25%", "35%", "45%", "Zone WUI geography; judgement"],
           ["Damage given community hit (median)", "$30M", "$150M", "$400M", "Bush Creek East about $1B total; White Rock Lake"],
           ["Fleet availability / wind envelope", "88%; full below 40 km/h, grounded above 55", "", "", "Manufacturer envelope; operational judgement"]],
          [1.85 * inch, 0.85 * inch, 0.75 * inch, 0.8 * inch, 2.45 * inch]),
      Spacer(1, 6),
      P("Deliberately omitted, all of which would raise the network's value: smoke-health costs (modelled but reported separately, never "
        "in the core result), ecosystem and watershed damage, insurance-market effects, tourism and business interruption, and any value "
        "of the same fleet outside fire season. Deliberately included against the network: hull attrition priced at replacement cost, "
        "wind grounding, and the stove confounder on chemical detection.")]

# ------------------------------------------------------------------ 7
S += [P("7. What I need from you", h1),
      P("This model is public, reproducible, and wrong in places I have tried to mark. Three kinds of reader can make it right."),
      B("<b>If you build or operate the aircraft:</b> your real capital and operating numbers, under any confidentiality you need. "
        "They decide the sign of the result. I will return a bracketed answer for your class within days."),
      B("<b>If you run fire or fuel programs:</b> where the mechanism is wrong. Which of the three fire classes does not match what you "
        "have seen on the ground; whether 5.8 spots per hour per aircraft is credible; what a treated hectare is actually worth to you. "
        "Twenty minutes of operational correction is worth more than a month of my modelling."),
      B("<b>If you hold data I do not:</b> province-wide incident coordinates with cause and holdover flags, or fire-centre-level "
        "suppression cost by incident. The current calibration is one zone; the natural next question is where in the province a network "
        "like this pays best."),
      P("I am proposing a small, fixed-price calibration engagement: your numbers and your corrections in, a bracketed, backtested answer "
        "for your zone and your aircraft out, with the model and data left with you. Everything here was produced by one researcher with "
        "public data and open tools. The wrong parts are mine; tell me which ones.", box),
      Spacer(1, 6),
      P("Reproducibility", h2),
      P("All simulations are Python with numpy. <b>unified_season_sim_v3.py</b> is the season model; <b>calibrated_components.py</b> holds the "
        "fitted pieces; <b>calib_escape.py</b>, <b>calib_sizetail.py</b> and <b>calib_weather.py</b> are the three calibrations; the tactical "
        "results come from <b>two_tier_strike_chase_sim.py</b>, <b>ember_screen_sim.py</b>, <b>sniffer_patrol_sim.py</b>, <b>burnbox_sim.py</b> "
        "and <b>herding_sim.py</b>. Data: BC Wildfire Service historical incidents and perimeters via the BC Data Catalogue; Environment and "
        "Climate Change Canada daily data for Kamloops A (climate ID 1163781). Repository: github.com/LucidStorm-BatPony/BC_wildfire_drone_sims.",
        ParagraphStyle("small", parent=body, fontSize=9.5, leading=12.5))]

S += [Spacer(1, 6), P("Appendix: file guide", h2),
      tbl([["File", "What it is"],
           ["unified_season_sim_v3.py", "The season model. --backtest reproduces Figure 3; --brackets runs the pessimistic and optimistic corners."],
           ["calibrated_components.py", "Fitted pieces imported by v3: regime-mixture escape rate, two-class fire sizes, coincidence wind model, real ignition loader."],
           ["calib_escape.py / calib_sizetail.py / calib_weather.py", "The three calibrations against real data; each prints its fit and where the fit fails."],
           ["incidents.csv", "32,621 BC Wildfire Service fires, 1950-2025, in the study box (-120.4 to -118.0 E, 49.8 to 51.8 N)."],
           ["kamloops_daily_weather.csv", "Kamloops A daily maximum temperature, precipitation and peak gust, 2015-2026 (Environment Canada)."],
           ["lakes.csv / watersheds.csv / perimeters.csv", "Spatial layers from the BC Data Catalogue; wired into the tactical sims next, not yet into the season model."],
           ["staging_simulation.py, pincer_containment_sim.py, siege_capacity_sim.py", "Response-time, night-containment and barrage-capacity components."],
           ["strike_chase_sim.py, two_tier_strike_chase_sim.py", "Lightning-strike chase: all-heavy doctrine, then scouts-sense / Wasps-shoot."],
           ["holdover_patrol_sim.py, sniffer_patrol_sim.py, stove_confound_sim.py", "Sleeper detection by infrared, by chemical coincidence, and under the woodstove confounder (Figure 2)."],
           ["ember_screen_sim.py, herding_sim.py, burnbox_sim.py", "Line defense as a phase transition; the herding negative result; the burn-boundary program."],
           ["unified_season_sim.py, unified_season_sim_v2.py", "The earlier synthetic-season versions, kept so the record of what calibration changed is auditable."],
           ["ASSUMPTIONS.md", "Every load-bearing number with its bracket, source and bias direction."]],
          [2.3 * inch, 4.4 * inch]),
      Spacer(1, 6),
      P("Everything runs with python3 and numpy (matplotlib for figures) and prints its own results. Released under the MIT licence.",
        ParagraphStyle("small2", parent=body, fontSize=9.5, leading=12.5))]

doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=0.9 * inch, rightMargin=0.9 * inch,
                        topMargin=0.85 * inch, bottomMargin=0.85 * inch,
                        title="A Calibrated Case for a Heavy-Lift Drone Network in the Shuswap", author="Ben Watson")
doc.build(S, onFirstPage=footer, onLaterPages=footer)
print("built", OUT)
