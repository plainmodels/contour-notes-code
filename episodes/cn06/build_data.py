"""cn06 data.json from experiments/cn06-languages/results.json (the Census of India 2011 C-16 computation and the Natural
Earth geometry) plus the figures read from the ORGI language paper (see factcheck.csv)."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; X = H.parent / "experiments/cn06-languages"
R = json.loads((X / "results.json").read_text())
NAME = {"01": "Jammu & Kashmir", "02": "Himachal Pradesh", "03": "Punjab", "04": "Chandigarh", "05": "Uttarakhand", "06": "Haryana", "07": "Delhi",
        "08": "Rajasthan", "09": "Uttar Pradesh", "10": "Bihar", "11": "Sikkim", "12": "Arunachal Pradesh", "13": "Nagaland", "14": "Manipur",
        "15": "Mizoram", "16": "Tripura", "17": "Meghalaya", "18": "Assam", "19": "West Bengal", "20": "Jharkhand", "21": "Odisha", "22": "Chhattisgarh",
        "23": "Madhya Pradesh", "24": "Gujarat", "25": "Daman & Diu", "26": "Dadra & Nagar Haveli", "27": "Maharashtra", "28": "Andhra Pradesh",
        "29": "Karnataka", "30": "Goa", "31": "Lakshadweep", "32": "Kerala", "33": "Tamil Nadu", "34": "Puducherry", "35": "Andaman & Nicobar Islands",
        "25+26": "Dadra & Nagar Haveli, Daman & Diu"}
# colours: Hindi in the channel gold; the mother tongues the census groups under Hindi in other golds; every other language its own hue
COL = {"Hindi": "#e8c170", "Rajasthani": "#f5e2b0", "Chhattisgarhi": "#c9952f", "Khortha/Khotta": "#a87d2c", "Pahari": "#f0cf86",
       "Bengali": "#6fb7d6", "Marathi": "#8fd19e", "Telugu": "#a98bd9", "Tamil": "#e8775a", "Gujarati": "#c6d67a", "Kannada": "#e0a3c0",
       "Malayalam": "#5fc4b4", "Odia": "#8f9be8", "Punjabi": "#d9a77a", "Kashmiri": "#b9cbe6", "Assamese": "#4fa98f", "Konkani": "#f09a7c",
       "Nepali": "#b8d86f", "Manipuri": "#d6a0e0", "Lushai/Mizo": "#9fc0a0", "Khasi": "#e6b8a0", "Nissi/Dafla": "#c0a8d8", "Konyak": "#9ab0c8",
       "Bhili/Bhilodi": "#d8c09a", "Varli": "#bfa886", "Urdu": "#7fa0c0"}
FAMCOL = {"Indo-Aryan": "#e8c170", "Dravidian": "#e8775a", "Austro-Asiatic": "#8fd19e", "Tibeto-Burman": "#6fb7d6"}
S = {x["code"]: x for x in R["states"]}; MU = R["merged_unit"]
units = []
for u, rings in R["draw"]["states"].items():
    x = MU if u == "25+26" else S[u]; lab = R["geometry"]["units"][u]["label"]
    units.append({"u": u, "name": NAME[u], "rings": rings, "lab": lab[:2], "area_km2": R["geometry"]["units"][u]["area_km2"], "pop": x["pop"],
                  "lang": x["largest_name"], "lang_share": round(x["largest_share"], 4), "mt": x["largest_mt_name"], "mt_share": round(x["largest_mt_share"], 4),
                  "mt_lang": x["largest_mt_lang"], "hindi": round(x["hindi_share"], 4), "written": round(x["hindi_written_share"], 4),
                  "gi": round(x["gi_lang"], 4), "gi_mt": round(x["gi_mt"], 4), "cov90": x["cover"]["0.9"], "fam": x["largest_family"], "sched": round(x["scheduled_share"], 4),
                  "col_lang": COL.get(x["largest_name"], "#a9b3c7"), "col_mt": COL.get(x["largest_mt_name"], "#a9b3c7"), "col_fam": FAMCOL.get(x["largest_family"], "#a9b3c7")})
I = R["india"]
data = {"units": units, "outline": R["draw"]["outline"], "neighbours": R["draw"]["neighbours"],
        "states": {x["code"]: {k: x[k] for k in ("pop", "largest_name", "largest_share", "second_name", "second_share", "third_name", "third_share", "largest_mt_name",
                                                  "largest_mt_share", "second_mt_name", "second_mt_share", "cover", "gi_lang", "gi_mt", "hindi_share", "hindi_written_share",
                                                  "others_share", "scheduled_share", "largest_family", "n_lang_1pct", "shares")} for x in R["states"]},
        "names": NAME, "india": {k: v for k, v in I.items() if k not in ("mt_top", "shares")}, "hindi": {k: R["hindi"][k] for k in ("pop", "share", "written", "written_share", "n_named_mt", "mts", "composition")},
        "homelands": R["homelands"], "largest_nowhere": R["largest_nowhere"], "families": R["families"], "lang_names": {l["code"]: l["name"] for l in I["languages"]},
        "geometry": {k: v for k, v in R["geometry"].items() if k != "units"}, "colours": COL, "famcol": FAMCOL}
# figures read from ORGI, Census of India 2011, Paper 1 of 2018 "Language: India, States and Union Territories" (factcheck.csv)
data["paper"] = {"raw_returns": 19569, "rationalised": 1369, "unclassified": 1474, "mt_10000": 270, "languages": 121, "scheduled": 22, "non_scheduled": 99,
                 "scheduled_pct": 96.71, "other_pct": 3.29, "family_pct": {"Indo-Aryan": 78.05, "Dravidian": 19.64, "Austro-Asiatic": 1.11, "Tibeto-Burman": 1.01},
                 "family_n": {"Indo-Aryan": 21, "Dravidian": 17, "Austro-Asiatic": 14, "Tibeto-Burman": 66}}
data["mospi"] = {"districts_2011": 640, "states_uts_2011": 35}
# checks between the paper and our computation from the table
assert I["n_mt_named"] == data["paper"]["mt_10000"] and I["n_languages"] == data["paper"]["languages"]
assert abs(I["scheduled_share"] * 100 - data["paper"]["scheduled_pct"]) < 0.01   # 96.717 computed; the paper prints 96.71
for f in R["families"]:
    if f["family"] in data["paper"]["family_pct"]: assert abs(f["share"] * 100 - data["paper"]["family_pct"][f["family"]]) < 0.006 and f["n"] == data["paper"]["family_n"][f["family"]], f
(H / "data.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
print(round((H / "data.json").stat().st_size / 1e3), "KB", len(units), "units")
print(sorted(set(u["lang"] for u in units)), sorted(set(u["mt"] for u in units)))
