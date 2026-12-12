"""
Python port of the pieces of the Canadian Forest Service's cffdrs R package that the
lake-line check needs. Ported line for line from github.com/cffdrs/cffdrs_r (R/ folder),
then checked against that package's own expected-output tables
(tests/testthat/data/*.csv) by validate_cffdrs_port.py.

What's here:
  hffmc_step               hourly Fine Fuel Moisture Code (Van Wagner 1977, as updated by CFS)
  grass_fuel_moisture      grass moisture model behind the GFMC (Wotton 2009), incl. sun on fuel
  isi                      Initial Spread Index, with the FBP high-wind change (eq. 53a)
  buildup_effect, rsi, ros FBP rate of spread for the simple fuel types (C1-C5, C7, D1, S1-S3, O1A/B)
  sfc, csi, rso, cfb       surface fuel consumption, critical surface intensity, crown fraction burned
  fmc                      foliar moisture content by date and place
  intensity                Byram head fire intensity (kW/m)

Not ported: C6, M1-M4 (not needed here), slope, acceleration, back and flank spread.
Units follow the R package: temperature C, RH %, 10 m wind km/h, rain mm, ROS m/min.
numpy only.
"""
import numpy as np

FFMC_COEFFICIENT = 250.0 * 59.5 / 101.0


def _a(x):
    return np.asarray(x, dtype=float)


# ---------------------------------------------------------------- fuel moisture
def hffmc_step(temp, rh, ws, prec, Fo, t0=1.0):
    """One step of the hourly FFMC (R: hourly_fine_fuel_moisture_code). t0 in hours."""
    temp, rh, ws, prec, Fo, t0 = map(_a, (temp, rh, ws, prec, Fo, t0))
    with np.errstate(all="ignore"):
        mo = FFMC_COEFFICIENT * (101 - Fo) / (59.5 + Fo)
        rf = prec
        wet = mo + 42.5 * rf * np.exp(-100 / (251 - mo)) * (1 - np.exp(-6.93 / rf))
        mr = np.where(mo <= 150, wet, wet + 0.0015 * ((mo - 150) ** 2) * (rf ** 0.5))
        mr = np.where(mr > 250, 250, mr)
        mo = np.where(prec > 0.0, mr, mo)
        Ed = (0.942 * (rh ** 0.679) + 11 * np.exp((rh - 100) / 10)
              + 0.18 * (21.1 - temp) * (1 - np.exp(-0.115 * rh)))
        ko = 0.424 * (1 - (rh / 100) ** 1.7) + 0.0694 * (ws ** 0.5) * (1 - (rh / 100) ** 8)
        kd = ko * 0.0579 * np.exp(0.0365 * temp)
        md = Ed + (mo - Ed) * (10 ** (-kd * t0))
        Ew = (0.618 * (rh ** 0.753) + 10 * np.exp((rh - 100) / 10)
              + 0.18 * (21.1 - temp) * (1 - np.exp(-0.115 * rh)))
        k1 = (0.424 * (1 - ((100 - rh) / 100) ** 1.7)
              + 0.0694 * (ws ** 0.5) * (1 - ((100 - rh) / 100) ** 8))
        kw = k1 * 0.0579 * np.exp(0.0365 * temp)
        mw = Ew - (Ew - mo) * (10 ** (-kw * t0))
        m = np.where(mo > Ed, md, mw)
        m = np.where((Ed >= mo) & (mo >= Ew), mo, m)
        F = 59.5 * (250 - m) / (FFMC_COEFFICIENT + m)
        F = np.where(F <= 0, 0, F)
    return F


def ffmc_to_mc(F):
    return FFMC_COEFFICIENT * (101 - _a(F)) / (59.5 + _a(F))


def mc_to_ffmc(m):
    return 59.5 * (250 - _a(m)) / (FFMC_COEFFICIENT + _a(m))


def grass_fuel_moisture(temp, rh, ws, prec, isol, GFMCold, roFL=0.3, time_step=1.0):
    """Grass moisture content % (R: grass_fuel_moisture). isol = insolation, kW/m^2."""
    temp, rh, ws, prec, isol, GFMCold, roFL, time_step = map(
        _a, (temp, rh, ws, prec, isol, GFMCold, roFL, time_step))
    with np.errstate(all="ignore"):
        MCold = FFMC_COEFFICIENT * ((101 - GFMCold) / (59.5 + GFMCold))
        MCr = np.where(prec > 0, MCold + 100 * (prec / roFL), MCold)
        MCr = np.where(MCr > 250, 250, MCr)
        MCold = MCr
        Tf = temp + 35.07 * isol * np.exp(-0.06215 * ws)          # fuel temperature (sun on fuel)
        eS_T = 6.107 * 10 ** (7.5 * temp / (237 + temp))
        eS_Tf = 6.107 * 10 ** (7.5 * Tf / (237 + Tf))
        RHf = rh * (eS_T / eS_Tf)                                  # RH at the fuel
        EMC_D = ((1.62 * RHf ** 0.532 + 13.7 * np.exp((RHf - 100) / 13.0))
                 + 0.27 * (26.7 - Tf) * (1 - np.exp(-0.115 * RHf)))
        EMC_W = ((1.42 * RHf ** 0.512 + 12.0 * np.exp((RHf - 100) / 18.0))
                 + 0.27 * (26.7 - Tf) * (1 - np.exp(-0.115 * RHf)))
        Rf = np.where(MCold > EMC_D, RHf / 100, rh)
        Rf = np.where(MCold < EMC_W, (100 - RHf) / 100, Rf)
        K = 0.389633 * np.exp(0.0365 * Tf) * (0.424 * (1 - Rf ** 1.7) + 0.0694 * np.sqrt(ws) * (1 - Rf ** 8))
        MC0 = np.where(MCold > EMC_D, EMC_D + (MCold - EMC_D) * np.exp(-1.0 * np.log(10.0) * K * time_step), MCold)
        MC0 = np.where(MCold < EMC_W, EMC_W + (MCold - EMC_W) * np.exp(-1.0 * np.log(10.0) * K * time_step), MC0)
    return MC0


def grass_fuel_moisture_code(MC0):
    return 59.5 * ((250 - _a(MC0)) / (FFMC_COEFFICIENT + _a(MC0)))


# ---------------------------------------------------------------- spread index
def isi(ffmc, ws, fbpMod=False):
    ffmc, ws = _a(ffmc), _a(ws)
    with np.errstate(all="ignore"):
        fm = FFMC_COEFFICIENT * (101 - ffmc) / (59.5 + ffmc)
        fW = np.where((ws >= 40) & bool(fbpMod), 12 * (1 - np.exp(-0.0818 * (ws - 28))), np.exp(0.05039 * ws))
        fF = 91.9 * np.exp(-0.1386 * fm) * (1 + (fm ** 5.31) / 49300000)
    return 0.208 * fW * fF


# ---------------------------------------------------------------- FBP
FUELS = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "D1", "M1", "M2", "M3", "M4", "S1", "S2", "S3", "O1A", "O1B"]
A = dict(zip(FUELS, [90, 110, 110, 110, 30, 30, 45, 30, 0, 0, 120, 100, 75, 40, 55, 190, 250]))
B = dict(zip(FUELS, [0.0649, 0.0282, 0.0444, 0.0293, 0.0697, 0.0800, 0.0305, 0.0232, 0, 0, 0.0572, 0.0404,
                     0.0297, 0.0438, 0.0829, 0.0310, 0.0350]))
C = dict(zip(FUELS, [4.5, 1.5, 3.0, 1.5, 4.0, 3.0, 2.0, 1.6, 0, 0, 1.4, 1.48, 1.3, 1.7, 3.2, 1.4, 1.7]))
BUIo = dict(zip(FUELS, [72, 64, 62, 66, 56, 62, 106, 32, 50, 50, 50, 50, 38, 63, 31, 1, 1]))
Q = dict(zip(FUELS, [0.9, 0.7, 0.75, 0.8, 0.8, 0.8, 0.85, 0.9, 0.8, 0.8, 0.8, 0.8, 0.75, 0.75, 0.75, 1.0, 1.0]))
CBH_DEFAULT = dict(zip(FUELS, [2, 3, 8, 4, 18, 7, 10, 0, 6, 6, 6, 6, 0, 0, 0, 0, 0]))
CFL_DEFAULT = dict(zip(FUELS, [0.75, 0.8, 1.15, 1.2, 1.2, 1.8, 0.5, 0, 0.8, 0.8, 0.8, 0.8, 0, 0, 0, 0, 0]))
SIMPLE = {"C1", "C2", "C3", "C4", "C5", "C7", "D1", "S1", "S2", "S3"}
GRASS = {"O1A", "O1B"}


def buildup_effect(ft, bui):
    bui = _a(bui)
    with np.errstate(all="ignore"):
        return np.where((bui > 0) & (BUIo[ft] > 0),
                        np.exp(50 * np.log(Q[ft]) * (1 / bui - 1 / BUIo[ft])), 1.0)


def curing_factor(cc):
    cc = _a(cc)
    return np.where(cc < 58.8, 0.005 * (np.exp(0.061 * cc) - 1), 0.176 + 0.02 * (cc - 58.8))


def rsi(ft, isi_, cc=80.0):
    isi_ = _a(isi_)
    with np.errstate(all="ignore"):
        if ft in SIMPLE:
            return A[ft] * (1 - np.exp(-B[ft] * isi_)) ** C[ft]
        if ft in GRASS:
            return A[ft] * ((1 - np.exp(-B[ft] * isi_)) ** C[ft]) * curing_factor(cc)
    raise ValueError(f"fuel type {ft} not ported")


def ros(ft, isi_, bui, cc=80.0):
    """Head fire rate of spread (m/min), no slope, equilibrium (R: rate_of_spread, non-C6/M)."""
    r = buildup_effect(ft, bui) * rsi(ft, isi_, cc)
    return np.where(r <= 0, 0.000001, r)


def sfc(ft, ffmc, bui, gfl=0.35):
    ffmc, bui = _a(ffmc), _a(bui)
    if ft == "C1":
        s = np.where(ffmc > 84, 0.75 + 0.75 * (1 - np.exp(-0.23 * (ffmc - 84))) ** 0.5,
                     0.75 - 0.75 * (1 - np.exp(-0.23 * (84 - ffmc))) ** 0.5)
    elif ft == "C2":
        s = 5.0 * (1 - np.exp(-0.0115 * bui))
    elif ft in ("C3", "C4"):
        s = 5.0 * (1 - np.exp(-0.0164 * bui)) ** 2.24
    elif ft in ("C5", "C6"):
        s = 5.0 * (1 - np.exp(-0.0149 * bui)) ** 2.48
    elif ft == "C7":
        s = np.where(ffmc > 70, 2 * (1 - np.exp(-0.104 * (ffmc - 70))), 0) + 1.5 * (1 - np.exp(-0.0201 * bui))
    elif ft == "D1":
        s = 1.5 * (1 - np.exp(-0.0183 * bui))
    elif ft in GRASS:
        s = _a(gfl) + 0 * ffmc
    elif ft == "S1":
        s = 4.0 * (1 - np.exp(-0.025 * bui)) + 4.0 * (1 - np.exp(-0.034 * bui))
    elif ft == "S2":
        s = 10.0 * (1 - np.exp(-0.013 * bui)) + 6.0 * (1 - np.exp(-0.060 * bui))
    elif ft == "S3":
        s = 12.0 * (1 - np.exp(-0.0166 * bui)) + 20.0 * (1 - np.exp(-0.0210 * bui))
    else:
        raise ValueError(f"fuel type {ft} not ported")
    return np.where(s <= 0, 0.000001, s)


def csi(fmc, cbh):
    return 0.001 * (_a(cbh) ** 1.5) * (460 + 25.9 * _a(fmc)) ** 1.5


def rso(csi_, sfc_):
    with np.errstate(all="ignore"):
        return _a(csi_) / (300 * _a(sfc_))


def cfb(ros_, rso_):
    ros_, rso_ = _a(ros_), _a(rso_)
    with np.errstate(all="ignore"):
        return np.where(ros_ > rso_, 1 - np.exp(-0.23 * (ros_ - rso_)), np.where(np.isnan(rso_), np.nan, 0.0))


def intensity(fc, ros_):
    return 300 * _a(fc) * _a(ros_)


def fmc(lat, long, elv, dj, d0=0):
    """Foliar moisture content % (R: foliar_moisture_content + _minimum). long positive west."""
    lat, long, elv, dj = map(_a, (lat, long, elv, dj))
    if d0 is None or d0 <= 0:
        latn = np.where(elv <= 0, 46 + 23.4 * np.exp(-0.0360 * (150 - long)),
                        43 + 33.7 * np.exp(-0.0351 * (150 - long)))
        d0 = np.where(elv <= 0, 151 * (lat / latn), 142.1 * (lat / latn) + 0.0172 * elv)
        d0 = np.round(d0, 0)
    nd = np.abs(dj - d0)
    return np.where(nd < 30, 85 + 0.0189 * nd ** 2,
                    np.where((nd >= 30) & (nd < 50), 32.9 + 3.17 * nd - 0.0288 * nd ** 2, 120))


def fire_type(cfb_):
    c = float(cfb_)
    if c < 0.1:
        return "surface"
    if c < 0.9:
        return "passive crown"
    return "active crown"


def behaviour(ft, ffmc, ws, bui, fmc_=120.0, cc=95.0, gfl=0.35, cbh=None, cfl=None):
    """Everything for one fuel type at one moment: ISI (FBP high-wind form), ROS, CFB, HFI, type."""
    cbh = CBH_DEFAULT[ft] if cbh is None else cbh
    cfl = CFL_DEFAULT[ft] if cfl is None else cfl
    i = isi(ffmc, ws, fbpMod=True)
    r = ros(ft, i, bui, cc)
    s = sfc(ft, ffmc, bui, gfl)
    if ft in GRASS or cbh <= 0:
        c = np.zeros_like(r)
    else:
        c = cfb(r, rso(csi(fmc_, cbh), s))
    tfc = s + c * cfl
    return dict(ISI=float(i), ROS=float(r), CFB=float(c), HFI=float(intensity(tfc, r)), type=fire_type(c))
