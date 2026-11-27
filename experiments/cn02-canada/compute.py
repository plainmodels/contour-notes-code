"""cn02: how close Canada's people live to the United States. Natural Earth only. -> results.json

Border: the shared edge of Natural Earth's 1:50m outlines of Canada and the United States (vertices common to both
polygons, so the line runs through the Great Lakes and the St Lawrence where the real boundary does). It stops at the
coasts: the sea boundaries (Juan de Fuca, Gulf of Maine) are not in the land polygons. Split into the southern border
(with the lower 48 states) and the Alaska border (east of Alaska, west of 129.5 W).
Grid: 0.05 degree cells over Canada's bounding box (about 1.5 million cells), each with its true area on a sphere
(R = 6371.0088 km). Inside test: scanline even-odd fill against all of Canada's rings (mainland and islands).
Distance: great-circle distance to the border line, densified to points about 1 km apart (unit vectors, nearest by dot
product), so every distance is exact to about half a kilometre.
Cities: Natural Earth 1:10m populated places in Canada; pop_max is a metropolitan estimate, not a census, and some
neighbouring places overlap (Toronto, Mississauga, Brampton...). Shares are shares of that list.
Same method for Russia east of 60 E (roughly the Urals): distance to Russia's land border with Kazakhstan, Mongolia,
China and North Korea, its warm southern edge.
"""
import json, math, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib")); import ne
HERE = pathlib.Path(__file__).resolve().parent; R = ne.R

def shared_runs(ga, gb_list, tol=1e-6):
    """Runs of consecutive vertices of polygon ga that are also vertices of any polygon in gb_list -> list of polylines."""
    B = np.array([q for g in gb_list for r in g[1] for q in r]); keys = {(round(x, 6), round(y, 6)) for x, y in B}
    runs = []
    for r in ga[1]:
        cur = []
        for x, y in r:
            if (round(x, 6), round(y, 6)) in keys: cur.append((x, y))
            else:
                if len(cur) > 1: runs.append(cur)
                cur = []
        if len(cur) > 1: runs.append(cur)
    return runs

def densify(lines, step_km=1.0):
    out = []
    for l in lines:
        for (ax, ay), (bx, by) in zip(l[:-1], l[1:]):
            n = max(1, int(math.ceil(ne.length_km([(ax, ay), (bx, by)]) / step_km)))
            for k in range(n): out.append((ax + (bx - ax) * k / n, ay + (by - ay) * k / n))
        out.append(l[-1])
    return np.array(out)

def unit(lon, lat):
    lo, la = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], axis=-1)

def gc_dist(lon, lat, pts, chunk=1500):
    """Great-circle km from each (lon, lat) to the nearest of pts (N x 2)."""
    P = unit(pts[:, 0], pts[:, 1]).T.astype(np.float64); Q = unit(np.asarray(lon, float), np.asarray(lat, float)); out = np.empty(len(Q))
    for i in range(0, len(Q), chunk):
        dots = Q[i:i + chunk] @ P; out[i:i + chunk] = R * np.arccos(np.clip(dots.max(axis=1), -1, 1))
    return out

def scan_inside(rings, lon, lat):
    """Even-odd inside test on a regular grid (lon, lat = 1-D cell-centre arrays) -> bool[len(lat), len(lon)]."""
    E = []
    for r in rings:
        a = np.asarray(r); E.append(np.hstack([a[:-1], a[1:]]))
        if not np.allclose(a[0], a[-1]): E.append(np.array([[*a[-1], *a[0]]]))
    E = np.vstack(E); E = E[E[:, 1] != E[:, 3]]; y0 = np.minimum(E[:, 1], E[:, 3]); y1 = np.maximum(E[:, 1], E[:, 3])
    M = np.zeros((len(lat), len(lon)), bool); step = lon[1] - lon[0]; x0 = lon[0]
    for j, y in enumerate(lat):
        e = E[(y0 <= y) & (y1 > y)]
        if not len(e): continue
        xs = np.sort(e[:, 0] + (y - e[:, 1]) * (e[:, 2] - e[:, 0]) / (e[:, 3] - e[:, 1]))
        par = np.zeros(len(lon) + 1, int)
        for a, b in zip(xs[0::2], xs[1::2]):
            i0 = int(np.ceil((a - x0) / step)); i1 = int(np.floor((b - x0) / step)) + 1
            i0 = max(i0, 0); i1 = min(i1, len(lon))
            if i1 > i0: par[i0] += 1; par[i1] -= 1
        M[j] = np.cumsum(par)[:-1] % 2 == 1
    return M

def grid(bbox, step):
    lon = np.arange(bbox[0], bbox[2], step) + step / 2; lat = np.arange(bbox[1], bbox[3], step) + step / 2
    LON, LAT = np.meshgrid(lon, lat); area = (R ** 2) * math.radians(step) * (np.sin(np.radians(LAT + step / 2)) - np.sin(np.radians(LAT - step / 2)))
    return lon, lat, LON, LAT, area

BANDS = (50, 100, 160, 200, 300, 500, 1000)
res = {"method": __doc__.strip()}

# ---------------- Canada ----------------
cg, ca_attr = ne.country("Canada"); ug, _ = ne.country("United States of America")
runs = shared_runs(cg, [ug])
south = [r for r in runs if max(x for x, y in r) > -129.5 and max(y for x, y in r) < 50]
alaska = [r for r in runs if r not in south]
res["border_km"] = {"south": round(sum(ne.length_km(r) for r in south)), "alaska": round(sum(ne.length_km(r) for r in alaska))}
Ps, Pa = densify(south), densify(alaska); Pall = np.vstack([Ps, Pa])
STEP = 0.05; lon, lat, LON, LAT, AREA = grid((-141.05, 41.6, -52.55, 83.15), STEP)
IN = scan_inside(cg[1], lon, lat); total = float(AREA[IN].sum())
res["canada_area_grid_km2"] = round(total); res["canada_area_poly_km2"] = round(ne.poly_area_km2(cg[1]))
idx = np.nonzero(IN); clon, clat, carea = LON[idx], LAT[idx], AREA[idx]
near = clat < 62.5                                           # every cell north of this is > 1,400 km from the southern border
Ds = np.full(len(clon), 9999.0); Ds[near] = gc_dist(clon[near], clat[near], Ps)
Da = gc_dist(clon, clat, Pa); Dall = np.minimum(Ds, Da)
res["land_south"] = {str(k): round(float(carea[Ds <= k].sum()) / total, 4) for k in BANDS}
res["land_any"] = {str(k): round(float(carea[Dall <= k].sum()) / total, 4) for k in BANDS}
res["land_south_km2"] = {str(k): round(float(carea[Ds <= k].sum())) for k in BANDS}
res["land_south_of_49"] = round(float(carea[clat < 49].sum()) / total, 4)
res["land_south_of_49_km2"] = round(float(carea[clat < 49].sum()))
# land curve (share of land against distance from the southern border), for drawing
res["land_curve"] = [[k, round(float(carea[Ds <= k].sum()) / total, 4)] for k in range(0, 1501, 25)]
# coarse mask of the 160 km band for the map: 0.25-degree cells mostly within 160 km of the southern border
cities = []
for c in ne.places("Canada"):
    d_s = float(gc_dist([c["lon"]], [c["lat"]], Ps)[0]); d_a = float(gc_dist([c["lon"]], [c["lat"]], Pa)[0])
    cities.append({"name": c["name"], "adm1": c["adm1name"], "lon": round(c["lon"], 3), "lat": round(c["lat"], 3), "pop_max": int(c["pop_max"]),
                   "dist_km": round(d_s, 1), "dist_alaska_km": round(d_a, 1)})
cities.sort(key=lambda c: -c["pop_max"]); P = sum(c["pop_max"] for c in cities)
res["cities"] = cities; res["cities_total"] = len(cities); res["cities_pop_total"] = P
res["ne_pop_est"] = ca_attr["POP_EST"]; res["ne_pop_year"] = ca_attr["POP_YEAR"]
res["pop_south"] = {str(k): round(sum(c["pop_max"] for c in cities if c["dist_km"] <= k) / P, 4) for k in BANDS}
res["pop_any"] = {str(k): round(sum(c["pop_max"] for c in cities if min(c["dist_km"], c["dist_alaska_km"]) <= k) / P, 4) for k in BANDS}
res["n_south"] = {str(k): sum(1 for c in cities if c["dist_km"] <= k) for k in BANDS}
pts = sorted((c["dist_km"], c["pop_max"], c["name"]) for c in cities); acc, cum = 0, []
for d, p, n in pts: acc += p; cum.append([round(d, 1), round(acc / P, 4), n])
res["cumulative"] = cum
res["dist_for_share"] = {str(s): next(d for d, v, n in cum if v >= s) for s in (0.5, 0.66, 0.75, 0.8, 0.9, 0.95, 0.99)}
res["pop_south_of_49"] = round(sum(c["pop_max"] for c in cities if c["lat"] < 49) / P, 4)
seattle = next(c for c in ne.places("United States of America") if c["name"] == "Seattle"); res["seattle_lat"] = round(seattle["lat"], 3)
res["pop_south_of_seattle"] = round(sum(c["pop_max"] for c in cities if c["lat"] < seattle["lat"]) / P, 4)
res["pop_weighted_lat"] = round(sum(c["pop_max"] * c["lat"] for c in cities) / P, 2)
res["n_cities_north_of_60"] = sum(1 for c in cities if c["lat"] >= 60); res["pop_north_of_60"] = round(sum(c["pop_max"] for c in cities if c["lat"] >= 60) / P, 4)
res["land_north_of_60"] = round(float(carea[clat >= 60].sum()) / total, 4)
# cross-check: cell distances by the shared helper (local equirectangular per segment) on a sample
rng = np.random.default_rng(1); s = rng.choice(np.nonzero(Ds < 400)[0], 2000, replace=False)
chk = ne.dist_km(clon[s], clat[s], [np.array(r) for r in south]); res["check_max_abs_km"] = round(float(np.max(np.abs(chk - Ds[s]))), 2)

# map layers
BB = (-150.0, 35.0, -45.0, 84.0)
def in_bb(parts, bb=BB): return any(bb[0] <= x <= bb[2] and bb[1] <= y <= bb[3] for part in parts for x, y in part[::5])
res["outline_rings"] = [ne.rounded(r[::2] if len(r) > 400 else r, 2) for r in cg[1] if len(r) > 6]
res["border_south"] = [ne.rounded(r, 3) for r in south]; res["border_alaska"] = [ne.rounded(r, 3) for r in alaska]
res["land"] = [ne.rounded(part[::3], 2) for g, a in ne.layer("land") if g and in_bb(g[1]) for part in g[1] if len(part) > 10]
res["neighbours"] = [{"name": a["NAME"], "rings": [ne.rounded(part[::2], 2) for part in g[1] if len(part) > 6]} for g, a in ne.layer("countries")
                     if a["ADMIN"] in ("United States of America", "Greenland", "Mexico")]
# distance raster for drawing the bands: 0.25-degree cells, value = distance (km) of the cell centre, -1 outside Canada
c_lon = np.arange(-141.0, -52.5, 0.25) + 0.125; c_lat = np.arange(41.5, 62.5, 0.25) + 0.125
CL, CT = np.meshgrid(c_lon, c_lat); CIN = scan_inside(cg[1], c_lon, c_lat)
cd = np.full(CL.shape, -1.0); cd[CIN] = gc_dist(CL[CIN], CT[CIN], Ps)
res["raster"] = {"lon0": -141.0, "lat0": 41.5, "step": 0.25, "nx": len(c_lon), "ny": len(c_lat), "d": [[int(round(v)) for v in row] for row in cd]}

# ---------------- Russia east of 60 E, same method ----------------
rg, ru_attr = ne.country("Russia"); nbs = [ne.country(n)[0] for n in ("Kazakhstan", "Mongolia", "China", "North Korea")]
rruns = shared_runs(rg, nbs); Pr = densify(rruns)
res["ru_border_km"] = round(sum(ne.length_km(r) for r in rruns))
lon2, lat2, LON2, LAT2, AREA2 = grid((60.0, 41.0, 180.0, 82.0), STEP)
rin = scan_inside([r for r in rg[1] if min(x for x, y in r) >= -1e-9], lon2, lat2)  # eastern-hemisphere rings
rin &= LON2 > 60
idx2 = np.nonzero(rin); rlon, rlat, rarea = LON2[idx2], LAT2[idx2], AREA2[idx2]
west = sum(ne.poly_area_km2([r]) for r in rg[1] if max(x for x, y in r) < 0)           # Chukotka beyond 180 (far from the southern border)
rtot = float(rarea.sum()) + west; res["ru_east_area_km2"] = round(rtot); res["ru_beyond_180_km2"] = round(west)
nr = rlat < 66; Dr = np.full(len(rlon), 9999.0); Dr[nr] = gc_dist(rlon[nr], rlat[nr], Pr)
res["ru_land"] = {str(k): round(float(rarea[Dr <= k].sum()) / rtot, 4) for k in BANDS}
rc = []
for c in ne.places("Russia"):
    if c["lon"] < 60: continue
    rc.append({"name": c["name"], "lon": round(c["lon"], 3), "lat": round(c["lat"], 3), "pop_max": int(c["pop_max"]), "dist_km": round(float(gc_dist([c["lon"]], [c["lat"]], Pr)[0]), 1)})
rc.sort(key=lambda c: -c["pop_max"]); RP = sum(c["pop_max"] for c in rc)
res["ru_cities"] = rc; res["ru_cities_total"] = len(rc); res["ru_cities_pop_total"] = RP
res["ru_pop"] = {str(k): round(sum(c["pop_max"] for c in rc if c["dist_km"] <= k) / RP, 4) for k in BANDS}
racc, rcum = 0, []
for d, p, n in sorted((c["dist_km"], c["pop_max"], c["name"]) for c in rc): racc += p; rcum.append([round(d, 1), round(racc / RP, 4), n])
res["ru_cumulative"] = rcum
allru = ne.places("Russia"); res["ru_all_pop_weighted_lat"] = round(sum(c["pop_max"] * c["lat"] for c in allru) / sum(c["pop_max"] for c in allru), 2)
res["ru_east_pop_weighted_lat"] = round(sum(c["pop_max"] * c["lat"] for c in rc) / RP, 2)
res["ru_border"] = [ne.rounded(r, 2) for r in rruns]
res["ru_outline"] = [ne.rounded(r[::3], 2) for r in rg[1] if min(x for x, y in r) >= -1e-9 and len(r) > 30 and max(x for x, y in r) > 60]
res["ru_neighbours"] = [{"name": a["NAME"], "rings": [ne.rounded(part[::2], 2) for part in g[1] if len(part) > 6]} for g, a in ne.layer("countries")
                        if a["ADMIN"] in ("Kazakhstan", "Mongolia", "China", "North Korea", "Japan", "South Korea", "Uzbekistan", "Kyrgyzstan", "Turkmenistan")]
res["ru_land_layer"] = [ne.rounded(part[::3], 2) for g, a in ne.layer("land") if g and in_bb(g[1], (40, 30, 180, 82)) for part in g[1] if len(part) > 10 and max(x for x, y in part) > 40]

json.dump(res, open(HERE / "results.json", "w"), ensure_ascii=False)
print("border km", res["border_km"], "check", res["check_max_abs_km"]); print("Canada area grid", res["canada_area_grid_km2"], "poly", res["canada_area_poly_km2"])
print("land south", res["land_south"]); print("land any", res["land_any"]); print("pop south", res["pop_south"]); print("pop any", res["pop_any"]); print("n south", res["n_south"])
print("dist for share", res["dist_for_share"]); print("south of 49: land", res["land_south_of_49"], "pop", res["pop_south_of_49"], "south of Seattle", res["pop_south_of_seattle"], res["seattle_lat"])
print("pop-weighted lat", res["pop_weighted_lat"], "north of 60: land", res["land_north_of_60"], "pop", res["pop_north_of_60"], res["n_cities_north_of_60"])
print("cities", res["cities_total"], P, "NE POP_EST", res["ne_pop_est"])
print("RU border", res["ru_border_km"], "area east", res["ru_east_area_km2"], "land", res["ru_land"], "pop", res["ru_pop"], "n", len(rc), RP)
print("RU lat all", res["ru_all_pop_weighted_lat"], "east", res["ru_east_pop_weighted_lat"])
print([(c["name"], c["pop_max"], c["dist_km"]) for c in cities[:20]]); print([(c["name"], c["pop_max"], c["dist_km"]) for c in rc[:15]])
