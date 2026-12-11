"""cn04: the same coast measurements for other large coastal countries, to see whether Russia is unusual. -> compare.json

For each country: Natural Earth 1:50m polygons; coast = edges that are not land borders (both vertices within 0.02 degrees of
another country's vertex) and not the cut along the 180th meridian; length by haversine; share of that length north of the
Arctic Circle; share within 50 km of a Natural Earth place of at least 100,000 people (pop_max) in that country; share of the
country's city-list population within 50 km of its own coast. Distances are great-circle via unit vectors (no 180-degree
special case). Russia here matches compute.py (Crimea left out, the Caspian shore left out, the Yamal 'Nakhodka' error dropped).
"""
import json, math, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "lib")); import ne
HERE = pathlib.Path(__file__).resolve().parent; R = ne.R; ARCTIC = 66.5636
ALL = [(g, a) for g, a in ne.layer("countries") if g]
def hav(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1]); dl = math.radians(b[0] - a[0])
    return 2 * R * math.asin(min(1.0, math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2)))
def xyz(lon, lat):
    lo, la = np.radians(lon), np.radians(lat); return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)
def nearest_km(Q, T, chunk=4000):
    best = np.empty(len(Q)); TT = T.T.astype(np.float32)
    for i in range(0, len(Q), chunk):
        dots = Q[i:i + chunk].astype(np.float32) @ TT; j = dots.argmax(1)
        best[i:i + chunk] = np.arccos(np.clip(np.einsum("ij,ij->i", Q[i:i + chunk], T[j]), -1, 1)) * R
    return best
def coast_lines(admin, skip_ring=None, skip_pt=None):
    g = next(g for g, a in ALL if a["ADMIN"] == admin); rings = [r for r in g[1] if not (skip_ring and skip_ring(r))]
    xs = np.concatenate([np.array(r)[:, 0] for r in rings]); ys = np.concatenate([np.array(r)[:, 1] for r in rings])
    nb = np.array([q for gg, a in ALL if a["ADMIN"] != admin for r in gg[1] for q in r
                   if ys.min() - 1 < q[1] < ys.max() + 1])
    extra = [r for r in g[1] if skip_ring and skip_ring(r)]
    if extra: nb = np.vstack([nb] + [np.array(r) for r in extra])
    lines = []
    for ring in rings:
        a = np.array(ring); fl = np.zeros(len(a), bool)
        for i in range(0, len(a), 400):
            blk = a[i:i + 400]; fl[i:i + 400] = np.min(np.hypot(blk[:, None, 0] - nb[None, :, 0], blk[:, None, 1] - nb[None, :, 1]), axis=1) < 0.02
        anti = np.abs(np.abs(a[:, 0]) - 180) < 1e-6; n = len(a)
        ok = [not (fl[i] and fl[i + 1]) and not (anti[i] and anti[i + 1]) for i in range(n - 1)]
        if all(ok): lines.append(ring); continue
        s = ok.index(False); cur = []
        for i in list(range(s, n - 1)) + list(range(0, s)):
            if ok[i]:
                if not cur: cur = [ring[i]]
                cur.append(ring[i + 1])
            elif cur: lines.append(cur); cur = []
        if cur: lines.append(cur)
    if skip_pt: lines = [l for l in lines if not skip_pt(l)]
    return lines
def densify(p, step=1.0):
    o = [p[0]]
    for a, b in zip(p[:-1], p[1:]):
        L = hav(a, b); n = max(1, int(math.ceil(L / step)))
        dx = b[0] - a[0]
        if abs(dx) > 180: dx -= 360 * np.sign(dx)        # never happens after the cut edges are removed; kept as a guard
        for j in range(1, n + 1): o.append((a[0] + dx * j / n, a[1] + (b[1] - a[1]) * j / n))
    return o
def measure(admin, adm0, skip_ring=None, skip_pt=None, drop_place=None):
    lines = coast_lines(admin, skip_ring, skip_pt)
    segs = [(hav(a, b), (a[1] + b[1]) / 2) for p in lines for a, b in zip(p[:-1], p[1:])]
    total = sum(L for L, y in segs); north = sum(L for L, y in segs if y >= ARCTIC)
    pts, w = [], []
    for p in lines:
        d = densify(p, 1.0); pts += d; w += [hav(a, b) for a, b in zip(d[:-1], d[1:])] + [0.0]
    pts = np.array(pts); w = np.array(w); X = xyz(pts[:, 0], pts[:, 1])
    pl = [c for c in ne.places(adm0) if not (drop_place and drop_place(c))]
    for c in pl: c["pop_max"] = max(0, c["pop_max"])
    big = [c for c in pl if c["pop_max"] >= 100000]
    dc = nearest_km(X, xyz(np.array([c["lon"] for c in big]), np.array([c["lat"] for c in big])))
    dp = nearest_km(xyz(np.array([c["lon"] for c in pl]), np.array([c["lat"] for c in pl])), X)
    P = sum(c["pop_max"] for c in pl)
    return {"coast_km": round(total), "north_share": round(north / total, 4), "near100k_50_km": round(float(w[dc <= 50].sum())),
            "near100k_50_share": round(float(w[dc <= 50].sum() / w.sum()), 4), "big_cities": len(big), "places": len(pl),
            "city_pop_50_share": round(sum(c["pop_max"] for c, d in zip(pl, dp) if d <= 50) / P, 4),
            "largest": max(pl, key=lambda c: c["pop_max"])["name"], "largest_sea_km": round(float(dp[int(np.argmax([c["pop_max"] for c in pl]))]))}
def is_crimea(r):
    a = np.array(r); return 32.4 < a[:, 0].min() and a[:, 0].max() < 36.7 and 44.3 < a[:, 1].min() and a[:, 1].max() < 46.3
def caspian(l):
    a = np.array(l); return (44 < a[:, 0]).all() and (a[:, 0] < 55).all() and (a[:, 1] < 48).all()
cr = np.array(next(r for g, a in ALL if a["ADMIN"] == "Russia" for r in g[1] if is_crimea(r)))
def ru_drop(c): return (c["name"] == "Nakhodka" and c["lat"] > 60) or bool(ne.inside(cr, np.array([c["lon"]]), np.array([c["lat"]]))[0])
out = {}
for admin, adm0, kw in (("Russia", "Russia", {"skip_ring": is_crimea, "skip_pt": caspian, "drop_place": ru_drop}),
                        ("Canada", "Canada", {}), ("United States of America", "United States of America", {}),
                        ("Norway", "Norway", {}), ("China", "China", {}), ("Australia", "Australia", {})):
    out[admin] = measure(admin, adm0, **kw); print(admin, out[admin])
json.dump(out, open(HERE / "compare.json", "w"), indent=1)
