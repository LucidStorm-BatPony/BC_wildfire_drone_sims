"""
Check cffdrs_port.py against the expected-output tables shipped with the cffdrs R package
(tests/testthat/data/*.csv). Those tables hold the R package's own results, written to
4 significant digits, over each function's full input range (including junk inputs that
should give NA). A row passes if the port's value is within 0.1% (or both are NA/NaN).

Usage: python3 validate_cffdrs_port.py <path to cffdrs_r/tests/testthat/data>
"""
import csv, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cffdrs_port as P


def load(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def num(s):
    if s in ("NA", "", "NaN", "Inf", "-Inf"):
        return {"NA": np.nan, "": np.nan, "NaN": np.nan, "Inf": np.inf, "-Inf": -np.inf}[s]
    if s in ("TRUE", "FALSE"):
        return s == "TRUE"
    return float(s)


def compare(name, got, want):
    got, want = np.asarray(got, float), np.asarray(want, float)
    both_nan = np.isnan(got) & np.isnan(want)
    close = np.isclose(got, want, rtol=1e-3, atol=1e-9)
    ok = both_nan | close
    n = len(ok)
    bad = np.nonzero(~ok)[0]
    print(f"{name:<34} {ok.sum():>5} / {n:<5} rows match" + ("" if len(bad) == 0 else f"   <-- {len(bad)} mismatches"))
    return bad


def main(d):
    allbad = 0
    # hourly FFMC
    rows = load(os.path.join(d, "HourlyFineFuelMoistureCode.csv"))
    g = [float(P.hffmc_step(num(r["temp"]), num(r["rh"]), num(r["ws"]), num(r["prec"]),
                            num(r["ffmc_old"]), num(r["time.step"]))) for r in rows]
    bad = compare("hourly FFMC", g, [num(r["HourlyFineFuelMoistureCode"]) for r in rows]); allbad += len(bad)
    for i in bad[:5]:
        print("   ", rows[i], "got", g[i])
    # ISI
    rows = load(os.path.join(d, "InitialSpreadIndex.csv"))
    g = [float(P.isi(num(r["ffmc"]), num(r["ws"]), num(r["fbpMod"]))) for r in rows]
    bad = compare("ISI (incl. FBP high-wind form)", g, [num(r["InitialSpreadIndex"]) for r in rows]); allbad += len(bad)
    # buildup effect
    rows = [r for r in load(os.path.join(d, "BuildupEffect.csv")) if r["FUELTYPE"] in P.FUELS]
    g = [float(P.buildup_effect(r["FUELTYPE"], num(r["BUI"]))) for r in rows]
    bad = compare("buildup effect", g, [num(r["BuildupEffect"]) for r in rows]); allbad += len(bad)
    # rate of spread (simple fuels + grass)
    keep = P.SIMPLE | P.GRASS
    rows = [r for r in load(os.path.join(d, "RateOfSpread.csv")) if r["FUELTYPE"] in keep]
    g = [float(P.ros(r["FUELTYPE"], num(r["ISI"]), num(r["BUI"]), num(r["CC"]))) for r in rows]
    bad = compare("rate of spread (C1-5,C7,D1,S,O1)", g, [num(r["RateOfSpread"]) for r in rows]); allbad += len(bad)
    for i in bad[:5]:
        print("   ", rows[i], "got", g[i])
    # surface fuel consumption
    keep = P.SIMPLE | P.GRASS | {"C6"}
    rows = [r for r in load(os.path.join(d, "SurfaceFuelConsumption.csv")) if r["FUELTYPE"] in keep]
    g = [float(P.sfc(r["FUELTYPE"], num(r["FFMC"]), num(r["BUI"]), num(r["GFL"]))) for r in rows]
    bad = compare("surface fuel consumption", g, [num(r["SurfaceFuelConsumption"]) for r in rows]); allbad += len(bad)
    for i in bad[:5]:
        print("   ", rows[i], "got", g[i])
    # crown pieces
    rows = load(os.path.join(d, "CriticalSurfaceIntensity.csv"))
    g = [float(P.csi(num(r["FMC"]), num(r["CBH"]))) for r in rows]
    bad = compare("critical surface intensity", g, [num(r["CriticalSurfaceIntensity"]) for r in rows]); allbad += len(bad)
    rows = load(os.path.join(d, "CriticalSurfaceRateOfSpread.csv"))
    g = [float(P.rso(P.csi(num(r["FMC"]), num(r["CBH"])), num(r["SFC"]))) for r in rows]
    bad = compare("critical surface rate of spread", g, [num(r["CriticalSurfaceRateOfSpread"]) for r in rows]); allbad += len(bad)
    rows = load(os.path.join(d, "CrownFractionBurned.csv"))
    g = [float(P.cfb(num(r["ROS"]), P.rso(P.csi(num(r["FMC"]), num(r["CBH"])), num(r["SFC"])))) for r in rows]
    bad = compare("crown fraction burned", g, [num(r["CrownFractionBurned"]) for r in rows]); allbad += len(bad)
    for i in bad[:5]:
        print("   ", rows[i], "got", g[i])
    rows = load(os.path.join(d, "FireIntensity.csv"))
    g = [float(P.intensity(num(r["FC"]), num(r["ROS"]))) for r in rows]
    bad = compare("fire intensity", g, [num(r["FireIntensity"]) for r in rows]); allbad += len(bad)
    # grass moisture (the package's test passes `mon` into roFL by position)
    rows = load(os.path.join(d, "gfmcMC.csv"))
    g = [float(P.grass_fuel_moisture(num(r["temp"]), num(r["rh"]), num(r["ws"]), num(r["prec"]), num(r["isol"]),
                                     85, roFL=num(r["mon"]))) for r in rows]
    bad = compare("grass fuel moisture", g, [num(r["gfmcMC"]) for r in rows]); allbad += len(bad)
    for i in bad[:5]:
        print("   ", rows[i], "got", g[i])
    # foliar moisture (rows without an override)
    rows = [r for r in load(os.path.join(d, "FoliarMoistureContent.csv")) if r["FMCo"] == "NA"]
    g = [float(P.fmc(num(r["LAT"]), num(r["LONG"]), num(r["ELV"]), num(r["DJ"]), num(r["D0"]))) for r in rows]
    bad = compare("foliar moisture content", g, [num(r["FoliarMoistureContent"]) for r in rows]); allbad += len(bad)
    for i in bad[:5]:
        print("   ", rows[i], "got", g[i])
    print("\nALL MATCH" if allbad == 0 else f"\n{allbad} mismatching rows in total")


if __name__ == "__main__":
    main(sys.argv[1])
