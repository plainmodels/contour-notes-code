"""cn03: how much of each continent's land borders runs in straight lines, and how much follows a parallel or a meridian.

Data: Natural Earth 1:50m admin-0 countries (public domain). Pure Python + numpy, helpers in contour/lib.

1. Borders. Natural Earth's polygons are topologically matched: two neighbours share exactly the same vertices along their
   border. Every polygon edge used by exactly two countries is a land border (it includes boundaries drawn across lakes, which
   the country polygons cover). Edges are chained into one or more polylines per pair of countries.
2. Straight. Each segment gets a length (haversine, R = 6371.0088 km) and a map bearing (atan2(dlon * cos(lat), dlat), the
   direction a ruler would show on a latitude-longitude map). A run of consecutive segments is STRAIGHT when the spread of
   its bearings (max minus min, unwrapped) is at most X degrees and the run is at least Y km long. A segment counts as
   straight if it belongs to any such run. Main setting X = 2 degrees, Y = 50 km; a grid of X and Y is reported.
3. Parallels and meridians. A straight segment follows a PARALLEL if it lies in a chain of straight segments at least Y km
   long, each piece within A = 1 degree of due east-west, whose vertices all stay within +-TOL degrees of one latitude; a
   MERIDIAN likewise north-south and one longitude (main TOL = 0.05 degrees, about 5.5 km; 0.01 to 0.25 also reported). Straight but neither = OBLIQUE (a line between two points).
4. Lines that Natural Earth draws inside one claimed territory (the Moroccan berm in Western Sahara, the Somaliland line,
   the Cyprus and West Bank ceasefire lines, the Siachen lines) are left out; the as-drawn figure is also reported.
5. Continents from Natural Earth's CONTINENT field. A border belongs to a continent when both countries are on it; borders
   between countries on different continents (Egypt-Israel, Russia-China, Panama-Colombia ...) are listed separately and
   added in a variant.
6. Generalisation test: every border is simplified further with Douglas-Peucker at 1, 2, 5 and 10 km and measured again,
   to show which way map simplification pushes the measure.

Run: .venv/bin/python contour/experiments/cn03-borders/compute.py  -> results.json
"""
import collections, json, math, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "lib")); import ne
R = ne.R

L = [(g, a) for g, a in ne.layer("countries") if g]
INFO = {a["ADM0_A3"]: {"name": a["ADMIN"], "cont": a["CONTINENT"], "type": a["TYPE"]} for g, a in L}

# ---------- 1. shared edges -> polylines per pair ----------
edges = collections.defaultdict(set)
for g, a in L:
    for ring in g[1]:
        for p, q in zip(ring[:-1], ring[1:]):
            if p != q: edges[(min(p, q), max(p, q))].add(a["ADM0_A3"])
by_pair = collections.defaultdict(list)
for (p, q), who in edges.items():
    if len(who) == 2: by_pair[tuple(sorted(who))].append((p, q))
assert all(len(w) <= 2 for w in edges.values())

def chain(elist):
    """Chain undirected edges into polylines (paths between nodes of degree != 2, then leftover cycles)."""
    adj = collections.defaultdict(list)
    for i, (p, q) in enumerate(elist): adj[p].append((q, i)); adj[q].append((p, i))
    used, out = set(), []
    def walk(start, nxt, i):
        pts = [start, nxt]; used.add(i); cur = nxt
        while len(adj[cur]) == 2:
            (a, ia), (b, ib) = adj[cur]; n, j = (a, ia) if ib in used else (b, ib)
            if j in used: break
            used.add(j); pts.append(n); cur = n
        return pts
    for node in list(adj):
        if len(adj[node]) != 2:
            for n, i in adj[node]:
                if i not in used: out.append(walk(node, n, i))
    for i, (p, q) in enumerate(elist):          # closed loops (an enclave such as Lesotho)
        if i not in used: out.append(walk(p, q, i))
    return out

def seg_len(a, b):
    p1, p2 = math.radians(a[1]), math.radians(b[1]); dl = math.radians(b[0] - a[0])
    return 2 * R * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))
def seg_bearing(a, b):
    k = math.cos(math.radians((a[1] + b[1]) / 2)); return math.degrees(math.atan2((b[0] - a[0]) * k, b[1] - a[1]))

def unwrap(bs):
    out = [bs[0]]
    for b in bs[1:]:
        d = (b - out[-1] + 180) % 360 - 180; out.append(out[-1] + d)
    return out

def straight_mask(pts, X, Y):
    """Boolean per segment: belongs to a run of consecutive segments with bearing spread <= X deg and length >= Y km.
    Also returns the segment lengths and the maximal qualifying runs (i, j), inclusive."""
    n = len(pts) - 1
    if n < 1: return [], [], []
    Ls = [seg_len(pts[i], pts[i + 1]) for i in range(n)]
    Bs = unwrap([seg_bearing(pts[i], pts[i + 1]) for i in range(n)])
    mask = [False] * n; runs = []; best_end = -1
    for i in range(n):                      # for each start, the longest run whose bearings stay within X degrees
        lo = hi = Bs[i]; length = 0.0; j = i
        while j < n:
            lo2, hi2 = min(lo, Bs[j]), max(hi, Bs[j])
            if hi2 - lo2 > X: break
            lo, hi = lo2, hi2; length += Ls[j]; j += 1
        if length >= Y and j - 1 > best_end:
            for k in range(i, j): mask[k] = True
            runs.append((i, j - 1)); best_end = j - 1
    return mask, Ls, runs


def latlon_labels(pts, mask, Ls, Y, tol, A=1.0):
    """Per segment: 'parallel' / 'meridian' if it lies in a chain of STRAIGHT segments at least Y km long, each running within
    A degrees of due east-west (parallel) or due north-south (meridian), whose vertices all stay within +-tol degrees of one
    latitude (or longitude). Value = the chain's mean latitude (or longitude)."""
    n = len(Ls); lab = [None] * n; val = [None] * n
    B = [seg_bearing(pts[k], pts[k + 1]) % 180 for k in range(n)]
    dev = {"parallel": [abs(b - 90) for b in B], "meridian": [min(b, 180 - b) for b in B]}
    for kind, ax in (("parallel", 1), ("meridian", 0)):
        ok = [mask[k] and dev[kind][k] <= A for k in range(n)]
        for i in range(n):
            if not ok[i] or lab[i] == kind: continue
            lo = hi = pts[i][ax]; j = i; length = 0.0
            while j < n and ok[j]:
                c = pts[j + 1][ax]; lo2, hi2 = min(lo, c), max(hi, c)
                if hi2 - lo2 > 2 * tol: break
                lo, hi = lo2, hi2; length += Ls[j]; j += 1
            if length >= Y:
                m = sum(p[ax] for p in pts[i:j + 1]) / (j + 1 - i)
                for k in range(i, j):
                    if lab[k] is None: lab[k] = kind; val[k] = round(m, 3)
    return lab, val

def stretches(pts, mask, lab, val, Ls, X):
    """Contiguous segments with the same label (straight-oblique / parallel / meridian / curved), split at corners sharper than X."""
    out, s = [], 0
    n = len(Ls)
    key = lambda k: ("curved" if not mask[k] else (lab[k] or "oblique"), val[k] if lab[k] else None)
    def turn(k):
        a, b = seg_bearing(pts[k - 1], pts[k]), seg_bearing(pts[k], pts[k + 1]); return abs((b - a + 180) % 360 - 180)
    for k in range(1, n + 1):
        if k == n or key(k) != key(s) or (mask[k] and key(k)[0] != "curved" and turn(k) > X):
            kind, v = key(s); out.append({"kind": kind, "at": v, "km": round(sum(Ls[s:k]), 1), "nseg": k - s, "pts": ne.rounded(pts[s:k + 1], 3)}); s = k
    return out

def douglas_peucker(pts, tol_km):
    if len(pts) < 3 or tol_km <= 0: return pts
    lat0 = sum(p[1] for p in pts) / len(pts); k = math.cos(math.radians(lat0)) * math.radians(1) * R; j = math.radians(1) * R
    P = np.array([[x * k, y * j] for x, y in pts])
    keep = np.zeros(len(P), bool); keep[0] = keep[-1] = True; stack = [(0, len(P) - 1)]
    while stack:
        a, b = stack.pop()
        if b <= a + 1: continue
        v = P[b] - P[a]; w = P[a + 1:b] - P[a]; L2 = v @ v
        if L2 == 0: d = np.hypot(w[:, 0], w[:, 1])
        else: d = np.abs(v[0] * w[:, 1] - v[1] * w[:, 0]) / math.sqrt(L2)
        m = int(np.argmax(d))
        if d[m] > tol_km: keep[a + 1 + m] = True; stack += [(a, a + 1 + m), (a + 1 + m, b)]
    return [p for p, kk in zip(pts, keep) if kk]

# Lines Natural Earth draws that are not borders between two countries but de facto lines inside one claimed territory.
DEFACTO = {("MAR", "SAH"): "Moroccan berm in Western Sahara", ("SOL", "SOM"): "Somaliland line", ("CYN", "CYP"): "Cyprus ceasefire line",
           ("ISR", "PSX"): "West Bank armistice line", ("IND", "KAS"): "Siachen line", ("KAS", "PAK"): "Siachen line"}
ALL = []
for pair, el in by_pair.items():
    for pl in chain(el): ALL.append({"pair": pair, "pts": pl})
LINES = [l for l in ALL if l["pair"] not in DEFACTO]

def cont_of(pair):
    c1, c2 = INFO[pair[0]]["cont"], INFO[pair[1]]["cont"]
    return c1 if c1 == c2 else "cross"

def measure(X, Y, TOL, simplify_km=0.0, lines=None, keep_detail=False, A=1.0):
    """Per continent: total border km, straight km, parallel km, meridian km, oblique km. Cross-continent pairs under 'cross'."""
    lines = LINES if lines is None else lines
    tot = collections.defaultdict(lambda: collections.Counter()); detail = []
    for ln in lines:
        pts = douglas_peucker(ln["pts"], simplify_km) if simplify_km else ln["pts"]
        mask, Ls, _ = straight_mask(pts, X, Y)
        lab, val = latlon_labels(pts, mask, Ls, Y, TOL, A)
        c = cont_of(ln["pair"]); T = tot[c]; T["total"] += sum(Ls); T["segments"] += len(Ls)
        for l, m, kind in zip(Ls, mask, lab):
            if m: T["straight"] += l; T[kind or "oblique"] += l
        if keep_detail:
            for s in stretches(pts, mask, lab, val, Ls, X): detail.append({"pair": list(ln["pair"]), "cont": c, **s})
    out = {c: {k: round(v, 1) for k, v in T.items()} for c, T in tot.items()}
    for c, T in out.items():
        for k in ("straight", "parallel", "meridian", "oblique"): T.setdefault(k, 0.0)
        T["straight_share"] = round(T["straight"] / T["total"], 4); T["latlon_share"] = round((T["parallel"] + T["meridian"]) / T["total"], 4)
        T["oblique_share"] = round(T["oblique"] / T["total"], 4)
    return (out, detail) if keep_detail else out

CONTS = ["Africa", "Europe", "Asia", "South America", "North America"]
MAIN = dict(X=2.0, Y=50.0, TOL=0.05)
res = {"method": __doc__, "main": MAIN, "defacto_excluded": {"-".join(k): v for k, v in DEFACTO.items()}}
main, detail = measure(**MAIN, keep_detail=True)
res["by_continent"] = main
res["as_drawn"] = measure(**MAIN, lines=ALL)                               # variant: keep Natural Earth's de facto lines
# variant: cross-continent borders counted in both continents
both = collections.defaultdict(lambda: collections.Counter())
for c in CONTS: both[c].update(main[c])
for ln in LINES:
    if cont_of(ln["pair"]) == "cross":
        m1 = measure(**MAIN, lines=[{"pair": ln["pair"], "pts": ln["pts"]}])["cross"]
        for a3 in ln["pair"]:
            if INFO[a3]["cont"] in CONTS: both[INFO[a3]["cont"]].update({k: m1[k] for k in ("total", "straight", "parallel", "meridian", "oblique")})
res["with_cross"] = {c: {"total": round(T["total"]), "straight_share": round(T["straight"] / T["total"], 4),
                         "latlon_share": round((T["parallel"] + T["meridian"]) / T["total"], 4)} for c, T in both.items()}
res["cross_pairs"] = sorted({(INFO[l["pair"][0]]["name"], INFO[l["pair"][1]]["name"]) for l in LINES if cont_of(l["pair"]) == "cross"})

# sensitivity to X and Y, and to TOL
res["grid"] = []
for X in (0.5, 1.0, 2.0, 5.0, 10.0):
    for Y in (25.0, 50.0, 100.0, 200.0):
        m = measure(X, Y, MAIN["TOL"])
        res["grid"].append({"X": X, "Y": Y, **{c: {"straight": m[c]["straight_share"], "latlon": m[c]["latlon_share"]} for c in CONTS}})
res["tol_grid"] = []
for TOL in (0.01, 0.02, 0.05, 0.1, 0.25):
    m = measure(MAIN["X"], MAIN["Y"], TOL)
    res["tol_grid"].append({"TOL": TOL, **{c: m[c]["latlon_share"] for c in CONTS}})
res["a_grid"] = []
for A in (0.25, 0.5, 1.0, 2.0, 5.0):
    m = measure(MAIN["X"], MAIN["Y"], MAIN["TOL"], A=A)
    res["a_grid"].append({"A": A, **{c: m[c]["latlon_share"] for c in CONTS}})
m = measure(10.0, 25.0, 0.25, A=5.0)                                      # the loosest combination tried
res["loosest"] = {"X": 10.0, "Y": 25.0, "TOL": 0.25, "A": 5.0, **{c: {"straight": m[c]["straight_share"], "latlon": m[c]["latlon_share"]} for c in CONTS}}
# generalisation test: simplify further and measure again
res["simplify"] = []
for km in (0, 0.5, 1, 2, 5, 10):
    m = measure(**MAIN, simplify_km=km)
    res["simplify"].append({"km": km, **{c: {"straight": m[c]["straight_share"], "latlon": m[c]["latlon_share"], "total": m[c]["total"], "segments": m[c]["segments"]} for c in CONTS}})

# how long are the 1:50m segments on each continent?
prof = {}
for c in CONTS:
    Ls = np.array([seg_len(a, b) for ln in LINES if cont_of(ln["pair"]) == c for a, b in zip(ln["pts"][:-1], ln["pts"][1:])])
    prof[c] = {"n": len(Ls), "median_km": round(float(np.median(Ls)), 2), "mean_km": round(float(Ls.mean()), 2),
               "share_len_in_segs_over_50km": round(float(Ls[Ls > 50].sum() / Ls.sum()), 4), "share_len_in_segs_over_20km": round(float(Ls[Ls > 20].sum() / Ls.sum()), 4)}
res["segment_profile"] = prof

# per pair
pairs = collections.defaultdict(lambda: collections.Counter())
for d in detail:
    P = pairs[tuple(d["pair"])]; P["total"] += d["km"]
    if d["kind"] != "curved": P["straight"] += d["km"]
    if d["kind"] in ("parallel", "meridian"): P[d["kind"]] += d["km"]
res["pairs"] = sorted([{"a": INFO[p[0]]["name"], "b": INFO[p[1]]["name"], "a3": list(p), "cont": cont_of(p), "total_km": round(v["total"], 1),
                        "straight_km": round(v["straight"], 1), "parallel_km": round(v["parallel"], 1), "meridian_km": round(v["meridian"], 1),
                        "straight_share": round(v["straight"] / v["total"], 4) if v["total"] else 0} for p, v in pairs.items()], key=lambda r: -r["total_km"])
# count-based cross-check (Paine, Qiu and Ricart-Huguet count bilateral borders by their plurality feature)
afp = [p for p in res["pairs"] if p["cont"] == "Africa"]
res["africa_pairs"] = {"n": len(afp), "majority_straight": sum(p["straight_share"] > 0.5 for p in afp),
                       "majority_latlon": sum((p["parallel_km"] + p["meridian_km"]) / p["total_km"] > 0.5 for p in afp),
                       "any_straight": sum(p["straight_km"] > 0 for p in afp), "no_straight": sum(p["straight_km"] == 0 for p in afp)}
res["stretches"] = detail

# Where are the straight lines? Latitude bands (Africa), and how many Natural Earth places sit near straight vs other borders
af = [d for d in detail if d["cont"] == "Africa"]
def mid_lat(d): return sum(p[1] for p in d["pts"]) / len(d["pts"])
band = collections.Counter()
for d in af:
    b = "north of 15N" if mid_lat(d) > 15 else ("15N to 15S" if mid_lat(d) > -15 else "south of 15S")
    band[(b, "straight" if d["kind"] != "curved" else "curved")] += d["km"]
res["africa_bands"] = {b: {"straight": round(band[(b, "straight")]), "curved": round(band[(b, "curved")]),
                           "straight_share": round(band[(b, "straight")] / (band[(b, "straight")] + band[(b, "curved")]), 4)}
                       for b in ("north of 15N", "15N to 15S", "south of 15S")}
AFR = {a3 for a3, v in INFO.items() if v["cont"] == "Africa"}
pl = [(g[1], a) for g, a in ne.layer("places") if a["adm0_a3"] in AFR] if "adm0_a3" in ne.layer("places")[0][1] else []
if not pl:
    names = {v["name"] for v in INFO.values() if v["cont"] == "Africa"}
    pl = [(g[1], a) for g, a in ne.layer("places") if a.get("adm0name") in names or a.get("sov0name") in names]
X_ = np.array([p[0][0] for p in pl]); Y_ = np.array([p[0][1] for p in pl]); POP = np.array([p[1]["pop_max"] for p in pl], float)
near = {}
for kind in ("straight", "curved"):
    polys = [d["pts"] for d in af if (d["kind"] != "curved") == (kind == "straight")]
    km = sum(d["km"] for d in af if (d["kind"] != "curved") == (kind == "straight"))
    dist = ne.dist_km(X_, Y_, polys); w = dist <= 25
    near[kind] = {"border_km": round(km), "places_within_25km": int(w.sum()), "pop_within_25km": int(POP[w].sum()),
                  "places_per_1000km": round(w.sum() / km * 1000, 2), "pop_per_km": round(POP[w].sum() / km)}
res["africa_places_near"] = {"n_places": len(pl), **near}

(HERE / "results.json").write_text(json.dumps(res, ensure_ascii=False, indent=0))
for c in CONTS + ["cross"]: print(c, main.get(c))
print("as drawn", {c: (res["as_drawn"][c]["straight_share"], res["as_drawn"][c]["latlon_share"]) for c in CONTS})
print("with cross", res["with_cross"])
for r in res["grid"]: print(r["X"], r["Y"], {c: (r[c]["straight"], r[c]["latlon"]) for c in CONTS})
for r in res["tol_grid"] + res["a_grid"]: print(r)
print("loosest", res["loosest"])
for r in res["simplify"]: print(r["km"], {c: (r[c]["straight"], r[c]["latlon"], r[c]["segments"]) for c in CONTS})
print(json.dumps(prof)); print(res["africa_pairs"]); print(res["africa_bands"]); print(res["africa_places_near"])
