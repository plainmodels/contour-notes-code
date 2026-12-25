"""cn06 India's languages: the original computation.

    .venv/bin/python contour/experiments/cn06-languages/compute.py      -> results.json (same folder)

Inputs (contour/data/india/, downloaded 17 Nov 2026 with the founder's OK)
  D  DDW-C16-STMT-MDDS-0000.XLSX   Census of India 2011, Table C-16 "Population by mother tongue", India and the 35
                                   States/UTs of 2011. Rows: each of the 121 languages (code nnn000) and the mother
                                   tongues grouped under it (nnn001...; nnn999 = that language's "Others"), plus 124000
                                   "Others" (all other languages). Office of the Registrar General & Census Commissioner, India.
  A  C-16_25062018.pdf             ORGI, "Language: India, States and Union Territories", Paper 1 of 2018 (definitions,
                                   Statement 2 and Statement 9: used here as cross-checks; the family lists are transcribed
                                   below from Statement 9).
  B  ne_10m_admin_1_states_provinces (Natural Earth v5.1.1, public domain): state polygons.
  C  ne_10m_admin_0_countries_ind (Natural Earth v5.1.1, India's point of view, public domain): India's official outline
     and the neighbours.

What it computes
  1. For each 2011 State/UT: population; every language's share; the largest language (the 124 "Others" row is never a
     "language"); the largest mother tongue; how many languages it takes to reach 50/90/99% of people; Greenberg's
     diversity index 1 - sum(p^2) on languages and on mother tongues (each language's "Others" counted as one tongue,
     so the mother-tongue index is a lower bound).
  2. India: the same, plus the share of people whose language (and mother tongue) differs from the largest one of their
     State/UT.
  3. Hindi: which mother tongues the census groups under it, India-wide and by state; "Hindi" as written by state.
  4. Homelands: for the largest languages, the State/UT with most of its speakers and the share living there; the largest
     languages that are the largest in no State/UT.
  5. Language families (Statement 9 lists): languages, speakers, shares; largest family by state.
  6. Geometry: the 36 Natural Earth units turned into the 35 units of 2011 (Telangana dissolved into Andhra Pradesh,
     Ladakh into Jammu & Kashmir by cancelling their shared edges; Dadra & Nagar Haveli and Daman & Diu are one NE
     unit and are mapped as one), spherical areas, India's official outline, the area inside the outline that is in no
     state polygon, Douglas-Peucker simplification for drawing.
"""
import json, math, pathlib, re, sys, time
from collections import OrderedDict, defaultdict
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "lib")); sys.path.insert(0, str(HERE)); import ne, shp, xlsx
DATA = ROOT / "data" / "india"; t0 = time.time()

# ------------------------------------------------------------------ census table D
rows = [r for r in xlsx.rows(DATA / "DDW-C16-STMT-MDDS-0000.XLSX") if r and r[0] == "C0116"]
ST = OrderedDict()
for r in rows:
    s = r[1]; d = ST.setdefault(s, {"code": s, "census_name": r[4], "lang": OrderedDict(), "mt": OrderedDict()})
    code, nm, v = r[5], re.sub(r"^\d+\s*", "", r[6]).strip(), int(r[7])
    if code.endswith("000"): d["lang"][code[:3]] = [nm, v]
    else: d["mt"][code] = [nm, v, code[:3]]
LNAME = {c: n for c, (n, v) in ST["00"]["lang"].items()}
MTNAME = {c: n for c, (n, v, l) in ST["00"]["mt"].items()}
OTHERS = "124"
assert len(LNAME) == 122 and LNAME[OTHERS] == "OTHERS"
# display names
SPECIAL = {"NISSI/DAFLA": "Nissi/Dafla", "LUSHAI/MIZO": "Lushai/Mizo", "BHILI/BHILODI": "Bhili/Bhilodi", "KURUKH/ORAON": "Kurukh/Oraon",
           "KHOND/KONDH": "Khond/Kondh", "COORGI/KODAGU": "Coorgi/Kodagu", "KARBI/MIKIR": "Karbi/Mikir", "MIRI/MISHING": "Miri/Mishing",
           "AFGHANI/KABULI/PASHTO": "Afghani/Kabuli/Pashto", "ARABIC/ARBI": "Arabic/Arbi", "KODA/KORA": "Koda/Kora", "CHAKRU/CHOKRI": "Chakru/Chokri"}
def lname(c): n = LNAME[c]; return SPECIAL.get(n, n.title())
SCHEDULED = [f"{i:03d}" for i in range(1, 23)]
assert [lname(c) for c in SCHEDULED] == ["Assamese", "Bengali", "Bodo", "Dogri", "Gujarati", "Hindi", "Kannada", "Kashmiri", "Konkani", "Maithili", "Malayalam",
                                         "Manipuri", "Marathi", "Nepali", "Odia", "Punjabi", "Sanskrit", "Santali", "Sindhi", "Tamil", "Telugu", "Urdu"], [lname(c) for c in SCHEDULED]
HINDI, HINDI_MT = "006", "006240"
assert MTNAME[HINDI_MT] == "Hindi"

def stats(d):
    L = d["lang"]; T = sum(v for n, v in L.values())
    assert T == sum(v for n, v, l in d["mt"].values()) + L.get(OTHERS, ["", 0])[1], d["census_name"]   # mother tongues + "Others" add up
    for c, (n, v) in L.items(): assert v == sum(x[1] for x in d["mt"].values() if x[2] == c) or c == OTHERS or not v, (d["census_name"], n)
    ranked = sorted([(v, c) for c, (n, v) in L.items() if c != OTHERS and v > 0], reverse=True)
    cov = {}
    for q in (0.5, 0.9, 0.99):
        s, k = 0, 0
        for v, c in ranked:
            s += v; k += 1
            if s >= q * T: break
        cov[str(q)] = k if s >= q * T else None
    mts = sorted([(v, c) for c, (n, v, l) in d["mt"].items() if not c.endswith("999") and v > 0], reverse=True)
    out = {"pop": T, "largest": ranked[0][1], "largest_share": ranked[0][0] / T, "second": ranked[1][1], "second_share": ranked[1][0] / T,
           "third": ranked[2][1] if len(ranked) > 2 else None, "third_share": ranked[2][0] / T if len(ranked) > 2 else 0,
           "largest_mt": mts[0][1], "largest_mt_share": mts[0][0] / T, "second_mt": mts[1][1], "second_mt_share": mts[1][0] / T,
           "cover": cov, "gi_lang": 1 - sum((v / T) ** 2 for n, v in L.values()), "gi_mt": 1 - sum((v / T) ** 2 for n, v, l in d["mt"].values()) - (L.get(OTHERS, ["", 0])[1] / T) ** 2,
           "n_lang_present": sum(1 for c, (n, v) in L.items() if c != OTHERS and v > 0),
           "n_lang_1pct": sum(1 for c, (n, v) in L.items() if c != OTHERS and v >= 0.01 * T),
           "others_share": L.get(OTHERS, ["", 0])[1] / T, "scheduled_share": sum(L.get(c, ["", 0])[1] for c in SCHEDULED) / T,
           "hindi_share": L.get(HINDI, ["", 0])[1] / T, "hindi_written_share": d["mt"].get(HINDI_MT, ["", 0])[1] / T,
           "shares": {c: v / T for c, (n, v) in L.items() if v / T >= 0.005}}
    return out

res = {"source": "Census of India 2011, Table C-16 (DDW-C16-STMT-MDDS-0000.XLSX), ORGI", "states": [], "run": time.strftime("%Y-%m-%d %H:%M")}
IND = ST["00"]; IS = stats(IND); res["india"] = IS
T = IS["pop"]; assert T == 1210854977
res["india"]["n_languages"] = len(LNAME) - 1
res["india"]["n_mt_named"] = sum(1 for c in MTNAME if not c.endswith("999"))
res["india"]["n_mt_rows"] = len(MTNAME)
res["india"]["languages"] = sorted([{"code": c, "name": lname(c), "pop": v, "share": v / T, "scheduled": c in SCHEDULED} for c, (n, v) in IND["lang"].items() if c != OTHERS], key=lambda x: -x["pop"])
res["india"]["others_lang_pop"] = IND["lang"][OTHERS][1]
res["india"]["scheduled_pop"] = sum(IND["lang"][c][1] for c in SCHEDULED)
res["india"]["mt_top"] = sorted([{"code": c, "name": n, "lang": lname(l), "pop": v, "share": v / T} for c, (n, v, l) in IND["mt"].items() if not c.endswith("999")], key=lambda x: -x["pop"])[:30]

# ------------------------------------------------------------------ states
for s, d in ST.items():
    if s == "00": continue
    x = stats(d); x.update({"code": s, "census_name": d["census_name"]})
    x["largest_name"] = lname(x["largest"]); x["second_name"] = lname(x["second"]); x["third_name"] = lname(x["third"]) if x["third"] else None
    x["largest_mt_name"] = MTNAME[x["largest_mt"]]; x["second_mt_name"] = MTNAME[x["second_mt"]]
    x["largest_mt_lang"] = lname(x["largest_mt"][:3])
    res["states"].append(x)
S = res["states"]; assert len(S) == 35 and sum(x["pop"] for x in S) == T
# Natural Earth has Dadra & Nagar Haveli and Daman & Diu as one polygon (merged in 2020): map them from the summed counts
mg = {"code": "25+26", "census_name": "DADRA & NAGAR HAVELI + DAMAN & DIU", "lang": OrderedDict(), "mt": OrderedDict()}
for s in ("25", "26"):
    for c, (n, v) in ST[s]["lang"].items(): mg["lang"].setdefault(c, [n, 0])[1] += v
    for c, (n, v, l) in ST[s]["mt"].items(): mg["mt"].setdefault(c, [n, 0, l])[1] += v
x = stats(mg); x.update({"code": "25+26", "census_name": mg["census_name"], "largest_name": lname(x["largest"]), "largest_mt_name": MTNAME[x["largest_mt"]],
                         "largest_mt_lang": lname(x["largest_mt"][:3]), "second_name": lname(x["second"])})
res["merged_unit"] = x

# India-wide: people whose language / mother tongue is not the largest of their State/UT
res["india"]["not_state_largest_lang"] = sum(x["pop"] * (1 - x["largest_share"]) for x in S) / T
res["india"]["not_state_largest_mt"] = sum(x["pop"] * (1 - x["largest_mt_share"]) for x in S) / T
res["india"]["n_states_majority"] = sum(1 for x in S if x["largest_share"] > 0.5)
res["india"]["n_distinct_largest"] = len(set(x["largest"] for x in S))
res["india"]["n_distinct_largest_mt"] = len(set(x["largest_mt"] for x in S))
res["india"]["n_states_hindi_largest"] = sum(1 for x in S if x["largest"] == HINDI)
res["india"]["pop_states_hindi_largest"] = sum(x["pop"] for x in S if x["largest"] == HINDI) / T
res["india"]["n_states_hindi_written_largest"] = sum(1 for x in S if x["largest_mt"] == HINDI_MT)

# ------------------------------------------------------------------ Hindi
H = IND["lang"][HINDI][1]
hm = sorted([{"code": c, "name": n, "pop": v, "of_hindi": v / H, "of_india": v / T} for c, (n, v, l) in IND["mt"].items() if l == HINDI], key=lambda x: -x["pop"])
res["hindi"] = {"pop": H, "share": H / T, "written": IND["mt"][HINDI_MT][1], "written_share": IND["mt"][HINDI_MT][1] / T,
                "n_named_mt": sum(1 for x in hm if not x["code"].endswith("999")), "mts": hm,
                "by_state": [{"code": d["code"], "hindi": d["hindi_share"], "written": d["hindi_written_share"]} for d in S]}
# a state-level composition of Hindi: the top mother tongues inside Hindi per state, for the states where Hindi is largest
comp = {}
for s, d in ST.items():
    if s == "00": continue
    Hs = d["lang"].get(HINDI, ["", 0])[1]; Ts = sum(v for n, v in d["lang"].values())
    if Hs / Ts < 0.5: continue
    comp[s] = sorted([[n, v / Ts] for c, (n, v, l) in d["mt"].items() if l == HINDI and not c.endswith("999") and v / Ts >= 0.01], key=lambda x: -x[1])
res["hindi"]["composition"] = comp

# ------------------------------------------------------------------ homelands
home = []
for L in res["india"]["languages"][:16]:
    c = L["code"]; per = sorted([(ST[s]["lang"].get(c, ["", 0])[1], s) for s in ST if s != "00"], reverse=True)
    main = per[0]; home.append({"code": c, "name": L["name"], "pop": L["pop"], "main_state": main[1], "main_share": main[0] / L["pop"],
                                "n_largest": sum(1 for x in S if x["largest"] == c), "top3": [[s, v / L["pop"]] for v, s in per[:3]]})
res["homelands"] = home
largest_somewhere = set(x["largest"] for x in S)
res["largest_nowhere"] = [{"name": L["name"], "pop": L["pop"], "share": L["share"], "scheduled": L["scheduled"],
                           "top_state": max((ST[s]["lang"].get(L["code"], ["", 0])[1] / sum(v for n, v in ST[s]["lang"].values()), s) for s in ST if s != "00")}
                          for L in res["india"]["languages"] if L["code"] not in largest_somewhere][:8]

# ------------------------------------------------------------------ families (Statement 9 of A, transcribed; A spells Chakhesang "Chakesang")
FAM = {"Indo-Aryan": "Assamese, Bengali, Bhili/Bhilodi, Bishnupuriya, Dogri, Gujarati, Halabi, Hindi, Kashmiri, Khandeshi, Konkani, Lahnda, Maithili, Marathi, Nepali, Odia, Punjabi, Sanskrit, Shina, Sindhi, Urdu",
       "Iranian": "Afghani/Kabuli/Pashto", "Germanic": "English",
       "Dravidian": "Coorgi/Kodagu, Gondi, Jatapu, Kannada, Khond/Kondh, Kisan, Kolami, Konda, Koya, Kui, Kurukh/Oraon, Malayalam, Malto, Parji, Tamil, Telugu, Tulu",
       "Austro-Asiatic": "Bhumij, Gadaba, Ho, Juang, Kharia, Khasi, Koda/Kora, Korku, Korwa, Munda, Mundari, Nicobarese, Santali, Savara",
       "Tibeto-Burman": "Adi, Anal, Angami, Ao, Balti, Bhotia, Bodo, Chakhesang, Chakru/Chokri, Chang, Deori, Dimasa, Gangte, Garo, Halam, Hmar, Kabui, Karbi/Mikir, Khezha, Khiemnungan, Kinnauri, Koch, Kom, Konyak, Kuki, Ladakhi, Lahauli, Lakher, Lalung, Lepcha, Liangmei, Limbu, Lotha, Lushai/Mizo, Manipuri, Mao, Maram, Maring, Miri/Mishing, Mishmi, Mogh, Monpa, Nissi/Dafla, Nocte, Paite, Pawi, Phom, Pochury, Rabha, Rai, Rengma, Sangtam, Sema, Sherpa, Tamang, Tangkhul, Tangsa, Thado, Tibetan, Tripuri, Vaiphei, Wancho, Yimchungre, Zeliang, Zemi, Zou",
       "Semito-Hamitic": "Arabic/Arbi"}
norm = lambda s: re.sub(r"[^a-z]", "", s.lower())
by_norm = {norm(lname(c)): c for c in LNAME if c != OTHERS}
fam_of, unmatched = {}, []
for f, names in FAM.items():
    for n in names.split(", "):
        c = by_norm.get(norm(n))
        if c is None: unmatched.append(n)
        else: fam_of[c] = f
assert not unmatched and len(fam_of) == 121, (unmatched, len(fam_of))
fams = []
for f in FAM:
    cs = [c for c in fam_of if fam_of[c] == f]; v = sum(IND["lang"][c][1] for c in cs)
    fams.append({"family": f, "n": len(cs), "pop": v, "share": v / T})
res["families"] = fams
for x in S:
    d = ST[x["code"]]; Ts = x["pop"]; fs = defaultdict(int)
    for c, (n, v) in d["lang"].items():
        if c != OTHERS: fs[fam_of[c]] += v
    x["families"] = {f: v / Ts for f, v in fs.items() if v}
    x["largest_family"] = max(fs.items(), key=lambda kv: kv[1])[0]
fs = defaultdict(int)
for c, (n, v) in mg["lang"].items():
    if c != OTHERS: fs[fam_of[c]] += v
res["merged_unit"]["families"] = {f: v / res["merged_unit"]["pop"] for f, v in fs.items() if v}
res["merged_unit"]["largest_family"] = max(fs.items(), key=lambda kv: kv[1])[0]

# ------------------------------------------------------------------ geometry
A1 = [(g, a) for g, a in shp.layer(DATA / "ne_10m_admin_1_states_provinces/ne_10m_admin_1_states_provinces") if a["adm0_a3"] == "IND"]
A0 = shp.layer(DATA / "ne_10m_admin_0_countries_ind/ne_10m_admin_0_countries_ind")
NE2CENSUS = {"IN-JK": "01", "IN-LA": "01", "IN-HP": "02", "IN-PB": "03", "IN-CH": "04", "IN-UT": "05", "IN-HR": "06", "IN-DL": "07", "IN-RJ": "08",
             "IN-UP": "09", "IN-BR": "10", "IN-SK": "11", "IN-AR": "12", "IN-NL": "13", "IN-MN": "14", "IN-MZ": "15", "IN-TR": "16", "IN-ML": "17",
             "IN-AS": "18", "IN-WB": "19", "IN-JH": "20", "IN-OR": "21", "IN-CT": "22", "IN-MP": "23", "IN-GJ": "24", "IN-DH": "25+26", "IN-MH": "27",
             "IN-AP": "28", "IN-TG": "28", "IN-KA": "29", "IN-GA": "30", "IN-LD": "31", "IN-KL": "32", "IN-TN": "33", "IN-PY": "34", "IN-AN": "35"}
assert sorted(a["iso_3166_2"] for g, a in A1) == sorted(NE2CENSUS)
def dissolve(ringsets):
    """Union of polygons that share boundaries vertex for vertex: cancel every edge that appears in both directions."""
    key = lambda p: (round(p[0], 7), round(p[1], 7))
    edges = defaultdict(int); pts = {}
    for rings in ringsets:
        for r in rings:
            rr = list(r) if r[0] != r[-1] else list(r[:-1])
            for a, b in zip(rr, rr[1:] + rr[:1]):
                ka, kb = key(a), key(b); pts[ka], pts[kb] = a, b
                if edges.get((kb, ka)): edges[(kb, ka)] -= 1
                else: edges[(ka, kb)] += 1
    nxt = defaultdict(list); cancelled = 0
    for (a, b), n in edges.items():
        for _ in range(n): nxt[a].append(b)
    out = []
    while nxt:
        a0 = next(iter(nxt)); ring = [a0]; a = a0
        while True:
            b = nxt[a].pop()
            if not nxt[a]: del nxt[a]
            if b == a0: break
            ring.append(b); a = b
        out.append([pts[k] for k in ring] + [pts[ring[0]]])
    return out
def dp(pts, tol):
    if len(pts) < 5: return pts
    keep = [False] * len(pts); keep[0] = keep[-1] = True; stack = [(0, len(pts) - 1)]
    while stack:
        i, j = stack.pop(); (ax, ay), (bx, by) = pts[i], pts[j]; dx, dy = bx - ax, by - ay; L2 = dx * dx + dy * dy; best, bk = -1, -1
        for k in range(i + 1, j):
            px, py = pts[k]
            if L2 == 0: dd = (px - ax) ** 2 + (py - ay) ** 2
            else:
                t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L2)); dd = (px - ax - t * dx) ** 2 + (py - ay - t * dy) ** 2
            if dd > best: best, bk = dd, k
        if best > tol * tol: keep[bk] = True; stack += [(i, bk), (bk, j)]
    return [p for p, k in zip(pts, keep) if k]
def simp(rings, tol, min_area=0.0):
    out = []
    for r in rings:
        if min_area and abs(ne.ring_area_km2(r)) < min_area: continue
        s = dp(list(r), tol)
        if len(s) >= 4: out.append(ne.rounded(s, 3))
    return out

units = defaultdict(list); label = {}
for g, a in A1:
    u = NE2CENSUS[a["iso_3166_2"]]; units[u].append(g[1])
    if a["iso_3166_2"] not in ("IN-LA", "IN-TG"): label[u] = [round(a["longitude"], 3), round(a["latitude"], 3), a["name"]]
geo = {}
for u, ringsets in units.items():
    rings = dissolve(ringsets) if len(ringsets) > 1 else ringsets[0]
    geo[u] = {"rings_full": rings, "area_km2": ne.poly_area_km2(rings), "n_rings_in": sum(len(x) for x in ringsets), "n_rings": len(rings)}
assert geo["28"]["n_rings"] < geo["28"]["n_rings_in"] and geo["01"]["n_rings"] == 1, (geo["28"]["n_rings"], geo["01"]["n_rings"])
india = next(g for g, a in A0 if a["ADM0_A3"] == "IND")
res["geometry"] = {"outline_area_km2": ne.poly_area_km2(india[1]), "states_area_km2": sum(x["area_km2"] for x in geo.values()),
                   "units": {u: {"area_km2": round(x["area_km2"]), "n_rings": x["n_rings"], "label": label[u]} for u, x in geo.items()}}
res["geometry"]["not_in_states_km2"] = res["geometry"]["outline_area_km2"] - res["geometry"]["states_area_km2"]
TOL = 0.012
res["draw"] = {"states": {u: simp(x["rings_full"], TOL, 2.0) for u, x in geo.items()}, "outline": simp(india[1], TOL, 2.0),
               "neighbours": [], "tol_deg": TOL}
BB = (55.0, 0.0, 105.0, 42.0)
for g, a in A0:
    if not g or a["ADM0_A3"] == "IND": continue
    rr = [r for r in g[1] if max(x for x, y in r) > BB[0] and min(x for x, y in r) < BB[2] and max(y for x, y in r) > BB[1] and min(y for x, y in r) < BB[3]]
    rr = simp(rr, 0.03, 30.0)
    if rr: res["draw"]["neighbours"].append({"name": a["ADMIN"], "rings": rr})
# areas of state polygons by census unit (for density-free display only) and a cross-check with the census table names
for x in S:
    u = "25+26" if x["code"] in ("25", "26") else x["code"]; x["unit"] = u
res["checks"] = {"statement9": {"Indo-Aryan": 945052555, "Iranian": 21677, "Germanic": 259678, "Dravidian": 237840116, "Austro-Asiatic": 13493080, "Tibeto-Burman": 12257382, "Semito-Hamitic": 54947},
                 "statement2_scheduled_india": 1171103853, "statement2_scheduled_pct": {"01": 97.27, "12": 27.87, "13": 11.87, "15": 12.35, "17": 14.65, "33": 99.93}}
ok9 = {f["family"]: f["pop"] == res["checks"]["statement9"][f["family"]] for f in fams}
res["checks"]["statement9_match"] = ok9
res["checks"]["statement2_match"] = (res["india"]["scheduled_pop"] == 1171103853) and all(abs(next(x for x in S if x["code"] == s)["scheduled_share"] * 100 - v) < 0.006 for s, v in res["checks"]["statement2_scheduled_pct"].items())
res["seconds"] = round(time.time() - t0, 1)
(HERE / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
print("states", len(S), "india pop", T, "langs", res["india"]["n_languages"], "named MTs", res["india"]["n_mt_named"], "rows", res["india"]["n_mt_rows"])
print("checks", res["checks"]["statement9_match"], res["checks"]["statement2_match"])
print("geometry", {k: round(v) for k, v in res["geometry"].items() if k != "units"}, "points", sum(len(r) for v in res["draw"]["states"].values() for r in v), len(res["draw"]["outline"]))
print("seconds", res["seconds"])
