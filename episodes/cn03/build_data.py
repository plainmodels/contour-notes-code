"""cn03 data.json from experiments/cn03-borders/results.json (the computation) plus verified outside figures (factcheck.csv).
Geometry for the maps: Natural Earth 1:50m land (simplified for drawing only) and the classified border stretches."""
import json, math, pathlib, sys
import numpy as np
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / "lib")); import ne
R = json.loads((H.parent / "experiments/cn03-borders/results.json").read_text())
CONTS = ["Africa", "Europe", "Asia", "South America", "North America"]

def dp(pts, tol_km):                       # Douglas-Peucker, for drawing only (never used for a measurement)
    if len(pts) < 3: return pts
    lat0 = sum(p[1] for p in pts) / len(pts); k = math.cos(math.radians(lat0)) * 111.2; j = 111.2
    P = np.array([[x * k, y * j] for x, y in pts]); keep = np.zeros(len(P), bool); keep[0] = keep[-1] = True; st = [(0, len(P) - 1)]
    while st:
        a, b = st.pop()
        if b <= a + 1: continue
        v = P[b] - P[a]; w = P[a + 1:b] - P[a]; L2 = v @ v
        d = np.hypot(w[:, 0], w[:, 1]) if L2 == 0 else np.abs(v[0] * w[:, 1] - v[1] * w[:, 0]) / math.sqrt(L2)
        m = int(np.argmax(d))
        if d[m] > tol_km: keep[a + 1 + m] = True; st += [(a, a + 1 + m), (a + 1 + m, b)]
    return [p for p, kk in zip(pts, keep) if kk]

data = {k: R[k] for k in ("main", "by_continent", "as_drawn", "with_cross", "grid", "a_grid", "loosest", "simplify", "segment_profile", "africa_pairs", "africa_bands")}
data["near"] = R["africa_places_near"]
AF = R["by_continent"]["Africa"]
data["af"] = {"total": round(AF["total"]), "straight": round(AF["straight"]), "parallel": round(AF["parallel"]), "meridian": round(AF["meridian"]),
              "oblique": round(AF["oblique"]), "curved": round(AF["total"] - AF["straight"]), "segments": AF["segments"], "pairs": R["africa_pairs"]["n"]}
# grid extremes for the narration
g = R["grid"]; data["grid_eu_max"] = max(r["Europe"]["straight"] for r in g); data["grid_ratio_min"] = round(min(r["Africa"]["straight"] / max(r["Europe"]["straight"], 1e-9) for r in g), 2)
data["grid_af_rank_ok"] = all(r["Africa"]["straight"] > max(r[c]["straight"] for c in ("Europe", "Asia", "South America")) for r in g)
data["simplify_rank_ok"] = all(r["Africa"]["straight"] > max(r[c]["straight"] for c in ("Europe", "Asia", "South America")) for r in R["simplify"])
data["latlon_max_af"] = max([r["Africa"]["latlon"] for r in g] + [r["Africa"] for r in R["a_grid"]] + [R["loosest"]["Africa"]["latlon"]])

# stretches: drawing data (curved ones lightly simplified for drawing), plus the longest straight ones for the tables
code = {"curved": "c", "oblique": "o", "parallel": "p", "meridian": "m"}
cc = {"Africa": "AF", "Europe": "EU", "Asia": "AS", "South America": "SA", "North America": "NA", "cross": "X"}
data["borders"] = [{"k": code[d["kind"]], "c": cc[d["cont"]], "pr": "-".join(d["pair"]), "pts": d["pts"] if d["kind"] != "curved" else ne.rounded(dp(d["pts"], 1.0), 3)}
                   for d in R["stretches"]]
names = {p["a3"][0]: p["a"] for p in R["pairs"]}; names.update({p["a3"][1]: p["b"] for p in R["pairs"]})
SHORT = {"United Republic of Tanzania": "Tanzania", "Democratic Republic of the Congo": "DR Congo", "Republic of the Congo": "Congo", "Central African Republic": "CAR",
         "Western Sahara": "Western Sahara", "eSwatini": "Eswatini", "Ivory Coast": "Côte d'Ivoire", "United States of America": "United States", "Republic of Serbia": "Serbia"}
nm = lambda a3: SHORT.get(names[a3], names[a3])
def describe(d):
    if d["kind"] == "parallel": v = round(d["at"]); return f"{abs(v)}° {'N' if v >= 0 else 'S'} parallel" if abs(d["at"] - v) < 0.06 else f"parallel near {abs(d['at']):.1f}° {'N' if d['at'] >= 0 else 'S'}"
    if d["kind"] == "meridian": v = round(d["at"]); return f"{abs(v)}° {'E' if v >= 0 else 'W'} meridian" if abs(d["at"] - v) < 0.06 else f"meridian near {abs(d['at']):.1f}° {'E' if d['at'] >= 0 else 'W'}"
    return "slanted line"
st = sorted([d for d in R["stretches"] if d["cont"] == "Africa" and d["kind"] != "curved"], key=lambda d: -d["km"])
top = {}
for d in st:                                   # a parallel or meridian broken into pieces (Egypt-Sudan at the Nile) is one line
    key = (tuple(d["pair"]), d["kind"], round(d["at"]) if d["at"] is not None else id(d))
    if key in top: top[key]["km"] += d["km"]; top[key]["pieces"] += 1
    else: top[key] = {"a": nm(d["pair"][0]), "b": nm(d["pair"][1]), "km": d["km"], "what": describe(d), "kind": d["kind"], "pieces": 1}
data["top_af"] = sorted(top.values(), key=lambda r: -r["km"])[:8]
for r in data["top_af"]: r["km"] = round(r["km"])
def find(pair, kind, near_at=None):
    c = [d for d in R["stretches"] if d["pair"] == pair and d["kind"] == kind and (near_at is None or abs(d["at"] - near_at) < 0.1)]
    return round(sum(d["km"] for d in c))
data["lines"] = {"egy_sdn_22": find(["EGY", "SDN"], "parallel", 22), "egy_lby_25": find(["EGY", "LBY"], "meridian", 25), "sdn_tcd_24": find(["SDN", "TCD"], "meridian", 24),
                 "lby_tcd": round(max(d["km"] for d in R["stretches"] if d["pair"] == ["LBY", "TCD"] and d["kind"] == "oblique")),
                 "nam_zaf_20": find(["NAM", "ZAF"], "meridian", 20), "bwa_nam_20": find(["BWA", "NAM"], "meridian", 20), "bwa_nam_21": find(["BWA", "NAM"], "meridian", 21),
                 "bwa_nam_22s": find(["BWA", "NAM"], "parallel", -22), "tza_uga_1s": find(["TZA", "UGA"], "parallel", -1), "pol_rus": round(max(d["km"] for d in R["stretches"] if d["pair"] == ["POL", "RUS"] and d["kind"] != "curved")),
                 "dza_ner": round(sum(d["km"] for d in R["stretches"] if d["pair"] == ["DZA", "NER"] and d["kind"] != "curved")),
                 "can_usa_49": find(["CAN", "USA"], "parallel", 49), "can_usa_141": find(["CAN", "USA"], "meridian", -141)}
# DR Congo-Uganda between Lakes Edward and Albert: does any of it follow 30 deg E? (Anglo-Belgian 1894 line, per the AU guide)
cu = [p for d in R["stretches"] if d["pair"] == ["COD", "UGA"] for p in d["pts"] if 0.0 <= p[1] <= 1.1]
data["cod_uga"] = {"lon_min": min(p[0] for p in cu), "lon_max": max(p[0] for p in cu), "straight_km": round(sum(d["km"] for d in R["stretches"] if d["pair"] == ["COD", "UGA"] and d["kind"] != "curved")),
                   "meridian_km": find(["COD", "UGA"], "meridian")}
# where are other continents' straight lines?
def share_of(cont, a3s):
    tot = sum(d["km"] for d in R["stretches"] if d["cont"] == cont and d["kind"] != "curved")
    part = sum(d["km"] for d in R["stretches"] if d["cont"] == cont and d["kind"] != "curved" and set(d["pair"]) & set(a3s))
    return round(part / tot, 4)
data["asia_arabia_share"] = share_of("Asia", ["SAU", "OMN", "YEM", "ARE", "JOR", "IRQ", "SYR", "KWT", "QAT"])
data["asia_kaz_uzb_share"] = share_of("Asia", ["UZB", "KAZ", "TKM"])
data["sa_bolivia_share"] = share_of("South America", ["BOL", "PRY"])
data["na_can_usa_share"] = share_of("North America", ["CAN"])
sth = [d for d in R["stretches"] if d["cont"] == "Africa" and d["kind"] != "curved" and sum(q[1] for q in d["pts"]) / len(d["pts"]) < -15]
data["south_namibia_share"] = round(sum(d["km"] for d in sth if "NAM" in d["pair"]) / sum(d["km"] for d in sth), 4)
NAc = R["by_continent"]["North America"]; data["af_vs_na_km"] = round(AF["straight"] / NAc["straight"], 1)
# method panels: one straight border, one river border
pick = lambda pair, kind: max((d for d in R["stretches"] if d["pair"] == pair and d["kind"] == kind), key=lambda d: d["km"])
s1 = pick(["KEN", "TZA"], "oblique"); s2 = pick(["COD", "COG"], "curved")
def bearing(a, b): return math.degrees(math.atan2((b[0] - a[0]) * math.cos(math.radians((a[1] + b[1]) / 2)), b[1] - a[1])) % 360
def cut(pts, km):
    out, L = [pts[0]], 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        L += ne.length_km([a, b]); out.append(b)
        if L >= km: break
    return out
p2 = cut(s2["pts"], s1["km"])
data["method"] = {"left": {"pts": s1["pts"], "km": round(s1["km"]), "bear": [round(bearing(a, b), 1) for a, b in zip(s1["pts"][:-1], s1["pts"][1:])], "name": "Kenya – Tanzania"},
                  "right": {"pts": p2, "km": round(ne.length_km(p2)), "bear": [round(bearing(a, b), 1) for a, b in zip(p2[:-1], p2[1:])], "name": "DR Congo – Congo"}}
data["method"]["left"]["spread"] = round(max(data["method"]["left"]["bear"]) - min(data["method"]["left"]["bear"]), 2)
# land for drawing (simplified 3 km, small islands dropped)
land = []
for g_, a in ne.layer("land"):
    if not g_: continue
    for r in g_[1]:
        if len(r) < 12: continue
        xs = [p[0] for p in r]; ys = [p[1] for p in r]
        if max(xs) < -130 or min(ys) < -60: continue
        land.append(ne.rounded(dp(r, 3.0), 2))
data["land"] = land
# country label points (Natural Earth LABEL_X / LABEL_Y)
data["labels"] = {a["ADM0_A3"]: [round(a["LABEL_X"], 2), round(a["LABEL_Y"], 2), SHORT.get(a["ADMIN"], a["ADMIN"])] for g_, a in ne.layer("countries") if g_}
# places in Africa (Natural Earth 1:10m) with distance class to straight / other borders, for the "who lives near" map
AFR = {a["ADM0_A3"] for g_, a in ne.layer("countries") if g_ and a["CONTINENT"] == "Africa"}      # same filter as compute.py
pl = [(g_[1], a) for g_, a in ne.layer("places") if a["adm0_a3"] in AFR]
X = np.array([p[0][0] for p in pl]); Y = np.array([p[0][1] for p in pl])
sp = [d["pts"] for d in R["stretches"] if d["cont"] == "Africa" and d["kind"] != "curved"]; cp = [d["pts"] for d in R["stretches"] if d["cont"] == "Africa" and d["kind"] == "curved"]
ds, dc = ne.dist_km(X, Y, sp), ne.dist_km(X, Y, cp)
data["places"] = [[round(p[0][0], 2), round(p[0][1], 2), int(p[1]["pop_max"]), "s" if a <= 25 else ("c" if b <= 25 else "")] for p, a, b in zip(pl, ds, dc)]
data["places_check"] = {"n": len(pl), "near_straight": int((ds <= 25).sum()), "near_curved": int((dc <= 25).sum())}
# verified outside figures (see factcheck.csv)
data["src"] = {"paine": {"n": 107, "straight": 37, "latlon": 18, "other_straight": 20, "water": 63, "desert_n": 27, "desert_straight": 78, "nondesert_n": 80, "nondesert_straight": 24,
                         "desert_latlon": 41, "nondesert_latlon": 10, "init_1887": 31, "final_1887": 7, "median_init": 1891, "median_final": 1908},
               "aem_latlon": 80, "barbour_latlon": 44, "barbour_math": 30}
(H / "data.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
print(len((H / "data.json").read_text()) // 1024, "KB"); print(data["af"]); print(data["lines"]); print(data["cod_uga"], data["places_check"])
print({k: data[k] for k in ("grid_eu_max", "grid_ratio_min", "grid_af_rank_ok", "simplify_rank_ok", "latlon_max_af", "asia_arabia_share", "asia_kaz_uzb_share", "sa_bolivia_share", "na_can_usa_share", "af_vs_na_km")})
print(data["top_af"]); print(data["method"]["left"]["spread"], data["method"]["left"]["km"], data["method"]["right"]["km"])
