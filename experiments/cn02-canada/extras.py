"""cn02 extras from results.json + Natural Earth: grid cell count, the 49th-parallel stretch of the border, latitude facts,
WMO climate normals summarised (monthly mean = average of the mean daily high and low). -> extras.json"""
import json, math, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib")); import ne
HERE = pathlib.Path(__file__).resolve().parent; R = json.loads((HERE / "results.json").read_text()); out = {}
# grid cells inside Canada at 0.05 degrees (same scanline test as compute.py)
# reuse the helper functions defined in compute.py
src = (HERE / "compute.py").read_text(); ns = {"__file__": str(HERE / "compute.py")}
exec(src.split("BANDS = ")[0], ns)                       # helper functions only
cg, _ = ne.country("Canada"); lon = np.arange(-141.05, -52.55, 0.05) + 0.025; lat = np.arange(41.6, 83.15, 0.05) + 0.025
out["grid_cells_inside"] = int(ns["scan_inside"](cg[1], lon, lat).sum())
# the 49th parallel: border segments whose both ends sit within 0.01 degrees of 49 N
L49 = 0.0; west = 0.0
for r in R["border_south"]:
    for a, b in zip(r[:-1], r[1:]):
        if abs(a[1] - 49) < 0.01 and abs(b[1] - 49) < 0.01: L49 += ne.length_km([a, b])
out["border_49_km"] = round(L49); out["border_south_km"] = R["border_km"]["south"]; out["border_alaska_km"] = R["border_km"]["alaska"]
# latitude facts
us = {c["name"]: c for c in ne.places("United States of America")}; C = R["cities"]
out["detroit_lat"] = round(us["Detroit"]["lat"], 3); out["windsor_lat"] = next(c["lat"] for c in C if c["name"] == "Windsor")
big = [c for c in C if c["pop_max"] >= 500000]; nb = max(big, key=lambda c: c["lat"]); out["northernmost_big"] = {"name": nb["name"], "lat": nb["lat"], "n_big": len(big)}
ru = {c["name"]: c for c in ne.places("Russia")}; out["moscow_lat"] = round(ru["Moscow"]["lat"], 2); out["stpete_lat"] = round(ru["St.  Petersburg"]["lat"], 2)
out["ru_big_south_of_edmonton"] = sorted([(c["name"], round(c["lat"], 1)) for c in ru.values() if c["pop_max"] >= 500000 and c["lat"] < nb["lat"]], key=lambda x: x[1])
out["ru_big_total"] = sum(1 for c in ru.values() if c["pop_max"] >= 500000)
out["lat_gap_km"] = round((R["ru_all_pop_weighted_lat"] - R["pop_weighted_lat"]) * 111.2)
out["ru_dist_for_half"] = next(d for d, v, n in R["ru_cumulative"] if v >= 0.5)
out["ru_dist_for_half_city"] = next(n for d, v, n in R["ru_cumulative"] if v >= 0.5)
out["ca_dist_for_half_city"] = next(n for d, v, n in R["cumulative"] if v >= 0.5)
# WMO World Weather Information Service, Meteorological Service of Canada, 1971-2000 normals (mean daily min, max), read 16 Nov 2026
WMO = {"Vancouver": (266, [0.5, 1.5, 3.1, 5.3, 8.4, 11.2, 13.2, 13.4, 10.5, 6.6, 3.1, 0.8], [6.1, 8.0, 10.1, 13.1, 16.5, 19.2, 21.7, 21.9, 18.7, 13.5, 9.0, 6.2]),
       "Toronto": (264, [-7.3, -6.3, -2.0, 3.8, 9.9, 14.8, 17.9, 17.3, 13.2, 7.3, 2.2, -3.7], [-1.1, -0.2, 4.6, 11.3, 18.5, 23.5, 26.4, 25.3, 20.7, 13.8, 7.4, 1.8]),
       "Montreal": (634, [-17.0, -15.0, -8.3, -0.1, 6.2, 10.9, 13.6, 12.4, 7.3, 1.7, -3.6, -12.7], [-7.0, -4.6, 1.5, 10.7, 18.8, 23.1, 25.5, 24.2, 19.0, 12.1, 4.5, -3.6]),
       "Winnipeg": (630, [-22.8, -18.7, -11.0, -2.4, 4.8, 10.7, 13.3, 11.9, 6.0, -0.3, -9.6, -19.1], [-12.7, -8.5, -1.1, 10.3, 19.2, 23.3, 25.8, 25.0, 18.6, 10.8, -0.9, -9.7]),
       "Edmonton": (621, [-19.1, -16.3, -9.9, -2.2, 3.4, 7.7, 9.5, 8.3, 3.3, -2.4, -11.0, -16.7], [-8.0, -4.7, 1.0, 10.7, 17.4, 20.5, 22.2, 21.7, 16.9, 10.9, -0.4, -5.9]),
       "Yellowknife": (615, [-30.9, -28.1, -23.3, -11.0, 0.5, 8.7, 12.4, 10.3, 3.8, -4.4, -17.7, -27.7], [-22.7, -18.6, -11.2, 0.4, 10.6, 18.2, 21.1, 18.2, 10.3, 1.0, -9.9, -19.7]),
       "Iqaluit": (613, [-30.6, -32.2, -28.6, -19.6, -7.8, 0.3, 3.7, 3.3, -0.4, -7.7, -16.7, -26.9], [-22.5, -23.8, -18.8, -9.9, -0.9, 6.8, 11.6, 10.3, 4.7, -2.0, -8.9, -18.5])}
clim = []
for k, (cid, mn, mx) in WMO.items():
    mean = [round((a + b) / 2, 2) for a, b in zip(mn, mx)]; c = next((q for q in C if q["name"] in (k, "Montréal" if k == "Montreal" else k)), None)
    clim.append({"name": k, "wmo_id": cid, "mean": mean, "jan_low": mn[0], "jul_high": mx[6], "months_above_10": sum(1 for v in mean if v >= 10), "months_above_0": sum(1 for v in mean if v > 0),
                 "lat": c["lat"] if c else None, "dist_km": c["dist_km"] if c else None})
out["climate"] = clim
json.dump(out, open(HERE / "extras.json", "w"), ensure_ascii=False, indent=0)
print({k: v for k, v in out.items() if k != "climate"}); [print(c["name"], c["months_above_10"], c["months_above_0"], c["jan_low"], c["lat"], c["dist_km"]) for c in clim]
