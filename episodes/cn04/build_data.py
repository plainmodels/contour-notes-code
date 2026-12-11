"""cn04 data.json from experiments/cn04-russia/results.json + compare.json, Natural Earth map layers, and the verified port
figures in factcheck.csv. Longitudes are unwrapped to 0-360 east (Chukotka east of 180 becomes 180-191) so Russia is one shape."""
import json, math, pathlib, sys
import numpy as np
H = pathlib.Path(__file__).resolve().parent; X = H.parent / "experiments/cn04-russia"
sys.path.insert(0, str(H.parent / "lib")); import ne
R = json.loads((X / "results.json").read_text()); CMP = json.loads((X / "compare.json").read_text())
keys = ("area_km2", "crimea_excluded_km2", "coast_km", "coast_km_all", "caspian_km", "by_sea_km", "by_group_km", "by_band_km", "by_lat_km",
        "north_of_arctic_circle_km", "north_of_arctic_circle_share", "island_coast_km", "island_coast_share", "mainland_coast_km", "divider",
        "kola_lines", "kola_walk", "kola_box_full_km", "kola_box_ruler25_km", "kola_box_ruler100_km", "grid_area_km2", "land_within_km",
        "farthest_from_sea", "land_north_of_arctic_share", "dist_raster", "cities_total", "cities_pop_total", "city_pop_within_km", "cumulative",
        "city_pop_by_nearest_group", "big_cities", "big_city_median_sea_km", "city_pop_north_of_arctic_share", "near_city", "near_city_owners_50",
        "near_lines", "rings", "crimea", "pieces", "dropped_places", "crimea_places_excluded")
D = {k: R[k] for k in keys}
NICE = {"St. Petersburg": "St Petersburg", "Archangel": "Arkhangelsk", "Rostov": "Rostov-on-Don", "Yuzhno Sakhalinsk": "Yuzhno-Sakhalinsk", "Nizhny Novgorod": "Nizhny Novgorod"}
GROUP = {"Barents and White": "Arctic", "Kara": "Arctic", "Laptev": "Arctic", "East Siberian": "Arctic", "Chukchi": "Arctic", "Bering": "Pacific", "Okhotsk": "Pacific",
         "Japan": "Pacific", "Pacific": "Pacific", "Kurils": "Pacific", "Baltic": "Baltic", "Black Sea and Azov": "Black Sea", "Caspian": "Caspian"}
for c in R["cities"]: c["label"] = NICE.get(c["name"], c["name"]) if not (c["name"] == "Rostov" and c["pop_max"] < 100000) else "Rostov Veliky"; c["group"] = GROUP[c["sea"]]
D["cities"] = [c for c in R["cities"] if c["pop_max"] >= 20000]          # dots on the maps; all 578 are in the computation
D["cities_all_n"] = len(R["cities"])
for p in D["pieces"]: p["g"] = GROUP[p["sea"]]
# cumulative offsets so the coast can draw itself in order
acc = 0.0
for p in D["pieces"]:
    p["L"] = round(ne.length_km(p["pts"]), 1); p["o"] = round(acc, 1); acc += p["L"]
D["pieces_total"] = round(acc)
# great-circle distances from Moscow
def hav(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1]); dl = math.radians(b[0] - a[0])
    return 2 * ne.R * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))
C = {c["name"]: c for c in R["cities"]}
mos = (C["Moscow"]["lon"], C["Moscow"]["lat"])
PORTS = [  # name in Natural Earth, sea, winter (verified, see factcheck.csv), open?
    ("Murmansk", "Barents Sea", "open all year: the North Atlantic Current keeps Kola Bay ice-free", True),
    ("Archangel", "White Sea", "winter navigation almost 170 days on average", False),
    ("St. Petersburg", "Baltic", "winter navigation 1 Dec to 30 Apr, about 120 days", False),
    ("Taganrog", "Sea of Azov", "on Rosmorport's icebreaking list", False),
    ("Novorossiysk", "Black Sea", "not on Rosmorport's icebreaking list", True),
    ("Magadan", "Sea of Okhotsk", "on Rosmorport's icebreaking list", False),
    ("Vladivostok", "Sea of Japan", "icebreaker escort when the bays freeze", False)]
D["ports"] = [{"name": n, "label": NICE.get(n, n), "sea": s, "winter": w, "open": o, "lon": C[n]["lon"], "lat": C[n]["lat"], "pop_max": C[n]["pop_max"],
               "from_moscow_km": round(hav(mos, (C[n]["lon"], C[n]["lat"])))} for n, s, w, o in PORTS]
D["moscow"] = {"sea_km": C["Moscow"]["sea_km"], "pop_max": C["Moscow"]["pop_max"], "to_vladivostok_km": round(hav(mos, (C["Vladivostok"]["lon"], C["Vladivostok"]["lat"])))}
pl = {a["name"]: g[1] for g, a in ne.layer("places") if a["name"] in ("Marseille", "Nice")}
D["marseille_lat"] = round(pl["Marseille"][1], 2)
D["compare"] = CMP
# map layers: land and neighbours in a window around Russia, longitudes unwrapped (anything west of -150 also drawn at +360)
def keep(ring):
    a = np.array(ring); return a[:, 1].max() > 30 and (a[:, 0].max() > 5 or a[:, 0].min() < -150)
def variants(ring):
    a = np.array(ring); out = []
    if a[:, 0].max() > 5: out.append(ring)
    if a[:, 0].min() < -150: out.append([(x + 360, y) for x, y in ring])
    return out
def thin(ring, k):
    r = ring[::k]
    return r if len(r) > 3 else ring
land = []
for g, a in ne.layer("land"):
    if not g: continue
    for part in g[1]:
        if len(part) < 6 or not keep(part): continue
        for v in variants(part): land.append(ne.rounded([q for q in thin(v, 2) if q[1] > 25] or v, 2))
D["land"] = [r for r in land if len(r) > 3]
NB = ("Finland", "Norway", "Sweden", "Estonia", "Latvia", "Lithuania", "Poland", "Belarus", "Ukraine", "Georgia", "Azerbaijan", "Kazakhstan",
      "Mongolia", "China", "North Korea", "South Korea", "Japan", "United States of America", "Turkey", "Armenia", "Iran", "Turkmenistan",
      "Uzbekistan", "Kyrgyzstan", "Moldova", "Romania", "Denmark", "Germany", "Canada")
D["neighbours"] = []
for g, a in ne.layer("countries"):
    if g and a["ADMIN"] in NB:
        rings = [v for part in g[1] if len(part) > 5 and keep(part) for v in variants(part)]
        D["neighbours"].append({"name": a["NAME"], "rings": [ne.rounded(thin(r, 2), 2) for r in rings]})
# island coast north of the Arctic Circle, and the city-list places on those islands (ring edges minus the 180-degree seam)
_tot = _north = 0.0
for k, r in enumerate(R["rings"]):
    if k == R["main_ring"]: continue
    for a, b in zip(r[:-1], r[1:]):
        if abs(a[0] - 180) < 1e-3 and abs(b[0] - 180) < 1e-3: continue
        L = ne.length_km([a, b]); _tot += L; _north += L if (a[1] + b[1]) / 2 >= 66.5636 else 0
D["island_north_share"] = round(_north / _tot, 4)
_isl = [c for c in R["cities"] if c["lat"] >= 66.5636 and any(ne.inside(r, np.array([c["lon"]]), np.array([c["lat"]]))[0] for k, r in enumerate(R["rings"]) if k != R["main_ring"])]
D["island_arctic_places"] = len(_isl); D["island_arctic_pop"] = sum(c["pop_max"] for c in _isl)
D["cum_moscow"] = next(v for x, v, n in R["cumulative"] if n == "Moscow")
D["arctic_circle"] = 66.5636
(H / "data.json").write_text(json.dumps(D, separators=(",", ":"), ensure_ascii=False))
print("data.json", round((H / "data.json").stat().st_size / 1e6, 2), "MB; land rings", len(D["land"]), "cities drawn", len(D["cities"]))
print("ports", [(p["label"], p["lat"], p["from_moscow_km"]) for p in D["ports"]], "Moscow-Vladivostok", D["moscow"]["to_vladivostok_km"], "Marseille", D["marseille_lat"])
