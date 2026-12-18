"""cn05 Chile: the original computation. Natural Earth 1:50m countries/rivers, 1:10m populated places (contour/data/naturalearth).

    .venv/bin/python contour/experiments/cn05-chile/compute.py      -> results.json (same folder)

What it measures
  1. Chile's continental territory (all 1:50m rings except the far Pacific islands: Easter Island, Juan Fernandez),
     its spherical area, its northernmost and southernmost points, the straight (great-circle) distance between them,
     the north-south extent along a meridian, and an along-axis length (a centre line through the midpoints of
     east-west slices every 0.05 degrees, smoothed over 1 degree).
  2. A width profile: for every 0.05-degree parallel, the east-west span (westernmost to easternmost Chilean point on that
     parallel, km along the parallel) and the land width (only the parts of the parallel on Chilean land).
  3. The same shape measure for every country: L = the longest straight line inside the country's outline set (max
     great-circle distance between two outline points), A = area, mean width = A / L, ratio = L / mean width = L^2 / A.
     Rings more than 300 km from a country's largest ring are dropped (Easter Island, Svalbard, Hawaii...), the same rule
     for everyone.
  4. Borders and coast in this data: Chile's outline segments shared with Argentina, Bolivia and Peru, and the rest (coast).
  5. A 0.02-degree grid over Chile (true spherical cell areas): land area by latitude band, distance of every cell to the
     coast and to the land border.
  6. Natural Earth populated places in Chile: latitude band, distance to the coast and to the land border.
  7. Great-circle distances for comparisons, and Chile moved by a rigid rotation of the sphere (true shape and size kept)
     onto Europe and onto North America.
"""
import json, math, pathlib, sys, time
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "lib")); import ne
R = ne.R; t0 = time.time()
def hav(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1]); dl = math.radians(b[0] - a[0])
    return 2 * R * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))
def xyz(pts):
    a = np.radians(np.asarray(pts, float)); lo, la = a[:, 0], a[:, 1]
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], 1)
def lonlat(V):
    return np.stack([np.degrees(np.arctan2(V[:, 1], V[:, 0])), np.degrees(np.arcsin(np.clip(V[:, 2], -1, 1)))], 1)
def diameter(pts, cap=2500):
    """Longest great-circle distance between two points of the set (subsampled to `cap` points, then refined)."""
    P = np.asarray(pts, float); step = max(1, len(P) // cap); S = xyz(P[::step]); best, pair = -1, None
    for i in range(0, len(S), 500):
        d = S[i:i + 500] @ S.T; k = np.unravel_index(np.argmin(d), d.shape)
        if -d[k] > best: best, pair = -d[k], (i + k[0], k[1])
    a, b = P[::step][pair[0]], P[::step][pair[1]]
    V = xyz(P)                                    # refine each end against the full point set
    for _ in range(2):
        b = P[np.argmin(V @ xyz([a])[0])]; a = P[np.argmin(V @ xyz([b])[0])]
    return hav(a, b), [round(a[0], 3), round(a[1], 3)], [round(b[0], 3), round(b[1], 3)]
def min_dist_km(r1, r2, cap=400):
    A = xyz(r1[:: max(1, len(r1) // cap)]); B = xyz(r2[:: max(1, len(r2) // cap)])
    return float(np.arccos(np.clip((A @ B.T).max(), -1, 1)) * R)
def keep_rings(rings, km=300):
    """the largest ring, plus every ring within `km` of a ring already kept (chained, so Tierra del Fuego brings Cape Horn)"""
    main = max(rings, key=lambda r: abs(ne.ring_area_km2(r))); kept, todo = [main], [r for r in rings if r is not main]
    grew = True
    while grew:
        grew = False
        for r in list(todo):
            if any(min_dist_km(r, k) <= km for k in kept): kept.append(r); todo.remove(r); grew = True
    return kept

# ---------- 1. Chile's continental territory ----------
geo, att = ne.country("Chile")
far = [r for r in geo[1] if max(x for x, y in r) < -77]           # Easter Island, Robinson Crusoe (Juan Fernandez) etc.
rings = [r for r in geo[1] if max(x for x, y in r) >= -77]
main = max(rings, key=len)
area_all = ne.poly_area_km2(geo[1]); area = ne.poly_area_km2(rings); area_main = ne.poly_area_km2([main])
pts = [p for r in rings for p in r]
north = max(pts, key=lambda p: p[1]); south = min(pts, key=lambda p: p[1]); south_main = min(main, key=lambda p: p[1])
straight = hav(north, south); meridian = math.radians(north[1] - south[1]) * R
diam, da, db = diameter(pts)

# ---------- 2. east-west slices: width profile and centre line ----------
def slice_intervals(lat, rr):
    xs = []
    for r in rr:
        for (a, b), (c, d) in zip(r, list(r[1:]) + [r[0]]):
            if (b > lat) != (d > lat): xs.append(a + (lat - b) * (c - a) / (d - b))
    xs.sort(); return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]
kpar = lambda lat: R * math.cos(math.radians(lat)) * math.pi / 180      # km per degree of longitude
STEP = 0.05
lats = np.round(np.arange(math.ceil(south[1] / STEP) * STEP, north[1], STEP), 3)
prof = []
for la in lats:
    iv = slice_intervals(la, rings)
    if not iv: continue
    w0, w1 = iv[0][0], iv[-1][1]; k = kpar(la)
    ivm = slice_intervals(la, [main])
    prof.append({"lat": float(la), "west": round(w0, 4), "east": round(w1, 4), "span_km": round((w1 - w0) * k, 1),
                 "land_km": round(sum(b - a for a, b in iv) * k, 1), "main_span_km": round((ivm[-1][1] - ivm[0][0]) * k, 1) if ivm else 0.0})
# centre line: midpoints of the spans, running mean over 1 degree (21 slices), then its length
mid = np.array([[(p["west"] + p["east"]) / 2, p["lat"]] for p in prof]); n = 21
sm = np.array([mid[max(0, i - n // 2): i + n // 2 + 1].mean(0) for i in range(len(mid))])
axis = [list(north)] + [list(map(float, q)) for q in sm[::-1]] + [list(south)]    # north to south
axis_len = ne.length_km(axis)
body = [p for p in prof if south[1] + 1 <= p["lat"] <= north[1] - 1]                # drop the first and last degree (the tips)
def stats(key):
    v = sorted(p[key] for p in body); lo = min(body, key=lambda p: p[key]); hi = max(body, key=lambda p: p[key])
    return {"min": lo[key], "min_lat": lo["lat"], "median": v[len(v) // 2], "max": hi[key], "max_lat": hi["lat"], "mean": round(sum(v) / len(v), 1)}
mainland_body = [p for p in body if p["lat"] >= -41.5]                              # north of the Chacao channel: the unbroken mainland
def stats_m(key):
    lo = min(mainland_body, key=lambda p: p[key]); hi = max(mainland_body, key=lambda p: p[key]); v = sorted(p[key] for p in mainland_body)
    return {"min": lo[key], "min_lat": lo["lat"], "median": v[len(v) // 2], "max": hi[key], "max_lat": hi["lat"]}
width = {"span": stats("span_km"), "land": stats("land_km"), "mainland_north_of_41_5": stats_m("span_km")}

# ---------- 3. the same shape measure for every country ----------
shape = []
for g, a in ne.layer("countries"):
    if not g: continue
    if a["SOVEREIGNT"] != a["ADMIN"] or a["TYPE"] == "Indeterminate" or a["ADMIN"] == "Antarctica": continue  # states only: Greenland, Falklands, W. Sahara etc. are left out
    if ne.poly_area_km2(g[1]) < 10000: continue
    kr = keep_rings(g[1]); A = ne.poly_area_km2(kr)
    if A < 10000: continue
    main_share = max(abs(ne.ring_area_km2(r)) for r in kr) / A          # below 0.75: an island group, not one landmass
    L, pa, pb = diameter([p for r in kr for p in r])
    shape.append({"name": a["NAME"], "admin": a["ADMIN"], "type": a["TYPE"], "area_km2": round(A), "L_km": round(L), "mean_width_km": round(A / L, 1),
                  "ratio": round(L * L / A, 2), "main_share": round(main_share, 3), "islands": main_share < 0.75, "a": pa, "b": pb})
shape.sort(key=lambda s: -s["ratio"])

# ---------- 4. borders and coast ----------
key = lambda p: (round(p[0], 6), round(p[1], 6))
nb = {}
for n_ in ("Argentina", "Bolivia", "Peru"):
    gg, _ = ne.country(n_); nb[n_] = set(key(p) for r in gg[1] for p in r)
def classify(r):
    """split ring r into runs of consecutive segments: ('coast'|neighbour, [pts])"""
    segs = []
    for p, q in zip(r, list(r[1:]) + [r[0]]):
        lab = next((n_ for n_, s in nb.items() if key(p) in s and key(q) in s), "coast"); segs.append((lab, p, q))
    runs = []
    for lab, p, q in segs:
        if runs and runs[-1][0] == lab and runs[-1][1][-1] == p: runs[-1][1].append(q)
        else: runs.append([lab, [p, q]])
    return runs
runs = [ru for r in rings for ru in classify(r)]
border = {n_: [ru[1] for ru in runs if ru[0] == n_] for n_ in nb}
coast_lines = [ru[1] for ru in runs if ru[0] == "coast"]
border_km = {n_: round(sum(ne.length_km(l) for l in ls)) for n_, ls in border.items()}
coast_km = round(sum(ne.length_km(l) for l in coast_lines)); coast_main_km = round(sum(ne.length_km(ru[1]) for ru in classify(main) if ru[0] == "coast"))
land_border = [l for ls in border.values() for l in ls]

# ---------- 5. the grid ----------
G = ne.Grid((-76.0, -56.1, -66.2, -17.4), 0.02)
ins = np.zeros(G.LON.shape, bool)
for r in rings: ins |= G.inside(r)
X, Y, Ar = G.LON[ins], G.LAT[ins], G.area[ins]
d_coast = ne.dist_km(X, Y, coast_lines); d_border = ne.dist_km(X, Y, land_border)
grid_area = float(Ar.sum())
far_i = int(np.argmax(d_coast))
BANDS = [(-17.4, -20), (-20, -25), (-25, -30), (-30, -35), (-35, -40), (-40, -45), (-45, -50), (-50, -56.1)]
def band_of(lat): return next(i for i, (a, b) in enumerate(BANDS) if b <= lat <= a)
coast_share = {km: round(float(Ar[d_coast <= km].sum() / grid_area), 4) for km in (25, 50, 100, 150, 200)}
coast_q = {q: round(float(np.percentile(d_coast, q)), 1) for q in (50, 90, 99)}

# ---------- 6. cities ----------
cities = []
for c in ne.places("Chile"):
    if c["lon"] < -77: continue
    dc = float(ne.dist_km(np.array([c["lon"]]), np.array([c["lat"]]), coast_lines)[0]); db_ = float(ne.dist_km(np.array([c["lon"]]), np.array([c["lat"]]), land_border)[0])
    cities.append({"name": c["name"], "lon": round(c["lon"], 4), "lat": round(c["lat"], 4), "pop_max": int(c["pop_max"]), "adm1": c["adm1name"],
                   "coast_km": round(dc, 1), "border_km": round(db_, 1), "band": band_of(c["lat"])})
cities.sort(key=lambda c: -c["pop_max"]); P = sum(c["pop_max"] for c in cities)
bands = []
for i, (a, b) in enumerate(BANDS):
    m = (Y <= a) & (Y > b) if i else (Y <= a + 0.5) & (Y > b)
    cs = [c for c in cities if c["band"] == i]
    bands.append({"from": a, "to": b, "area_km2": round(float(Ar[m].sum())), "area_share": round(float(Ar[m].sum() / grid_area), 4),
                  "n": len(cs), "pop": sum(c["pop_max"] for c in cs), "pop_share": round(sum(c["pop_max"] for c in cs) / P, 4), "names": [c["name"] for c in cs[:6]]})
ZONES = [("north of 32°S", -17.4, -32), ("32–38°S", -32, -38), ("38–44°S", -38, -44), ("south of 44°S", -44, -56.1)]
zones = []
for nm, a, b in ZONES:
    a = 0.0 if a == -17.4 else a                                       # the first zone takes everything to the northern tip
    m = (Y <= a) & (Y > b); cs = [c for c in cities if b < c["lat"] <= a]
    zones.append({"name": nm, "from": a, "to": b, "area_share": round(float(Ar[m].sum() / grid_area), 4), "n": len(cs), "pop_share": round(sum(c["pop_max"] for c in cs) / P, 4)})
# north of 24 S: the boundary of the 1866 and 1874 treaties with Bolivia (the coast north of it was Bolivian, then Peruvian, before 1879)
n24 = Y > -24; c24 = [c for c in cities if c["lat"] > -24]
north24 = {"area_km2": round(float(Ar[n24].sum())), "area_share": round(float(Ar[n24].sum() / grid_area), 4), "meridian_km": round(math.radians(north[1] + 24) * R),
           "pop_share": round(sum(c["pop_max"] for c in c24) / P, 4), "n": len(c24), "names": [c["name"] for c in c24[:6]]}
# the central band around Santiago, 32-38 S
cm = (Y <= -32) & (Y > -38); cc = [c for c in cities if -38 < c["lat"] <= -32]
central = {"area_share": round(float(Ar[cm].sum() / grid_area), 4), "pop_share": round(sum(c["pop_max"] for c in cc) / P, 4), "n": len(cc)}
cum = [[round(c["lat"], 3), 0] for c in sorted(cities, key=lambda c: -c["lat"])]
acc = 0
for row, c in zip(cum, sorted(cities, key=lambda c: -c["lat"])): acc += c["pop_max"]; row[1] = round(acc / P, 4)

# ---------- 7. comparisons: great-circle distances, and Chile moved at true size ----------
def place(nm, adm0):
    c = next(c for c in ne.places(adm0) if c["name"] == nm); return (c["lon"], c["lat"])
pairs = [("Lisbon", "Portugal", "Moscow", "Russia"), ("London", "United Kingdom", "Cairo", "Egypt"), ("Madrid", "Spain", "Moscow", "Russia"),
         ("Los Angeles", "United States of America", "New York", "United States of America"), ("Vancouver", "Canada", "Montréal", "Canada"),
         ("Delhi", "India", "Chennai", "India"), ("Mumbai", "India", "Kolkata", "India"), ("Santiago", "Chile", "Buenos Aires", "Argentina")]
dists = []
for a, aa, b, bb in pairs:
    try: dists.append({"a": a, "b": b, "km": round(hav(place(a, aa), place(b, bb)))})
    except StopIteration: dists.append({"a": a, "b": b, "km": None})
def rot(axis_, ang):
    x, y, z = axis_; c, s = math.cos(ang), math.sin(ang)
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])
def move(rr, frm, to, turn_deg=0.0):
    """Rigid rotation of the sphere taking point frm to point to (north kept as north there), then turning the shape by
    turn_deg about the new centre (90 = north end to the west). Distances and shapes are unchanged."""
    M = rot((0, 0, 1), -math.radians(frm[0])); M = rot((0, 1, 0), math.radians(frm[1])) @ M      # frm -> (0, 0), north up
    M = rot((1, 0, 0), math.radians(turn_deg)) @ M
    M = rot((0, 1, 0), -math.radians(to[1])) @ M; M = rot((0, 0, 1), math.radians(to[0])) @ M
    return [ne.rounded(lonlat(xyz(r) @ M.T).tolist(), 3) for r in rr]
centre = [float(x) for x in np.mean(np.array(axis), 0)]
mid_pt = axis[min(range(len(axis)), key=lambda i: abs(ne.length_km(axis[: i + 1]) - axis_len / 2))]
draw_rings = [r for r in rings if abs(ne.ring_area_km2(r)) > 150]
moved = {"europe": {"to": [17.54, 51.2], "turn": 0}, "namerica": {"to": [-97.0, 38.5], "turn": 90}, "india": {"to": [79.0, 21.0], "turn": 0}}
for k, v in moved.items():
    v["rings"] = move(draw_rings, mid_pt, v["to"], v["turn"])
    nn, ss = move([[north]], mid_pt, v["to"], v["turn"])[0][0], move([[south]], mid_pt, v["to"], v["turn"])[0][0]
    v["north_end"], v["south_end"] = nn, ss; v["check_km"] = round(hav(nn, ss))
    v["rings_check_area"] = round(ne.poly_area_km2([r for r in v["rings"]]))
    allp = [(p["name"], p["adm0name"], (p["lon"], p["lat"]), p["pop_max"]) for p in (dict(a_, lon=g_[1][0], lat=g_[1][1]) for g_, a_ in ne.layer("places")) if p["pop_max"] >= 100000]
    for end in ("north_end", "south_end"):
        nm, c0, ll, pp = min(allp, key=lambda q: hav(q[2], v[end])); v[end + "_near"] = {"name": nm, "country": c0, "km": round(hav(ll, v[end]))}

res = {"area_km2_all_rings": round(area_all), "area_km2": round(area), "area_main_km2": round(area_main), "far_islands_rings": len(far), "rings": len(rings),
       "north": [round(north[0], 4), round(north[1], 4)], "south": [round(south[0], 4), round(south[1], 4)], "south_mainland": [round(south_main[0], 4), round(south_main[1], 4)],
       "straight_km": round(straight), "meridian_km": round(meridian), "lat_span_deg": round(north[1] - south[1], 2), "diameter_km": round(diam), "diameter_ends": [da, db],
       "axis_km": round(axis_len), "axis": ne.rounded(axis[::4] + [axis[-1]], 3), "mid_point": [round(mid_pt[0], 3), round(mid_pt[1], 3)],
       "mean_width_km": round(area / diam, 1), "ratio": round(diam * diam / area, 2), "width": width, "profile": prof,
       "shape": shape, "border_km": border_km, "coast_km": coast_km, "coast_main_km": coast_main_km,
       "grid_area_km2": round(grid_area), "grid_cells": int(ins.sum()), "coast_share": coast_share, "coast_quantiles_km": coast_q,
       "farthest_from_coast": {"lon": round(float(X[far_i]), 3), "lat": round(float(Y[far_i]), 3), "coast_km": round(float(d_coast[far_i]), 1), "border_km": round(float(d_border[far_i]), 1)},
       "bands": bands, "central_32_38": central, "zones": zones, "north24": north24, "cities": cities, "cities_total": len(cities), "cities_pop_total": P, "cum_by_lat": cum,
       "dists": dists, "moved": moved,
       "outline": ne.rounded(main, 3), "islands": [ne.rounded(r, 3) for r in rings if r is not main and abs(ne.ring_area_km2(r)) > 150],
       "coast_lines": [ne.rounded(l, 3) for l in coast_lines], "border_lines": {n_: [ne.rounded(l, 3) for l in ls] for n_, ls in border.items()},
       "runtime_s": round(time.time() - t0, 1)}
(HERE / "results.json").write_text(json.dumps(res, separators=(",", ":"), ensure_ascii=False))
print(json.dumps({k: res[k] for k in ("area_km2_all_rings", "area_km2", "area_main_km2", "north", "south", "south_mainland", "straight_km", "meridian_km", "lat_span_deg",
                                      "diameter_km", "diameter_ends", "axis_km", "mean_width_km", "ratio", "width", "border_km", "coast_km", "coast_main_km", "grid_area_km2",
                                      "coast_share", "coast_quantiles_km", "farthest_from_coast", "central_32_38", "cities_total", "cities_pop_total", "dists", "runtime_s")}, indent=1))
for b in bands: print(b)
for s in shape[:25]: print(s["name"], s["area_km2"], s["L_km"], s["mean_width_km"], s["ratio"], s["main_share"])
print(zones); print(north24)
for k, v in moved.items(): print(k, v["north_end"], v["south_end"], v["check_km"], v["rings_check_area"], v["north_end_near"], v["south_end_near"])
