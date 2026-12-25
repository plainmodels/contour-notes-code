"""Write cn06/storyboard.json. Every number comes from data.json (the Census of India 2011 C-16 computation in
experiments/cn06-languages) or from the ORGI language paper as recorded in data.json["paper"] (factcheck.csv)."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; D = json.loads((H / "data.json").read_text())
pc = lambda x, nd=1: f"{x * 100:.{nd}f}"
n0 = lambda x: f"{round(x):,}"
SAY = {"Chhattisgarhi": "Chhattees-garhee", "Chhattisgarh": "Chhattees-garh", "Khortha": "Kor-ta", "Konyak": "Kon-yak", "Nissi": "Nee-see", "Lushai": "Loo-shy",
       "Magahi": "Ma-ga-hee", "Bhojpuri": "Bhoj-poori", "Maithili": "My-tilly", "Santali": "Saan-taalee", "Odia": "Or-ree-ya", "Odisha": "Or-ree-sha", "Meghalaya": "Meg-ha-laya",
       "Arunachal": "Aroo-naa-chal", "Konkani": "Kon-ka-nee", "Haryanvi": "Har-yaan-vee", "Pahari": "Pa-haa-ree", "Rajasthani": "Raja-staa-nee", "Rajasthan": "Raja-staan",
       "Jharkhand": "Jaar-khand", "Himachal": "Hi-maa-chal", "Puducherry": "Pudu-cherry", "Lakshadweep": "Luck-shud-weep", "Tibeto-Burman": "Tibbeto-Burman",
       "Kashmiri": "Kash-meeri", "Mizoram": "Mee-zo-ram", "Manipuri": "Mani-poori", "Manipur": "Mani-poor", "Gondi": "Gon-dee", "Dogri": "Dog-ree", "Sindhi": "Sin-dee",
       "Malayalam": "Mala-yaa-lam", "Kannada": "Kan-na-da", "Nagaland": "Naga-land", "Austro-Asiatic": "Austro-Asiatic", "Khasi": "Kaa-see", "Garo": "Gaa-ro",
       "Ao": "Ow", "Lotha": "Lo-ta", "Angami": "Ang-gaa-mee", "Dravidian": "Dra-vidian", "Bhili": "Bee-lee", "Uttar Pradesh": "Uttar Pra-desh", "Madhya Pradesh": "Madh-ya Pra-desh",
       "Andhra Pradesh": "Aandhra Pra-desh", "Telangana": "Tel-ang-ana", "Ladakh": "La-daak", "Bihar": "Bi-haar", "Gujarati": "Gooja-raatee"}
OUT = []
def beat(id, chapter, scene, p, text, visual):
    b = {"id": id, "chapter": chapter, "scene": scene, "p": p, "text": text, "visual": visual}
    say = text
    for k in sorted(SAY, key=len, reverse=True): say = say.replace(k, SAY[k])
    if say != text: b["say"] = say
    OUT.append(b)
I = D["india"]; HI = D["hindi"]; PA = D["paper"]; ST = D["states"]; NM = D["names"]; U = {u["u"]: u for u in D["units"]}
L = {l["name"]: l for l in I["languages"]}; LN = D["lang_names"]
st = lambda c: ST[c]
def share(c, lang): code = next(k for k, v in LN.items() if v == lang); return ST[c]["shares"].get(code, 0)
INDIA = [66.0, 6.0, 99.0, 37.6]
HEAD_C = "Census of India 2011, Table C-16 · Office of the Registrar General & Census Commissioner, India"
SRC = "Census of India 2011, Table C-16, ORGI"
n_maj = I["n_states_majority"]; n_nomaj = 35 - n_maj
n_h50 = sum(1 for c, x in ST.items() if x["hindi_share"] > 0.5)
WORD = {11: "eleven", 7: "seven", 6: "six"}
hm = {m["name"]: m for m in HI["mts"]}

# map labels: [unit, text, dx, dy, px]
LANG_LABELS = [["01", "Kashmiri", 0, 0], ["03", "Punjabi", -34, 14], ["08", "Hindi", 0, 0], ["09", "Hindi", 0, 0], ["23", "Hindi", 0, 0], ["10", "Hindi", 0, 0],
               ["19", "Bengali", 34, 46], ["21", "Odia", 24, 0], ["24", "Gujarati", 0, 0], ["27", "Marathi", 0, 0], ["28", "Telugu", 0, 0], ["29", "Kannada", 0, 0],
               ["32", "Malayalam", -90, 20, 22, True], ["33", "Tamil", 6, 0], ["18", "Assamese", 0, 0], ["22", "Hindi", -20, 40], ["20", "Hindi", 0, 0], ["02", "Hindi", 34, -14, 20]]
MT_LABELS = [["01", "Kashmiri", 0, 0], ["03", "Punjabi", -34, 14], ["08", "Rajasthani", 0, 0], ["09", "Hindi", 0, 0], ["23", "Hindi", 0, 0], ["10", "Hindi", 0, 0],
             ["19", "Bengali", 34, 46], ["21", "Odia", 24, 0], ["24", "Gujarati", 0, 0], ["27", "Marathi", 0, 0], ["28", "Telugu", 0, 0], ["29", "Kannada", 0, 0],
             ["32", "Malayalam", -90, 20, 22, True], ["33", "Tamil", 6, 0], ["18", "Assamese", 0, 0], ["22", "Chhattisgarhi", -30, 66, 22], ["20", "Khortha", 0, 0], ["02", "Pahari", 34, -14, 20]]

# ---------------- hook ----------------
beat("b01", "", "cn06_map", {"view": INDIA, "key": "lang", "labels": LANG_LABELS, "labelsAt": 0.12, "labelStep": 0.03, "head": HEAD_C,
                             "panel": {"at": 0.3, "lines": [{"t": "largest language in each", "px": 30, "col": "#a9b3c7"}, {"t": "State and Union Territory", "px": 30, "col": "#a9b3c7"}, {"gap": 20},
                                                            {"t": f"Hindi: {pc(I['hindi_share'])}% of India", "px": 52, "serif": True, "col": "#e8c170", "at": 0.5},
                                                            {"t": f"largest in {I['n_states_hindi_largest']} of 35", "px": 36, "at": 0.6},
                                                            {"t": f"{I['n_distinct_largest']} languages lead somewhere", "px": 36, "at": 0.7}]}},
     f"This is India in 2011, each state and union territory coloured by the language that most people there gave as their mother tongue in the census. {I['n_distinct_largest']} different languages come first somewhere. The biggest colour is Hindi, the largest language in {I['n_states_hindi_largest']} of the 35 states and union territories. Across the whole country, {pc(I['hindi_share'])} percent of people gave a mother tongue that the census counts as Hindi.",
     "India by largest language per state")
beat("b02", "", "cn06_map", {"view": INDIA, "key": "lang", "key2": "mt", "swap": [0.3, 0.55], "labels": LANG_LABELS, "labels2": MT_LABELS, "fillAt": -1, "head": HEAD_C,
                             "hl": {"units": ["08", "22", "20", "02"], "col": "#f4ead2", "at": 0.5, "lw": 3.5},
                             "panel": {"at": 0.05, "lines": [{"t": "the same table, one step earlier:", "px": 30, "col": "#a9b3c7"}, {"t": "the names people gave", "px": 30, "col": "#a9b3c7"}, {"gap": 20},
                                                             {"t": f"“Hindi”: {pc(HI['written_share'])}% of India", "px": 52, "serif": True, "col": "#e8c170", "at": 0.6},
                                                             {"t": f"largest in {I['n_states_hindi_written_largest']} of 35", "px": 36, "at": 0.65}]},
                             "legend": [{"col": "#e8c170", "txt": "Hindi"}, {"col": "#f5e2b0", "txt": "other golds: grouped under Hindi by the census"}], "legendAt": 0.6},
     f"Now the same census, the same people, one step earlier. Alongside its 121 languages, the census also publishes the names people actually gave. Map those instead, and Rajasthan turns to Rajasthani, Chhattisgarh to Chhattisgarhi, Jharkhand to Khortha, and Himachal Pradesh to Pahari. The name Hindi itself comes first in {I['n_states_hindi_written_largest']} of the 35, and accounts for {pc(HI['written_share'])} percent of India. Both maps come from one table. The difference is how the census groups the names.",
     "the same map crossfading to the largest mother tongue")
beat("b03", "", "title", {"title": ["India's languages,", "mapped"], "sub": "from the Census of India 2011, Table C-16: population by mother tongue"},
     "So how many languages does India speak, and where? It depends on how you count, and the census counts in more than one way.", "title card")
beat("b04", "In this video", "bullets", {"head": "We will find out", "items": ["How the census counts a mother tongue", "How many languages each state needs", "What the census groups under Hindi", "Where languages and state lines meet"]},
     "We will look at how the census counts a mother tongue, how many languages each state needs to cover its people, what the census groups under Hindi, and where languages and state lines meet.",
     "four bullets")

# ---------------- 1 ----------------
ch = "1 · Counting tongues"
beat("b05", ch, "quote", {"lines": ["“Mother tongue is the language", "spoken in childhood by the person’s", "mother to the person.”"], "hl": [0], "src_short": "Question 10",
                          "src": "Census of India 2011, household schedule, question 10 · instructions quoted in ORGI, Paper 1 of 2018, “Language”",
                          "foot": "asked of every person, in every household"},
     "The 2011 census asked every person in India the same question, number ten on the household form: mother tongue. The instructions define it as the language spoken in childhood by the person's mother to the person. If the mother died in infancy, it is the language mainly spoken at home in childhood.",
     "quote card: the definition")
beat("b06", ch, "quote", {"lines": ["“You are not expected to determine if the", "language returned by a person is a dialect", "of another language.”", "“You should not try to establish any", "relationship between religion and mother tongue.”"], "hl": [0, 1],
                          "src": "Instructions to enumerators, Census of India 2011 · quoted in ORGI, Paper 1 of 2018, “Language”", "src_short": "the enumerators' rules"},
     "Enumerators were told to write the answer down in full, exactly as given. They were not to decide whether it was a dialect of another language, not to connect it with religion, and not to argue with anyone about it.",
     "quote card: the enumerators' rules")
beat("b07", ch, "cn06_funnel", {"head": "from the answers to the tables · ORGI, Paper 1 of 2018, General Note",
                                "rows": [{"n": n0(PA["raw_returns"]), "txt": "different names written down", "sub": "the raw returns", "frac": 1.0},
                                         {"n": n0(PA["rationalised"]), "txt": "mother tongues after linguistic scrutiny", "sub": f"plus {n0(PA['unclassified'])} names left unclassified", "frac": PA["rationalised"] / PA["raw_returns"]},
                                         {"n": str(PA["mt_10000"]), "txt": "mother tongues listed by name", "sub": "each with 10,000 or more speakers across India", "frac": PA["mt_10000"] / PA["raw_returns"]},
                                         {"n": str(PA["languages"]), "txt": "languages, each grouping mother tongues", "sub": f"{PA['scheduled']} in the Eighth Schedule of the Constitution, {PA['non_scheduled']} others", "frac": PA["languages"] / PA["raw_returns"]}],
                                "foot": "bar lengths to scale"},
     f"That produced {n0(PA['raw_returns'])} different names. The census office put them through linguistic scrutiny and rationalised them into {n0(PA['rationalised'])} mother tongues, leaving {n0(PA['unclassified'])} names unclassified. Mother tongues with at least ten thousand speakers across the country, {PA['mt_10000']} of them, are listed by name. And those are grouped into {PA['languages']} languages: {PA['scheduled']} listed in the Eighth Schedule of the Constitution, known as the scheduled languages, and {PA['non_scheduled']} others.",
     "funnel from names to languages")
top = I["languages"][:10]; cv = I["cover"]
beat("b08", ch, "cn06_bars", {"head": f"share of India's {n0(I['pop'])} people, by language of mother tongue · {SRC}", "max": 0.45, "x0": 560, "bw": 1000, "lh": 66, "bh": 46, "y0": 230, "step": 0.04,
                              "rows": [{"label": l["name"], "value": l["share"], "txt": f"{pc(l['share'])}%", "col": "#e8c170" if l["name"] == "Hindi" else "#a9b3c7"} for l in top],
                              "foot": f"from the largest down: {cv['0.5']} languages cover half of India, {cv['0.9']} cover 90%, {cv['0.99']} cover 99% · the 22 scheduled languages: {pc(I['scheduled_share'])}%"},
     f"Here are the ten largest. Hindi, {pc(top[0]['share'])} percent. Then Bengali at {pc(top[1]['share'])}, Marathi {pc(top[2]['share'])}, Telugu {pc(top[3]['share'])}, Tamil {pc(top[4]['share'])}, Gujarati {pc(top[5]['share'])}, Urdu {pc(top[6]['share'])}, and Kannada, Odia and Malayalam each between two and four percent. Add them up from the largest down, and two languages cover half of India. It takes {cv['0.9']} to reach ninety percent, and {cv['0.99']} to reach ninety-nine. The 22 scheduled languages together are the mother tongue of {pc(I['scheduled_share'])} percent of people.",
     "bars: ten largest languages, with the coverage counts")

# ---------------- 2 ----------------
ch = "2 · One colour per state"
k, up, ng, ar = st("32"), st("09"), st("13"), st("12")
beat("b10", ch, "cn06_map", {"view": INDIA, "key": "seq", "seq": {"key": "lang_share", "min": 0.1, "max": 1.0, "col": "#e8c170", "gamma": 1.2}, "head": HEAD_C,
                             "labels": [["32", f"{pc(k['largest_share'], 0)}%", -14, 0, 22], ["09", f"{pc(up['largest_share'], 0)}%", 0, 0], ["13", f"{pc(ng['largest_share'], 0)}%", 60, 40, 22, True],
                                        ["12", f"{pc(ar['largest_share'], 0)}%", 0, -6, 22], ["18", f"{pc(st('18')['largest_share'], 0)}%", 0, 0, 22], ["29", f"{pc(st('29')['largest_share'], 0)}%", 0, 0],
                                        ["27", f"{pc(st('27')['largest_share'], 0)}%", 0, 0], ["03", f"{pc(st('03')['largest_share'], 0)}%", 0, 0], ["19", f"{pc(st('19')['largest_share'], 0)}%", -10, 30]],
                             "labelsAt": 0.15, "labelCol": "#f4ead2",
                             "ramp": {"title": "share of the largest language", "lo": "10%", "hi": "100%", "y": 330, "col": "#e8c170", "gamma": 1.2, "at": 0.05},
                             "panel": {"y": 500, "at": 0.35, "lines": [{"t": f"Kerala: {pc(k['largest_share'])}% Malayalam", "px": 34}, {"t": f"Uttar Pradesh: {pc(up['largest_share'])}% Hindi", "px": 34},
                                                                         {"gap": 14}, {"t": f"Nagaland: {pc(ng['largest_share'])}% Konyak,", "px": 34, "at": 0.6}, {"t": "the largest of all its languages", "px": 28, "col": "#a9b3c7", "at": 0.6}]}},
     f"How strongly does the first language lead? Shade each state by its share. Kerala is the deepest: {pc(k['largest_share'])} percent of its people gave Malayalam. Uttar Pradesh is {pc(up['largest_share'])} percent Hindi. At the other end is Nagaland, where the largest language, Konyak, is the mother tongue of just {pc(ng['largest_share'])} percent.",
     "map shaded by the largest language's share")
COV = [("32", "Kerala"), ("09", "Uttar Pradesh"), ("33", "Tamil Nadu"), ("19", "West Bengal"), ("27", "Maharashtra"), ("29", "Karnataka"), ("18", "Assam"), ("17", "Meghalaya"), ("14", "Manipur"), ("12", "Arunachal Pradesh"), ("13", "Nagaland")]
rows = []
for c, nm in COV:
    v = st(c)["cover"]["0.9"]
    rows.append({"label": nm, "value": v if v else 17, "txt": f"{v}" if v else "never*", "col": "#6fb7d6" if v else "#e8775a", "hatch": not v})
beat("b11", ch, "cn06_bars", {"head": f"how many languages it takes to cover 90% of the people · {SRC}", "max": 17, "x0": 560, "bw": 900, "lh": 66, "bh": 44, "y0": 230, "step": 0.04, "rows": rows,
                              "foot": f"*{pc(ng['others_share'], 0)}% of Nagaland gave mother tongues the census puts under “other languages”, not listed by name"},
     f"Another way to see it: how many languages does it take to cover ninety percent of a state's people? In Kerala and Uttar Pradesh, one. In Tamil Nadu and West Bengal, two. Maharashtra needs {st('27')['cover']['0.9']}, Karnataka and Assam {st('29')['cover']['0.9']}. Manipur needs {st('14')['cover']['0.9']} and Arunachal Pradesh {st('12')['cover']['0.9']}. In Nagaland you never get there with named languages: {pc(ng['others_share'], 0)} percent of its people gave mother tongues that the census puts under other languages.",
     "bars: languages needed for 90 percent")
gi = I["gi_lang"]
beat("b12", ch, "cn06_map", {"view": INDIA, "key": "seq", "seq": {"key": "gi", "min": 0.0, "max": 0.95, "col": "#6fb7d6", "gamma": 1.0}, "head": HEAD_C,
                             "labels": [["32", f"{pc(k['gi_lang'], 0)}%", -14, 0, 22], ["13", f"{pc(ng['gi_lang'], 0)}%", 60, 40, 22, True], ["12", f"{pc(ar['gi_lang'], 0)}%", 0, -6, 22],
                                        ["09", f"{pc(up['gi_lang'], 0)}%", 0, 0], ["29", f"{pc(st('29')['gi_lang'], 0)}%", 0, 0], ["27", f"{pc(st('27')['gi_lang'], 0)}%", 0, 0], ["20", f"{pc(st('20')['gi_lang'], 0)}%", 0, 0]],
                             "labelsAt": 0.25, "ramp": {"title": "chance two people differ in language", "lo": "0%", "hi": "95%", "y": 330, "col": "#6fb7d6", "at": 0.05},
                             "panel": {"y": 500, "at": 0.45, "lines": [{"t": f"India as a whole: {pc(gi, 0)}%", "px": 40, "serif": True, "col": "#6fb7d6"}, {"t": "Greenberg's diversity index,", "px": 28, "col": "#a9b3c7"}, {"t": "on the 121 languages", "px": 28, "col": "#a9b3c7"}]}},
     f"One number sums this up. Pick two people at random in a state: what is the chance their languages differ? This is Greenberg's diversity index. In Kerala it is {pc(k['gi_lang'], 0)} percent. In Uttar Pradesh, {pc(up['gi_lang'], 0)}. In Arunachal Pradesh, {pc(ar['gi_lang'], 0)}, and in Nagaland, {pc(ng['gi_lang'], 0)}. For India as a whole it is {pc(gi, 0)} percent: two Indians picked at random will usually have different mother-tongue languages.",
     "map shaded by diversity")
beat("b13", ch, "statement", {"lines": [f"{pc(I['not_state_largest_lang'], 0)}% of Indians", "have a language other than", "the largest one of their state"], "accent": [0],
                              "sub": f"counted by mother tongue instead of language: {pc(I['not_state_largest_mt'], 0)}% · computed from Table C-16"},
     f"And across the country, {pc(I['not_state_largest_lang'], 1)} percent of Indians, about one in six, have a mother tongue whose language is not the largest of the state they were counted in. Count by mother tongue instead of language, and it is {pc(I['not_state_largest_mt'], 0)} percent, about one in three.",
     "statement: people outside their state's largest language")

# ---------------- 3 ----------------
ch = "3 · What the census groups under Hindi"
mts = HI["mts"]; named = [m for m in mts if m["name"] != "Others"]
rest_named = sum(m["of_hindi"] for m in named[8:]); oth = next(m for m in mts if m["name"] == "Others")
DISP = {"Magadhi/Magahi": "Magadhi/Magahi", "Khortha/Khotta": "Khortha/Khotta", "Bundeli/Bundel khandi": "Bundeli"}
rowsH = [{"label": "“Hindi”" if m["name"] == "Hindi" else DISP.get(m["name"], m["name"]), "value": m["of_hindi"], "txt": f"{pc(m['of_hindi'])}%", "col": "#e8c170" if m["name"] == "Hindi" else "#f5e2b0"} for m in named[:8]]
rowsH.append({"label": f"{len(named) - 8} more by name", "value": rest_named, "txt": f"{pc(rest_named)}%", "col": "#f5e2b0"})
rowsH.append({"label": "others", "value": oth["of_hindi"], "txt": f"{pc(oth['of_hindi'])}%", "col": "#a9b3c7"})
beat("b14", ch, "cn06_bars", {"head": f"the {n0(HI['pop'])} people the census counts as Hindi, by the mother tongue they gave · {SRC}", "max": 0.65, "x0": 600, "bw": 960, "lh": 66, "bh": 44, "y0": 230, "step": 0.04, "rows": rowsH},
     f"So what is inside Hindi? In 2011, {HI['pop'] / 1e6:.0f} million people gave a mother tongue that the census groups under Hindi. {pc(hm['Hindi']['of_hindi'], 0)} percent of them gave the name Hindi itself. The rest gave {HI['n_named_mt'] - 1} other names listed by the census: Bhojpuri, {pc(hm['Bhojpuri']['of_hindi'])} percent, Rajasthani {pc(hm['Rajasthani']['of_hindi'])}, Chhattisgarhi {pc(hm['Chhattisgarhi']['of_hindi'])}, Magahi, Haryanvi, Khortha, Marwari, and more, plus smaller ones grouped as others.",
     "bars: the mother tongues inside Hindi")
beat("b15", ch, "quote", {"lines": ["“Maithili figure has been extracted", "from Hindi language from 1971 census", "to 1991 census since it was one of the", "mother tongues grouped under Hindi", "during the period.”"], "hl": [3],
                          "src": "ORGI, Paper 1 of 2018, “Language”, note to Statement 7 (growth of scheduled languages)", "src_short": "the census on Maithili",
                          "foot": f"Maithili in 2011: {L['Maithili']['pop'] / 1e6:.1f} million people, {pc(share('10', 'Maithili'))}% of Bihar, a scheduled language of its own"},
     f"Groupings can change. Maithili used to be one of the mother tongues grouped under Hindi; the census now counts it as a scheduled language of its own, and when it compares old censuses it takes Maithili out of Hindi's past totals. In 2011, {L['Maithili']['pop'] / 1e6:.1f} million people gave Maithili, {pc(share('10', 'Maithili'))} percent of Bihar.",
     "quote card: the Maithili note")
SH = [("09", 0, 0), ("08", 0, 0), ("23", 0, 0), ("10", 0, 0), ("03", 0, 0), ("19", -10, 30), ("24", 0, 0), ("27", 0, 0), ("21", 0, 0), ("20", 0, 0), ("22", 0, 0), ("28", 0, 0)]
beat("b16", ch, "cn06_map", {"view": INDIA, "key": "seq", "seq": {"key": "hindi", "min": 0.0, "max": 1.0, "col": "#e8c170"}, "head": HEAD_C,
                             "labels": [[c, f"{pc(U[c]['hindi'], 0)}%", dx, dy] for c, dx, dy in SH], "labelsAt": 0.3, "labelStep": 0.04,
                             "hl": {"units": [u["u"] for u in D["units"] if u["hindi"] > 0.5], "col": "#f4ead2", "at": 0.15, "lw": 2.5},
                             "ramp": {"title": "share counted as Hindi", "lo": "0%", "hi": "100%", "y": 330, "col": "#e8c170", "at": 0.05},
                             "legend": [{"line": True, "col": "#f4ead2", "txt": "over half counted as Hindi"}],
                             "panel": {"y": 500, "at": 0.5, "lines": [{"t": f"Punjab {pc(st('03')['hindi_share'], 0)}% · Gujarat {pc(st('24')['hindi_share'], 0)}%", "px": 32},
                                                                         {"t": f"West Bengal {pc(st('19')['hindi_share'], 0)}% · Odisha {pc(st('21')['hindi_share'], 0)}%", "px": 32},
                                                                         {"t": f"Maharashtra {pc(st('27')['hindi_share'], 0)}%", "px": 32}]}},
     f"Now map Hindi as the census groups it. Over half of people in {WORD.get(n_h50, n_h50)} states and union territories, a single block across the north and centre, from Himachal Pradesh and Rajasthan to Bihar, Jharkhand and Chhattisgarh. And its edge follows state lines closely. Across the border it falls to {pc(st('03')['hindi_share'], 0)} percent in Punjab, {pc(st('24')['hindi_share'], 0)} in Gujarat, {pc(st('27')['hindi_share'], 0)} in Maharashtra, {pc(st('21')['hindi_share'], 0)} in Odisha and {pc(st('19')['hindi_share'], 0)} in West Bengal.",
     "map: Hindi share by state, the over-half block outlined")
beat("b17", ch, "cn06_map", {"view": INDIA, "key": "seq", "seq": {"key": "hindi", "min": 0.0, "max": 1.0, "col": "#e8c170"}, "key2": "seq", "seq2": {"key": "written", "min": 0.0, "max": 1.0, "col": "#e8c170"},
                             "swap": [0.08, 0.35], "fillAt": -1, "head": HEAD_C,
                             "labels": [[c, f"{pc(U[c]['hindi'], 0)}%", dx, dy] for c, dx, dy in SH[:4] + [("02", 0, 0), ("22", 0, 0), ("20", 0, 0)]],
                             "labels2": [[c, f"{pc(U[c]['written'], 0)}%", dx, dy] for c, dx, dy in SH[:4] + [("02", 0, 0), ("22", 0, 0), ("20", 0, 0)]],
                             "ramp": {"title": "share who gave the name “Hindi”", "lo": "0%", "hi": "100%", "y": 330, "col": "#e8c170", "at": 0.0},
                             "panel": {"y": 500, "at": 0.4, "lines": [{"t": f"Uttar Pradesh {pc(st('09')['hindi_share'], 0)}% → {pc(st('09')['hindi_written_share'], 0)}%", "px": 32},
                                                                         {"t": f"Rajasthan {pc(st('08')['hindi_share'], 0)}% → {pc(st('08')['hindi_written_share'], 0)}%", "px": 32},
                                                                         {"t": f"Bihar {pc(st('10')['hindi_share'], 0)}% → {pc(st('10')['hindi_written_share'], 0)}%", "px": 32},
                                                                         {"t": f"Chhattisgarh {pc(st('22')['hindi_share'], 0)}% → {pc(st('22')['hindi_written_share'], 0)}%", "px": 32}]}},
     f"Switch to the name Hindi as people wrote it, and the block thins out. Uttar Pradesh goes from {pc(st('09')['hindi_share'], 0)} to {pc(st('09')['hindi_written_share'], 0)} percent, and Madhya Pradesh from {pc(st('23')['hindi_share'], 0)} to {pc(st('23')['hindi_written_share'], 0)}. Rajasthan falls from {pc(st('08')['hindi_share'], 0)} to {pc(st('08')['hindi_written_share'], 0)}, Bihar from {pc(st('10')['hindi_share'], 0)} to {pc(st('10')['hindi_written_share'], 0)}, and Chhattisgarh from {pc(st('22')['hindi_share'], 0)} to {pc(st('22')['hindi_written_share'], 0)}.",
     "map crossfading from grouped Hindi to Hindi as written")
TB = [("08", "Rajasthan"), ("22", "Chhattisgarh"), ("02", "Himachal Pradesh"), ("20", "Jharkhand"), ("10", "Bihar")]
MTD = {"Khortha/Khotta": "Khortha"}
beat("b18", ch, "table", {"head": f"states where Hindi is the largest language, but another name comes first · {SRC}", "x0": 200, "y0": 270, "lh": 84, "cols": [0, 880, 1160, 1500],
                          "hdr": ["State", "largest mother tongue", "Hindi, grouped", "“Hindi” as written"],
                          "rows": [[nm, f"{MTD.get(st(c)['largest_mt_name'], st(c)['largest_mt_name'])} {pc(st(c)['largest_mt_share'])}%" if st(c)["largest_mt_name"] != "Hindi" else f"“Hindi” {pc(st(c)['largest_mt_share'])}%, Bhojpuri {pc(st(c)['second_mt_share'])}%",
                                    f"{pc(st(c)['hindi_share'])}%", f"{pc(st(c)['hindi_written_share'])}%"] for c, nm in TB], "hl": [4],
                          "foot": "Bihar: “Hindi” as written still comes first, by less than one point"},
     f"Here are the states where it matters most. In Rajasthan, Rajasthani comes first at {pc(st('08')['largest_mt_share'])} percent. In Chhattisgarh, Chhattisgarhi, {pc(st('22')['largest_mt_share'])}. In Himachal Pradesh, Pahari, and in Jharkhand, Khortha. And in Bihar it is almost a tie: {pc(st('10')['largest_mt_share'])} percent gave Hindi and {pc(st('10')['second_mt_share'])} percent Bhojpuri.",
     "table: Hindi grouped vs as written")
GT = [("02", "Himachal Pradesh"), ("10", "Bihar"), ("08", "Rajasthan"), ("05", "Uttarakhand"), ("32", "Kerala"), ("33", "Tamil Nadu")]
beat("b18b", ch, "table", {"head": f"diversity index (chance two people differ), on languages and on mother tongues · computed from Table C-16", "x0": 260, "y0": 270, "lh": 80, "cols": [0, 900, 1340],
                           "hdr": ["", "by the 121 languages", "by mother tongue"],
                           "rows": [["India", f"{pc(I['gi_lang'], 0)}%", f"{pc(I['gi_mt'], 0)}%"]] + [[nm, f"{pc(st(c)['gi_lang'], 0)}%", f"{pc(st(c)['gi_mt'], 0)}%"] for c, nm in GT], "hl": [1, 2, 3],
                           "foot": "each language's unnamed “others” counted as one mother tongue, so the right-hand column is a lower bound"},
     f"The grouping changes the diversity index too. Measured on mother tongues instead of languages, India rises from {pc(I['gi_lang'], 0)} to {pc(I['gi_mt'], 0)} percent. Himachal Pradesh jumps from {pc(st('02')['gi_lang'], 0)} to {pc(st('02')['gi_mt'], 0)}, Bihar from {pc(st('10')['gi_lang'], 0)} to {pc(st('10')['gi_mt'], 0)}, and Rajasthan from {pc(st('08')['gi_lang'], 0)} to {pc(st('08')['gi_mt'], 0)}. Kerala and Tamil Nadu barely move: there, almost everyone gave the name of the language itself.",
     "table: diversity by language and by mother tongue")
beat("b19", ch, "statement", {"lines": [f"grouped: Hindi {pc(I['hindi_share'])}% of India", f"as written: “Hindi” {pc(HI['written_share'])}%", "same people, same table"], "accent": [2],
                              "sub": "the census reports both; this video does not choose between them"},
     "Neither number is the wrong one. The names are what people said; the grouping is the census's own linguistic classification, and the census publishes both side by side. Which one you quote changes the map of India.",
     "statement: both numbers")

# ---------------- 4 ----------------
ch = "4 · Languages and state lines"
HL = [h for h in D["homelands"] if h["name"] not in ("Urdu", "Maithili", "Bhili/Bhilodi", "Santali")][:12]
rowsHL = [{"label": f"{h['name']}", "value": h["main_share"], "txt": f"{pc(h['main_share'], 0)}% in {NM[h['main_state']]}", "col": "#e8c170" if h["name"] == "Hindi" else "#8fd19e"} for h in sorted(HL, key=lambda h: -h["main_share"])]
beat("b20", ch, "cn06_bars", {"head": f"share of each language's speakers counted in the State/UT where most of them live · {SRC}", "max": 1.0, "x0": 420, "bw": 820, "lh": 62, "bh": 42, "y0": 220, "step": 0.035, "tpx": 30, "track": True, "rows": rowsHL},
     f"Most of India's big languages are concentrated in one state. {pc(next(h for h in HL if h['name'] == 'Assamese')['main_share'], 0)} percent of Assamese speakers were counted in Assam, and {pc(next(h for h in HL if h['name'] == 'Kashmiri')['main_share'], 0)} percent of Kashmiri speakers in Jammu and Kashmir. Gujarati, Marathi, Kannada, Malayalam, Odia and Tamil are all above ninety percent in their own state, and Telugu is {pc(next(h for h in HL if h['name'] == 'Telugu')['main_share'], 0)} percent in Andhra Pradesh as it was in 2011. Hindi is the exception: its largest state, Uttar Pradesh, holds {pc(next(h for h in HL if h['name'] == 'Hindi')['main_share'], 0)} percent of its speakers.",
     "bars: share in the main state")
NOMAJ = [u for u in D["units"] if u["lang_share"] <= 0.5]
beat("b21", ch, "cn06_map", {"view": INDIA, "key": "lang", "only": [u["u"] for u in NOMAJ], "head": HEAD_C, "fillAt": 0.05,
                             "labels": [["18", f"Assamese {pc(st('18')['largest_share'], 0)}%", 0, 0, 22], ["17", f"Khasi {pc(st('17')['largest_share'], 0)}%", -30, 38, 20, True],
                                        ["12", f"Nissi/Dafla {pc(st('12')['largest_share'], 0)}%", 0, -10, 20], ["13", f"Konyak {pc(st('13')['largest_share'], 0)}%", 70, 46, 20, True],
                                        ["35", f"Bengali {pc(st('35')['largest_share'], 0)}%", -70, 0, 20, True], ["25+26", f"Dadra & N. H.: Bhili {pc(st('26')['largest_share'], 0)}%", -120, 20, 20, True]],
                             "labelsAt": 0.2, "labelStep": 0.08,
                             "panel": {"y": 300, "at": 0.1, "lines": [{"t": f"{n_maj} of 35 have a language", "px": 40, "serif": True}, {"t": "spoken by more than half", "px": 40, "serif": True},
                                                                         {"gap": 24}, {"t": "coloured: the places where", "px": 30, "col": "#a9b3c7"}, {"t": "no language has a majority", "px": 30, "col": "#a9b3c7"},
                                                                         {"gap": 24}, {"t": "Dadra & Nagar Haveli and Daman & Diu", "px": 22, "col": "#a9b3c7"}, {"t": "share one outline in this map data", "px": 22, "col": "#a9b3c7"}]}},
     f"In {n_maj} of the 35 states and union territories, one language is the mother tongue of more than half the people. The others are here: Assam, where Assamese is {pc(st('18')['largest_share'])} percent, Meghalaya, Arunachal Pradesh, Nagaland, the Andaman and Nicobar Islands, and Dadra and Nagar Haveli.",
     "map: units without a majority language")
LNW = D["largest_nowhere"][:6]
beat("b22", ch, "cn06_bars", {"head": f"the largest languages that are not the largest in any State/UT · {SRC}", "max": 52e6, "x0": 420, "bw": 820, "lh": 76, "bh": 50, "y0": 240, "step": 0.05, "tpx": 30,
                              "rows": [{"label": x["name"], "value": x["pop"], "txt": f"{x['pop'] / 1e6:.1f} m · highest: {pc(x['top_state'][0], 0)}% of {NM[x['top_state'][1]]}", "col": "#6fb7d6" if x["scheduled"] else "#a9b3c7"} for x in LNW],
                              "foot": "blue: scheduled languages"},
     f"Some languages lead nowhere. Urdu, the seventh largest language in India, with {L['Urdu']['pop'] / 1e6:.1f} million speakers, is spread across many states and is the first language in none; its highest share is {pc(LNW[0]['top_state'][0], 0)} percent, in Karnataka. Maithili, Santali, Gondi, Sindhi and Dogri are the same: Dogri is {pc(share('01', 'Dogri'), 0)} percent of Jammu and Kashmir, and Santali {pc(share('20', 'Santali'), 0)} percent of Jharkhand.",
     "bars: languages that lead in no state")

# ---------------- 5 ----------------
ch = "5 · The most varied corner"
NE = ["12", "13", "14", "15", "16", "17", "18", "11"]
beat("b23", ch, "cn06_map", {"view": INDIA, "view2": [88.0, 21.5, 97.6, 29.8], "zfrom": 0.02, "zto": 0.3, "key": "lang", "head": HEAD_C, "scaleKm": 200, "labelsAt": 0.35, "labelStep": 0.05, "labelPx": 24,
                             "labels": [[c, f"{NM[c]}\n{st(c)['largest_name']} {pc(st(c)['largest_share'], 0)}%", 0, 0, 22] for c in NE],
                             "panel": {"y": 300, "at": 0.4, "lines": [{"t": "north-east India", "px": 40, "serif": True, "col": "#e8c170"}, {"t": "state, and its largest language", "px": 28, "col": "#a9b3c7"},
                                                                         {"gap": 20}, {"t": f"Nagaland: {st('13')['n_lang_1pct']} languages", "px": 32}, {"t": "of 1% or more", "px": 28, "col": "#a9b3c7"},
                                                                         {"t": f"Arunachal: {st('12')['n_lang_1pct']}", "px": 32}, {"t": f"Kerala: {st('32')['n_lang_1pct']}", "px": 32}]}},
     f"The most varied corner of the country is the north-east. Zoom in, and every state has a different first language: Nepali in Sikkim, Assamese in Assam, Khasi in Meghalaya, Nissi in Arunachal Pradesh, Konyak in Nagaland, Manipuri in Manipur, Mizo in Mizoram, and Bengali in Tripura. Nagaland has {st('13')['n_lang_1pct']} languages that each reach one percent of its people; Kerala has {st('32')['n_lang_1pct']}.",
     "zoom on the north-east")
NGs = sorted([(v, LN.get(c, "other languages")) for c, v in st("13")["shares"].items()], reverse=True)[:9]
beat("b24", ch, "cn06_bars", {"head": f"Nagaland, {n0(st('13')['pop'])} people: the largest languages · {SRC}", "max": 0.14, "x0": 600, "bw": 900, "lh": 66, "bh": 44, "y0": 230, "step": 0.04, "tpx": 32,
                              "rows": [{"label": (nm if nm != "other languages" else "other languages*"), "value": v, "txt": f"{pc(v)}%", "col": "#6fb7d6" if nm != "other languages" else "#a9b3c7", "hatch": nm == "other languages"} for v, nm in NGs],
                              "foot": "*mother tongues with fewer than 10,000 speakers across India, or not identified"},
     f"Here is Nagaland on its own. Konyak {pc(NGs[0][0])} percent, then a block of mother tongues the census does not list by name, {pc(st('13')['others_share'])} percent, then Ao {pc(share('13', 'Ao'))}, Lotha {pc(share('13', 'Lotha'))}, Angami {pc(share('13', 'Angami'))}, and many more. No single language comes close to half.",
     "bars: Nagaland's languages")
SCH = [("13", 70, 46, True), ("15", 40, 40, True), ("17", -30, 38, True), ("12", 0, -10, False), ("14", 60, 10, True)]
beat("b24b", ch, "cn06_map", {"view": [80.0, 19.5, 98.5, 30.5], "key": "seq", "seq": {"key": "sched", "min": 0.0, "max": 1.0, "col": "#8fd19e"}, "head": HEAD_C, "scaleKm": 200,
                              "labels": [[c, f"{NM[c]} {pc(st(c)['scheduled_share'], 0)}%", dx, dy, 22, lead] for c, dx, dy, lead in SCH], "labelsAt": 0.3, "labelStep": 0.08,
                              "ramp": {"title": "share with a scheduled language", "lo": "0%", "hi": "100%", "y": 330, "col": "#8fd19e", "at": 0.05},
                              "panel": {"y": 500, "at": 0.5, "lines": [{"t": f"India: {pc(I['scheduled_share'])}%", "px": 40, "serif": True, "col": "#8fd19e"}, {"t": "of people have one of the 22", "px": 28, "col": "#a9b3c7"}, {"t": "scheduled languages", "px": 28, "col": "#a9b3c7"}]}},
     f"That shows in another way too. Across India, {pc(I['scheduled_share'])} percent of people have one of the 22 scheduled languages as their mother tongue. But in Nagaland it is {pc(st('13')['scheduled_share'], 0)} percent, in Mizoram {pc(st('15')['scheduled_share'], 0)}, in Meghalaya {pc(st('17')['scheduled_share'], 0)}, and in Arunachal Pradesh {pc(st('12')['scheduled_share'], 0)}. In those four states, most people's mother tongue is a language outside the Eighth Schedule.",
     "map: scheduled-language share in the east")
F = {f["family"]: f for f in D["families"]}
FR = [("Indo-Aryan", "Indo-Aryan"), ("Dravidian", "Dravidian"), ("Austro-Asiatic", "Austro-Asiatic"), ("Tibeto-Burman", "Tibeto-Burman")]
beat("b25", ch, "table", {"head": "language families of the 121 languages · ORGI, Paper 1 of 2018, Statement 9, and Table C-16", "x0": 260, "y0": 300, "lh": 92, "cols": [0, 820, 1300],
                          "hdr": ["family", "languages", "share of people"],
                          "rows": [[nm, str(F[f]["n"]), f"{pc(F[f]['share'], 2)}%"] for f, nm in FR], "hl": [3],
                          "foot": f"also: English, Afghani/Kabuli/Pashto and Arabic/Arbi, one language each, {pc(F['Germanic']['share'] + F['Iranian']['share'] + F['Semito-Hamitic']['share'], 2)}% together"},
     f"Part of the reason is family. The census sorts its {PA['languages']} languages into families. Indo-Aryan languages, Hindi, Bengali, Marathi and the rest, are {pc(F['Indo-Aryan']['share'], 0)} percent of people. Dravidian languages, the four big southern ones among them, are {pc(F['Dravidian']['share'], 0)} percent. But the Tibeto-Burman family has {F['Tibeto-Burman']['n']} of the {PA['languages']} languages, more than half, and just {pc(F['Tibeto-Burman']['share'])} percent of people, most of them in the north-east.",
     "table: language families")
beat("b26", ch, "cn06_map", {"view": INDIA, "key": "fam", "head": HEAD_C, "fillAt": 0.02,
                             "legend": [{"col": D["famcol"]["Indo-Aryan"], "txt": "Indo-Aryan"}, {"col": D["famcol"]["Dravidian"], "txt": "Dravidian"},
                                        {"col": D["famcol"]["Austro-Asiatic"], "txt": "Austro-Asiatic"}, {"col": D["famcol"]["Tibeto-Burman"], "txt": "Tibeto-Burman"}], "legendAt": 0.1,
                             "panel": {"y": 300, "at": 0.2, "lines": [{"t": "largest language family", "px": 36, "serif": True}, {"t": "in each State/UT", "px": 30, "col": "#a9b3c7"}]}},
     f"Colour each state by its largest family, and the country falls into four. Dravidian in the south, Indo-Aryan across the north, west and east, Tibeto-Burman in Arunachal Pradesh, Nagaland, Manipur and Mizoram, and Austro-Asiatic in Meghalaya, where Khasi is the largest language.",
     "map: largest family by state")

# ---------------- limits, summary, end ----------------
beat("b27", "Limits", "bullets", {"head": "Limits", "numbered": True, "items": ["Mother tongue: not what people speak now, or know", "Names as given, then grouped by the census", "Under 10,000 speakers nationally: “others”", "2011 counts, on the 2011 state lines"]},
     "Now the limits. A mother tongue is the language of childhood, not the language people use at work or understand; the census asks that in a separate question, which is not used here. The names are as people gave them, and the languages are the census's grouping of those names, which, as we saw, can change. Mother tongues with fewer than ten thousand speakers across India are not listed by name. And these are 2011 counts, on the states of 2011: Telangana is inside Andhra Pradesh, and Ladakh inside Jammu and Kashmir. The hatched area on the maps, inside India's official boundary, was not enumerated in the 2011 census.",
     "numbered limits")
beat("b28", "Three things", "bullets", {"head": "Three things", "numbered": True, "items": [f"{PA['languages']} languages; {cv['0.9']} cover 90% of India", f"Hindi: {pc(I['hindi_share'])}% grouped, {pc(HI['written_share'])}% as written", f"Kerala {pc(k['gi_lang'], 0)}% diverse, Nagaland {pc(ng['gi_lang'], 0)}%"]},
     f"Three things. The census groups India's mother tongues into {PA['languages']} languages, and {cv['0.9']} of them cover ninety percent of the people. Hindi is {pc(I['hindi_share'])} percent of India as the census groups it, and {pc(HI['written_share'])} percent as people wrote it. And the chance that two people differ in language runs from {pc(k['gi_lang'], 0)} percent in Kerala to {pc(ng['gi_lang'], 0)} percent in Nagaland.",
     "numbered summary")
beat("b29", "", "cn06_endcard", {"next_label": "Next on Contour Notes", "next": ["The circle where", "most of the world lives"]},
     "This is Contour Notes: why places are the way they are, drawn from the data. The census data comes from the Office of the Registrar General and Census Commissioner, India. The sources, and how this was made, are in the description. Next time: the circle where most of the world lives.",
     "end card with space for YouTube end-screen elements")
sb = {"episode": "cn06", "title": "India's languages, mapped", "voice": "bf_emma", "lang": "en-gb", "speed": 0.95, "gap": 0.6, "tail": 11, "beats": OUT}
(H / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(OUT), "beats", sum(len(b["text"].split()) for b in OUT), "words")
