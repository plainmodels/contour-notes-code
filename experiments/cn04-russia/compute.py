"""cn04: how long is Russia's coast, where does it run, and how much of it is near the people? Natural Earth only. -> results.json

Coast: every edge of Natural Earth's 1:50m Russia polygons that is not a land border (an edge is a border when both of its
vertices lie within 0.02 degrees of a neighbouring country's vertex) and not the artificial cut along the 180th meridian
(edges whose two ends both sit on +-180). Longitudes west of 180 (eastern Chukotka, part of Wrangel Island) are unwrapped
to 180-191 so the country is one continuous shape. The Crimea polygon, which Natural Earth's default edition attributes to
Russia, is left out: it is internationally recognised as part of Ukraine. Its places are left out of the city list too.
Lengths: great-circle (haversine) sums, sphere R = 6371.0088 km.
Coastline paradox: the same coast walked with dividers (Richardson's method) of 5 to 200 km.
Seas: each coast vertex is assigned to a sea by hand-drawn longitude/latitude boxes (approximate boundaries, see SEAS).
Distances (land grid, cities, coast near cities): unit vectors on the sphere, nearest densified coast point (spacing
<= 1 km), so distances are true great-circle distances and the 180th meridian needs no special case.
Cities: Natural Earth 1:10m populated places, adm0name 'Russia', pop_max (metropolitan estimate, not a census).
"""
import json, math, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib")); import ne
HERE = pathlib.Path(__file__).resolve().parent; R = ne.R; ARCTIC = 66.5636          # Arctic Circle, epoch 2026 (66 deg 33' 49")
out = {}

# ---------- geometry ----------
def is_crimea(ring):
    a = np.array(ring); return 32.4 < a[:, 0].min() and a[:, 0].max() < 36.7 and 44.3 < a[:, 1].min() and a[:, 1].max() < 46.3
ru_geom, ru_attr = ne.country("Russia")
rings_raw = [r for r in ru_geom[1] if not is_crimea(r)]
crimea = [r for r in ru_geom[1] if is_crimea(r)]
assert len(crimea) == 1
def unwrap(x): return x + 360.0 if x < 0 else x
nb = np.array([q for g, a in ne.layer("countries") if g and a["ADMIN"] != "Russia" for r in g[1] for q in r
               if (q[1] > 38 and (q[0] > 15 or q[0] < -160))])
nb = np.vstack([nb, np.array(crimea[0])])                    # the Perekop isthmus is a border, Crimea's coast is not ours
def border_flags(ring):
    a = np.array(ring); f = np.zeros(len(a), bool)
    for i in range(0, len(a), 500):
        blk = a[i:i + 500]; d = np.min(np.hypot(blk[:, None, 0] - nb[None, :, 0], blk[:, None, 1] - nb[None, :, 1]), axis=1); f[i:i + 500] = d < 0.02
    return f
def hav(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1]); dl = math.radians(b[0] - a[0])
    return 2 * R * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))
coast, rings, ring_len = [], [], []                          # coast: list of (polyline unwrapped, ring index, island?)
main_idx = max(range(len(rings_raw)), key=lambda i: len(rings_raw[i]))
for k, ring in enumerate(rings_raw):
    fl = border_flags(ring); n = len(ring)
    anti = [abs(abs(x) - 180) < 1e-6 for x, y in ring]
    edge_ok = [not (fl[i] and fl[i + 1]) and not (anti[i] and anti[i + 1]) for i in range(n - 1)]
    U = [(unwrap(x), y) for x, y in ring]; rings.append(U)
    if all(edge_ok): coast.append((U, k)); continue
    s = edge_ok.index(False); order = list(range(s, n - 1)) + list(range(0, s))      # start on a non-coast edge
    cur = []
    for i in order:
        if edge_ok[i]:
            if not cur: cur = [U[i]]
            cur.append(U[i + 1])
        elif cur: coast.append((cur, k)); cur = []
    if cur: coast.append((cur, k))
out["n_rings"] = len(rings); out["crimea_excluded_km2"] = round(ne.poly_area_km2([crimea[0]]))
out["area_km2"] = round(ne.poly_area_km2(rings_raw))
islands = [k for k in range(len(rings)) if k != main_idx]
# Sakhalin is an island; the Caspian shore is a lake shore (landlocked), kept apart from the sea coast
def seg_len(p): return sum(hav(p[i], p[i + 1]) for i in range(len(p) - 1))

# ---------- seas ----------
# (name, test(lon, lat)) in priority order; lon is unwrapped (0-360)
def sea_of(x, y):
    if 44 < x < 55 and y < 48: return "Caspian"
    if 35 < x < 42.5 and y < 47.6: return "Black Sea and Azov"
    if x < 32.5 and y < 61.5: return "Baltic"
    if x < 64 and y >= 61.5: return "Barents and White"        # the White Sea, the Barents, Novaya Zemlya's west side (approx.)
    if y >= 66.0 and x < 100: return "Kara"
    if y >= 66.0 and x < 140: return "Laptev"
    if y >= 66.0 and x < 180: return "East Siberian"
    if y >= 65.7 and x >= 180: return "Chukchi"
    # Pacific side
    if x >= 162.5 or (y >= 60.0 and x >= 165) or (y > 58.5 and x > 163.2): return "Bering"
    if y < 52.2 and x < 142.25: return "Japan"
    kam = np.interp(y, [50.8, 54, 56.5, 58.5, 60.5], [156.65, 158.2, 160.0, 161.9, 163.6])   # Kamchatka's spine
    if 50.8 < y < 60.5 and x > kam: return "Pacific" if y < 55.3 else "Bering"
    if y < 50.9 and x > 155.4 and x < 157.6: return "Pacific"                        # Shumshu and Paramushir, outer side approx.
    if y < 50.9 and x > 145.3:                                                      # the Kuril chain: inner side Okhotsk, outer Pacific
        return "Kurils"
    if y < 46.2 and x > 145.0: return "Kurils"
    return "Okhotsk"
SEA_GROUP = {"Barents and White": "Arctic", "Kara": "Arctic", "Laptev": "Arctic", "East Siberian": "Arctic", "Chukchi": "Arctic",
             "Bering": "Pacific", "Okhotsk": "Pacific", "Japan": "Pacific", "Pacific": "Pacific", "Kurils": "Pacific",
             "Baltic": "Baltic", "Black Sea and Azov": "Black Sea", "Caspian": "Caspian"}
by_sea, by_band, by_lat = {}, {}, {}
BANDS = [(41, 50), (50, 60), (60, ARCTIC), (ARCTIC, 70), (70, 75), (75, 80), (80, 82)]
pieces = []                                                    # coast split into same-sea pieces, for drawing
total = 0.0; island_len = 0.0; arctic_len = 0.0
for p, k in coast:
    cur, cs = [p[0]], None
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]; L = hav(a, b); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2; s = sea_of(mx, my)
        by_sea[s] = by_sea.get(s, 0) + L
        for lo, hi in BANDS:
            if lo <= my < hi: by_band[f"{lo:g}-{hi:g}"] = by_band.get(f"{lo:g}-{hi:g}", 0) + L
        by_lat[int(math.floor(my))] = by_lat.get(int(math.floor(my)), 0) + (L if s != "Caspian" else 0)
        total += L; island_len += L if k != main_idx else 0; arctic_len += L if my >= ARCTIC else 0
        if cs is None: cs = s
        if s != cs: pieces.append((cur, cs, k)); cur, cs = [a], s
        cur.append(b)
    pieces.append((cur, cs, k))
sea_total = total - by_sea.get("Caspian", 0)
out["coast_km_all"] = round(total); out["caspian_km"] = round(by_sea.get("Caspian", 0)); out["coast_km"] = round(sea_total)
out["by_sea_km"] = {k: round(v) for k, v in sorted(by_sea.items(), key=lambda kv: -kv[1])}
out["by_group_km"] = {}
for k, v in by_sea.items(): out["by_group_km"][SEA_GROUP[k]] = out["by_group_km"].get(SEA_GROUP[k], 0) + round(v)
out["by_band_km"] = {k: round(v) for k, v in by_band.items()}
out["by_lat_km"] = {str(k): round(v) for k, v in sorted(by_lat.items())}
arctic_sea = sum(L for p, k in coast for L, my, s in
                 [(hav(p[i], p[i + 1]), (p[i][1] + p[i + 1][1]) / 2, sea_of((p[i][0] + p[i + 1][0]) / 2, (p[i][1] + p[i + 1][1]) / 2)) for i in range(len(p) - 1)]
                 if my >= ARCTIC and s != "Caspian")
out["north_of_arctic_circle_km"] = round(arctic_sea); out["north_of_arctic_circle_share"] = round(arctic_sea / sea_total, 4)
isl_sea = sum(seg_len(p) for p, k in coast if k != main_idx) - 0   # Caspian has no islands at this scale
out["island_coast_km"] = round(isl_sea); out["island_coast_share"] = round(isl_sea / sea_total, 4)
out["mainland_coast_km"] = round(sea_total - isl_sea)

# ---------- coastline paradox: dividers ----------
def densify(p, step=0.25):
    o = [p[0]]
    for a, b in zip(p[:-1], p[1:]):
        L = hav(a, b); n = max(1, int(math.ceil(L / step)))
        for j in range(1, n + 1): o.append((a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n))
    return o
def divider(p, r):
    """Walk polyline p with a pair of dividers opened to r km; returns (length, vertices of the walk)."""
    d = densify(p, min(0.25, r / 40)); anchor = d[0]; walk = [anchor]; n = 0
    for q in d[1:]:
        if hav(anchor, q) >= r: anchor = q; walk.append(q); n += 1
    rest = hav(anchor, d[-1]); walk.append(d[-1])
    return n * r + rest, walk
sea_lines = [(p, k) for p, k in coast if not any(sea_of(x, y) == "Caspian" for x, y in p[1:-1:max(1, len(p) // 5)])]
assert abs(sum(seg_len(p) for p, k in sea_lines) - sea_total) / sea_total < 0.02, "Caspian split check"
RULERS = [5, 10, 25, 50, 100, 200]
out["divider"] = []
for r in RULERS:
    L = sum(divider(p, r)[0] for p, k in sea_lines); out["divider"].append({"ruler_km": r, "length_km": round(L)})
    print("ruler", r, "km ->", round(L), "km")
out["divider_ruler_vs_map"] = round(out["divider"][-2]["length_km"] / sea_total, 4)
# the walk with a 100 km ruler, kept for the map of the Kola Peninsula and the White Sea
KOLA = (28.0, 63.5, 46.0, 70.5)
def in_box(p, B): return any(B[0] <= x <= B[2] and B[1] <= y <= B[3] for x, y in p)
def clip_runs(p, B):
    runs, cur = [], []
    for q in p:
        if B[0] <= q[0] <= B[2] and B[1] <= q[1] <= B[3]: cur.append(q)
        elif cur: runs.append(cur); cur = []
    if cur: runs.append(cur)
    return [r for r in runs if len(r) > 1]
kola_main = [r for p, k in sea_lines if k == main_idx and in_box(p, KOLA) for r in clip_runs(p, KOLA)]
kola_main = [max(kola_main, key=seg_len)]                   # one continuous stretch: Norwegian border to the White Sea
out["kola_lines"] = [ne.rounded(p) for p in kola_main]
out["kola_walk"] = {}
for r in (25, 100):
    out["kola_walk"][str(r)] = [ne.rounded(divider(p, r)[1]) for p in kola_main]
# length of the mainland coast from the Norwegian border to the White Sea's Onega mouth: the clipped piece in the box
out["kola_ends"] = [ne.rounded([kola_main[0][0]])[0], ne.rounded([kola_main[0][-1]])[0]]
out["kola_box_ruler100_km"] = round(sum(divider(p, 100)[0] for p in kola_main))
out["kola_box_ruler25_km"] = round(sum(divider(p, 25)[0] for p in kola_main))
out["kola_box_full_km"] = round(sum(seg_len(p) for p in kola_main))

# ---------- unit-vector distance machinery ----------
def xyz(lon, lat):
    lo, la = np.radians(lon), np.radians(lat); return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
def nearest_km(Q, T, chunk=4000):
    """Great-circle distance (km) from each row of Q (n x 3 unit vectors) to the nearest row of T, and its index."""
    best = np.empty(len(Q)); idx = np.empty(len(Q), int); TT = T.T.astype(np.float32)
    for i in range(0, len(Q), chunk):
        dots = Q[i:i + chunk].astype(np.float32) @ TT; j = dots.argmax(1); idx[i:i + chunk] = j
        best[i:i + chunk] = np.arccos(np.clip(np.einsum("ij,ij->i", Q[i:i + chunk], T[j]), -1, 1)) * R
    return best, idx
def dense_pts(lines, step=1.0):
    pts, tag = [], []
    for li, p in enumerate(lines):
        d = densify(p, step); pts += d; tag += [li] * len(d)
    return np.array(pts), np.array(tag)
SEA_LINES = [p for p, k in sea_lines]
CP, CT = dense_pts(SEA_LINES, 1.0); CX = xyz(CP[:, 0], CP[:, 1])
print("coast points", len(CP))

# ---------- the land: how far is Russia from the sea? ----------
step_lat, step_lon = 0.1, 0.2
lat = np.arange(41.1, 82.0, step_lat) + step_lat / 2; lon = np.arange(19.6, 190.5, step_lon) + step_lon / 2
LON, LAT = np.meshgrid(lon, lat)
cell = (R ** 2) * math.radians(step_lon) * (np.sin(np.radians(LAT + step_lat / 2)) - np.sin(np.radians(LAT - step_lat / 2)))
IN = np.zeros(LON.shape, bool)
for U in rings:
    a = np.array(U); m = (LON >= a[:, 0].min() - 0.3) & (LON <= a[:, 0].max() + 0.3) & (LAT >= a[:, 1].min() - 0.2) & (LAT <= a[:, 1].max() + 0.2)
    if m.any(): IN[m] ^= ne.inside(U, LON[m], LAT[m])
land_area = float(cell[IN].sum()); out["grid_area_km2"] = round(land_area)
GX = xyz(LON[IN], LAT[IN]); GD, _ = nearest_km(GX, CX)
out["land_within_km"] = {str(km): round(float(cell[IN][GD <= km].sum() / land_area), 4) for km in (10, 50, 100, 200, 500, 1000)}
far = int(GD.argmax()); out["farthest_from_sea"] = {"lon": round(float(LON[IN][far]), 2), "lat": round(float(LAT[IN][far]), 2), "km": round(float(GD[far]))}
out["land_north_of_arctic_share"] = round(float(cell[IN & (LAT >= ARCTIC)].sum() / land_area), 4)
# a coarse raster of distance-to-sea for the map (0.5 x 1.0 degree cells, mean distance)
DIST = np.full(LON.shape, np.nan); DIST[IN] = GD
ry, rx = 5, 5
H2, W2 = DIST.shape[0] // ry, DIST.shape[1] // rx
blk = DIST[:H2 * ry, :W2 * rx].reshape(H2, ry, W2, rx)
with np.errstate(all="ignore"):
    frac = np.isfinite(blk).mean(axis=(1, 3)); mean = np.nanmean(blk, axis=(1, 3))
out["dist_raster"] = {"lon0": float(lon[0] - step_lon / 2), "lat0": float(lat[0] - step_lat / 2), "dlon": step_lon * rx, "dlat": step_lat * ry,
                      "rows": [[(None if frac[i, j] < 0.5 else int(round(mean[i, j]))) for j in range(W2)] for i in range(H2)]}
print("grid", round(land_area), "km2 vs polygon", out["area_km2"], "farthest", out["farthest_from_sea"], "within", out["land_within_km"])

# ---------- cities ----------
crimea_ring = crimea[0]
cities = []
dropped = []
for c in ne.places("Russia"):
    if ne.inside(crimea_ring, np.array([c["lon"]]), np.array([c["lat"]]))[0]: continue
    if c["name"] == "Nakhodka" and c["lat"] > 60:            # Natural Earth error: a Yamal settlement carrying the Primorye port's 159,551
        dropped.append({"name": c["name"], "lon": c["lon"], "lat": c["lat"], "pop_max": c["pop_max"], "why": "duplicate of the Primorye city's population"}); continue
    cities.append({"name": c["name"].replace("  ", " "), "lon": round(unwrap(c["lon"]), 3), "lat": round(c["lat"], 3), "pop_max": max(0, int(c["pop_max"]))})
out["dropped_places"] = dropped
d, ix = nearest_km(xyz(np.array([c["lon"] for c in cities]), np.array([c["lat"] for c in cities])), CX)
for c, x, j in zip(cities, d, ix): c["sea_km"] = round(float(x), 1); c["sea"] = sea_of(*CP[j])
cities.sort(key=lambda c: -c["pop_max"]); P = sum(c["pop_max"] for c in cities)
out["cities_total"] = len(cities); out["cities_pop_total"] = P; out["crimea_places_excluded"] = len(ne.places("Russia")) - len(cities) - len(dropped)
out["city_pop_within_km"] = {str(km): round(sum(c["pop_max"] for c in cities if c["sea_km"] <= km) / P, 4) for km in (10, 25, 50, 100, 200, 500, 1000)}
acc, cum = 0, []
for c in sorted(cities, key=lambda c: c["sea_km"]): acc += c["pop_max"]; cum.append([c["sea_km"], round(acc / P, 4), c["name"]])
out["cumulative"] = cum
out["city_pop_by_nearest_group"] = {}
for c in cities: g = SEA_GROUP[c["sea"]]; out["city_pop_by_nearest_group"][g] = out["city_pop_by_nearest_group"].get(g, 0) + c["pop_max"]
out["city_pop_by_nearest_group"] = {k: round(v / P, 4) for k, v in out["city_pop_by_nearest_group"].items()}
big = [c for c in cities if c["pop_max"] >= 100000]; out["big_cities"] = len(big)
out["big_city_median_sea_km"] = round(float(np.median([c["sea_km"] for c in big])))
out["big_cities_within_50"] = [c["name"] for c in big if c["sea_km"] <= 50]
out["cities_north_of_arctic"] = [{"name": c["name"], "pop_max": c["pop_max"], "lat": c["lat"]} for c in cities if c["lat"] >= ARCTIC]
out["city_pop_north_of_arctic_share"] = round(sum(c["pop_max"] for c in cities if c["lat"] >= ARCTIC) / P, 4)

# ---------- coast near cities ----------
BX = xyz(np.array([c["lon"] for c in big]), np.array([c["lat"] for c in big]))
CD, CI = nearest_km(CX, BX)
seg = np.array([hav(CP[i], CP[i + 1]) if CT[i] == CT[i + 1] else 0.0 for i in range(len(CP) - 1)] + [0.0])
sea_pt = np.array([sea_of(x, y) for x, y in CP])
out["near_city"] = {}
for km in (25, 50, 100):
    m = CD <= km; L = float(seg[m].sum())
    out["near_city"][str(km)] = {"km": round(L), "share": round(L / float(seg.sum()), 4),
                                 "by_sea": {s: round(float(seg[m & (sea_pt == s)].sum())) for s in sorted(set(sea_pt[m]))}}
# which big cities own that coast (50 km)
own = {}
for i in np.where(CD <= 50)[0]: own[big[CI[i]]["name"]] = own.get(big[CI[i]]["name"], 0) + seg[i]
out["near_city_owners_50"] = sorted([{"name": k, "coast_km": round(v), "pop_max": next(c["pop_max"] for c in big if c["name"] == k),
                                      "sea": sea_of(next(c["lon"] for c in big if c["name"] == k), next(c["lat"] for c in big if c["name"] == k))} for k, v in own.items()], key=lambda r: -r["coast_km"])
# polylines of the near-city coast (50 km) for the map
near_lines, cur = [], []
for i in range(len(CP)):
    if CD[i] <= 50 and (not cur or CT[i] == CT[i - 1]): cur.append(CP[i].tolist())
    else:
        if len(cur) > 1: near_lines.append(cur)
        cur = [CP[i].tolist()] if CD[i] <= 50 else []
if len(cur) > 1: near_lines.append(cur)
out["near_lines"] = [ne.rounded(p[::3] + [p[-1]]) for p in near_lines]

# ---------- for drawing ----------
out["rings"] = [ne.rounded(U, 3) for U in rings]; out["main_ring"] = main_idx
out["crimea"] = ne.rounded(crimea[0], 3)
out["pieces"] = [{"sea": s, "pts": ne.rounded(p, 3)} for p, s, k in pieces if len(p) > 1]
out["cities"] = cities
json.dump(out, open(HERE / "results.json", "w"))
print("coast (sea) km", out["coast_km"], "caspian", out["caspian_km"], "all", out["coast_km_all"])
print("by sea", out["by_sea_km"]); print("by group", out["by_group_km"]); print("by band", out["by_band_km"])
print("north of Arctic Circle", out["north_of_arctic_circle_share"], "islands", out["island_coast_share"], "mainland", out["mainland_coast_km"])
print("divider", out["divider"]); print("kola", out["kola_box_full_km"], out["kola_box_ruler25_km"], out["kola_box_ruler100_km"], out["kola_ends"])
print("cities", len(cities), "excluded", out["crimea_places_excluded"], "pop within", out["city_pop_within_km"], "big", len(big), "median sea km", out["big_city_median_sea_km"])
print("near city", {k: (v["km"], v["share"]) for k, v in out["near_city"].items()}); print(out["near_city"]["50"]["by_sea"])
print("owners", [(r["name"], r["coast_km"]) for r in out["near_city_owners_50"]])
print("nearest group", out["city_pop_by_nearest_group"]); print("arctic cities", out["cities_north_of_arctic"], out["city_pop_north_of_arctic_share"])
print([(c["name"], c["pop_max"], c["sea_km"]) for c in cities[:25]])
