"""cn05 data.json from experiments/cn05-chile/results.json, Natural Earth context geometry for the maps, and verified outside
figures (see factcheck.csv)."""
import json, math, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; X = H.parent / "experiments/cn05-chile"
R = json.loads((X / "results.json").read_text())
sys.path.insert(0, str(H.parent / "lib")); import ne

def clip_rings(rings, bb, step=1, nd=2, min_pts=4):
    out = []
    for r in rings:
        xs = [p[0] for p in r]; ys = [p[1] for p in r]
        if max(xs) < bb[0] or min(xs) > bb[2] or max(ys) < bb[1] or min(ys) > bb[3]: continue
        rr = r[::step] if len(r) > 40 else r
        if len(rr) >= min_pts: out.append(ne.rounded(rr, nd))
    return out
def region(bb, step, skip=()):
    land = clip_rings([r for g, a in ne.layer("land") if g for r in g[1]], bb, step)
    nbs = [{"name": a["NAME"], "rings": clip_rings(g[1], bb, step)} for g, a in ne.layer("countries") if g and a["ADMIN"] not in skip]
    return land, [n for n in nbs if n["rings"]]

# ---------- the Chile maps (side-on and panels) ----------
SA = (-90.0, -60.0, -48.0, -12.0)
land, nbs = region(SA, 1, skip=("Chile",))
rivers = []
for g, a in ne.layer("rivers"):
    if not g or a["featurecla"] != "River": continue
    for part in g[1]:
        if all(-76 < x < -56 and -56 < y < -26 for x, y in part): rivers.append({"name": a["name"], "pts": ne.rounded(part, 3)})
P = R["cities_pop_total"]
data = {k: R[k] for k in ("area_km2", "area_main_km2", "north", "south", "south_mainland", "straight_km", "meridian_km", "lat_span_deg", "axis_km", "axis",
                          "mean_width_km", "ratio", "width", "border_km", "coast_km", "coast_share", "coast_quantiles_km", "farthest_from_coast",
                          "bands", "zones", "central_32_38", "north24", "cities_total", "cities_pop_total", "outline", "islands", "coast_lines", "border_lines", "dists")}
data["profile"] = [[p["lat"], p["span_km"], p["land_km"]] for p in R["profile"]]
data["prof_we"] = [[p["lat"], p["west"], p["east"]] for p in R["profile"]]
data.update({"land": land, "neighbours": nbs, "rivers": rivers, "cities": R["cities"]})

# ---------- shape: L^2 / A for every state; the scene shows the top single landmasses plus a few familiar ones ----------
S = R["shape"]; one = [s for s in S if not s["islands"]]
pick = [s for s in one[:6]] + [s for s in one if s["name"] in ("Italy", "Argentina", "India")]
data["shape"] = {"n_states": len(S), "n_one": len(one), "rank_one": next(i for i, s in enumerate(one) if s["name"] == "Chile") + 1,
                 "rank_all": next(i for i, s in enumerate(S) if s["name"] == "Chile") + 1, "above": [s["name"] for s in S[: next(i for i, s in enumerate(S) if s["name"] == "Chile")]],
                 "pick": [{k: s[k] for k in ("name", "area_km2", "L_km", "mean_width_km", "ratio")} for s in pick],
                 "next_one": one[1]["name"], "next_one_ratio": one[1]["ratio"], "japan": next(s["ratio"] for s in S if s["name"] == "Japan")}

# ---------- Chile moved at true size (rigid rotation of the sphere, computed in compute.py) ----------
EU = (-14.0, 26.0, 48.0, 74.0); NA = (-132.0, 18.0, -58.0, 56.0)
ov = {}
for key, bb in (("europe", EU), ("namerica", NA)):
    l, n = region(bb, 2); m = R["moved"][key]
    ov[key] = {"land": l, "neighbours": n, "chile": m["rings"], "north_end": m["north_end"], "south_end": m["south_end"], "near": [m["north_end_near"], m["south_end_near"]]}
def find_place(nm, adm0):
    c = next(c for c in ne.places(adm0) if c["name"] == nm); return [round(c["lon"], 3), round(c["lat"], 3)]
ov["europe"]["marks"] = [{"name": "Oslo", "ll": find_place("Oslo", "Norway")}, {"name": "London", "ll": find_place("London", "United Kingdom")}, {"name": "Rome", "ll": find_place("Rome", "Italy")},
                         {"name": "Berlin", "ll": find_place("Berlin", "Germany")}, {"name": "Benghazi", "ll": find_place("Banghazi", "Libya")}]
ov["namerica"]["marks"] = [{"name": "San Francisco", "ll": find_place("San Francisco", "United States of America")}, {"name": "New York", "ll": find_place("New York", "United States of America")},
                           {"name": "Chicago", "ll": find_place("Chicago", "United States of America")}, {"name": "Denver", "ll": find_place("Denver", "United States of America")}]
# is each moved end on land? (point in any land ring of the region)
import numpy as np
for key in ov:
    for end in ("north_end", "south_end"):
        x, y = ov[key][end]; onl = any(bool(ne.inside(r, np.array([x]), np.array([y]))[0]) for g, a in ne.layer("land") if g for r in g[1])
        ov[key][end + "_on_land"] = onl
data["ov"] = ov

# ---------- rainfall, WMO World Weather Information Service (Direccion Meteorologica de Chile), 1981-2010 monthly means ----------
RAIN = {"Iquique": [0.0, None, None, 0.0, 0.3, 0.3, 0.2, 0.0, 0.0, 0.0, None, 0.1], "La Serena": [0.2, 0.1, 0.8, 0.9, 11.1, 20.8, 31.9, 15.2, 3.1, 1.6, 0.3, 0.2],
        "Santiago": [0.6, 1.3, 6.1, 16.3, 55.5, 83.3, 75.9, 55.1, 27.2, 12.9, 6.2, 1.5], "Concepción": [15.7, 15.4, 25.4, 72.4, 182.6, 230.7, 198.4, 153.6, 84.1, 57.2, 33.4, 21.3],
        "Puerto Montt": [86.9, 70.1, 100.6, 148.3, 196.4, 219.6, 175.3, 168.0, 124.7, 127.6, 103.3, 92.3], "Coihaique": [56.8, 44.1, 70.9, 95.2, 113.6, 141.5, 111.1, 103.8, 64.6, 73.7, 56.7, 59.9],
        "Punta Arenas": [42.3, 30.6, 41.8, 44.7, 40.7, 29.1, 30.5, 31.9, 27.0, 28.7, 28.0, 31.6]}
cl = {c["name"]: c for c in R["cities"]}
data["rain"] = [{"name": k, "lat": cl[k]["lat"], "total_mm": round(sum(v for v in m if v is not None), 1), "monthly": m} for k, m in RAIN.items()]
data["arica_record"] = {"mm": 0.76, "years": 59, "dry_months": 172, "dry_from": "October 1903", "dry_to": "January 1918"}    # WMO records table, 31 July 2025
# ---------- official figures ----------
data["official"] = {"mc_length_km": 4270, "mc_mean_width_km": 200, "mc_area_km2": 756626,                         # Memoria Chilena (Biblioteca Nacional de Chile), "Geografia"
                    "census_total": 18480432, "census_rm": 7400741, "census_rm_share": 0.40, "census_valpo": 1896053, "census_biobio": 1613059,   # INE, Censo 2024, 27 March 2025
                    "treaty_year": 1881, "award_year": 1902, "treaty_24_year": 1874, "war_start": 1879, "ancon_year": 1883, "bolivia_treaty_year": 1904, "lima_treaty_year": 1929}
o = data["official"]; o["census_three_share"] = round((o["census_rm"] + o["census_valpo"] + o["census_biobio"]) / o["census_total"], 3)
# ---------- derived ----------
c = R["cities"]
data["coast_city"] = {km: round(sum(x["pop_max"] for x in c if x["coast_km"] <= km) / P, 4) for km in (10, 25, 50, 100, 150)}
data["cum_south"] = [[round(math.radians(R["north"][1] - lat) * ne.R), v] for lat, v in R["cum_by_lat"]]
for nm in ("Santiago", "Concepción", "Antofagasta", "Puerto Montt", "Punta Arenas", "Calama", "Rancagua", "Temuco", "Arica", "Valparaíso", "Iquique"):
    data.setdefault("city_km_south", {})[nm] = round(math.radians(R["north"][1] - cl[nm]["lat"]) * ne.R)
(H / "data.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
print(round((H / "data.json").stat().st_size / 1e3), "KB")
print(data["shape"]); print({k: (v["north_end"], v["north_end_on_land"], v["south_end"], v["south_end_on_land"], v["near"]) for k, v in ov.items()})
print([(r["name"], r["total_mm"]) for r in data["rain"]], o["census_three_share"], data["coast_city"]); print(data["city_km_south"]); print(len(rivers), sorted(set(r["name"] for r in rivers)))
