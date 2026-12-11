"""Write cn04/storyboard.json. Numbers come from data.json (the Natural Earth computation) and the verified port figures."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; D = json.loads((H / "data.json").read_text())
pc = lambda x, nd=0: f"{x * 100:.{nd}f}"
km = lambda x: f"{round(x):,}"
about = lambda x, r=-3: f"{int(round(x, r)):,}"
SAY = {"Novorossiysk": "Novo-ross-eesk", "Arkhangelsk": "Arkhan-gelsk", "Chukotka": "Choo-kot-ka", "Novaya Zemlya": "Novaya Zemlyah",
       "Yuzhno-Sakhalinsk": "Yuzhno Sakha-linsk", "Petropavlovsk-Kamchatsky": "Petro-pavlovsk Kam-chatsky", "Rosmorport": "Ross-mor-port",
       "Severodvinsk": "Severo-dvinsk", "Vyborg": "Vee-borg", "Nakhodka": "Na-khodka", "Taganrog": "Tagan-rog", "Kaliningrad": "Kalinin-grad",
       "Okhotsk": "Okhotsk", "Yekaterinburg": "Yekaterin-burg", "Novosibirsk": "Novo-si-beersk", "Laptev": "Lap-tev", "Severnaya Zemlya": "Severnaya Zemlyah",
       "Natural Earth": "Natural Earth", "Bosporus": "Bos-por-us", "Dardanelles": "Dar-da-nelles", "Kola": "Kola"}
OUT = []
def beat(id, chapter, scene, p, text, visual):
    b = {"id": id, "chapter": chapter, "scene": scene, "p": p, "text": text, "visual": visual}
    say = text
    for k, v in SAY.items(): say = say.replace(k, v)
    if say != text: b["say"] = say
    OUT.append(b)
RU = {"c": [92, 66.5], "w": 9300}
G = D["by_group_km"]; S = D["by_sea_km"]; CK = D["coast_km"]; NC = D["near_city"]["50"]; CMP = D["compare"]
P = {q["name"]: q for q in D["ports"]}; CITY = {}
for c in D["cities"]: CITY.setdefault(c["name"], c)
div = {r["ruler_km"]: r["length_km"] for r in D["divider"]}
north = D["north_of_arctic_circle_share"]; usable = NC["share"]
bs = G["Baltic"] + G["Black Sea"]; ppl = D["city_pop_by_nearest_group"]; ppl_bs = ppl["Baltic"] + ppl["Black Sea"]
mos = D["moscow"]; vla = P["Vladivostok"]; mur = P["Murmansk"]; ark = P["Archangel"]

# ---------------- hook ----------------
beat("b01", "", "cn04_map", {"view": RU, "coast": "group", "coastDraw": [0.05, 0.6], "cities": True, "minPop": 100000, "citiesAt": 0.62, "rk": 0.011,
                             "labels": ["Moscow", "St. Petersburg", "Vladivostok", "Murmansk"], "labelsAt": 0.75, "scaleKm": 1000},
     f"This is Russia, the largest country on Earth. The coloured line is its sea coast. In Natural Earth, the free public map data I am using, it runs for about {about(CK)} kilometres, more than once round the equator. It touches the Arctic, the Pacific, the Baltic and the Black Sea. Now add the cities of a hundred thousand people or more.",
     "Russia on a conic projection; the coast draws itself in, coloured by ocean; big cities appear")
beat("b02", "", "cn04_map", {"view": RU, "coast": "plain", "coastW": 2, "coastAlpha": 0.6, "dim": True, "near": True, "nearAt": 0.15, "cities": True, "minPop": 100000, "rk": 0.011,
                             "note": [f"{pc(usable, 1)}% of the coast", "within 50 km of a city", "of 100,000 people or more"], "noteAt": 0.45, "notePos": "bl", "scaleKm": 1000},
     f"Most of them are nowhere near the sea. Keep only the coast within fifty kilometres of one of those cities, shown in green. That is {km(NC['km'])} kilometres, just {pc(usable, 1)} per cent of the whole. And as we will see, much of the rest is locked in ice for part of every year.",
     "only the near-city coast stays lit, in green; note card")
beat("b03", "", "title", {"title": ["Russia is huge.", "Its usable coast isn't."], "sub": "measured from Natural Earth's map data, kilometre by kilometre"},
     "So how can the biggest country in the world have so little coast it can use?", "title card")
beat("b04", "In this video", "bullets", {"head": "We will find out", "items": ["How long a coastline really is", "Where Russia's coast runs, and how far north", "Which ports freeze, and which do not", "Where the people are, and how others compare"]},
     "We will see why a coastline has no single length, where Russia's coast actually runs, which of its ports freeze, where its people live, and how other big countries compare with the same method.",
     "four bullets")

# ---------------- 1 · how long ----------------
ch = "1 · How long is a coast?"
beat("b05", ch, "card", {"label": "the method", "big": f"{km(CK)} km", "where": ["Natural Earth's outline of Russia, at 1:50 million", "minus every land border, and the cut at 180°", "Crimea left out; the Caspian counted apart"], "foot": "then add up every piece"},
     f"I took Natural Earth's outline of Russia and removed every edge that is a land border with a neighbour. Russia runs past the hundred and eightieth meridian, so the map data cuts Chukotka, in the far east, into two pieces; I joined them up and dropped the artificial seam. Natural Earth's default map also counts Crimea as Russian. It is internationally recognised as part of Ukraine, so I left it out. And the Caspian, a lake with no outlet, I counted separately: {km(D['caspian_km'])} kilometres. What is left is {km(CK)} kilometres of sea coast.",
     "method card")
beat("b06", ch, "cn04_map", {"view": {"c": [38.2, 67.1], "w": 1750}, "walk": [{"r": 100, "col": "#e8775a", "at": 0.42, "dur": 0.2}, {"r": 25, "col": "#8fd19e", "at": 0.7, "dur": 0.2}], "walkAt0": 0.05,
                             "scaleKm": 100, "legend": [{"col": "#e8c170", "txt": f"every bend: {km(D['kola_box_full_km'])} km"}, {"col": "#e8775a", "txt": f"100 km steps: {km(D['kola_box_ruler100_km'])} km"},
                                                        {"col": "#8fd19e", "txt": f"25 km steps: {km(D['kola_box_ruler25_km'])} km"}], "legendStep": 520, "legendAt": 0.1, "graticule": False},
     f"But a coastline has no single length. Take one stretch, from the Norwegian border round the Kola Peninsula and into the White Sea. Followed along every bend in this map, it is {km(D['kola_box_full_km'])} kilometres. Now walk it with a pair of dividers opened to a hundred kilometres, the red line, and you get {km(D['kola_box_ruler100_km'])}. Close them to twenty-five kilometres, the green line, and it grows to {km(D['kola_box_ruler25_km'])}, because the smaller steps follow more of the bays.",
     "zoom on the Kola Peninsula and the White Sea; the coast, then a 100 km divider walk, then a 25 km walk")
beat("b07", ch, "hbars", {"head": "Russia's whole sea coast, walked with dividers of different sizes · computed from Natural Earth 1:50m", "x0": 620, "max": CK * 1.05, "y0": 250, "lh": 96,
                          "rows": [{"label": f"{r} km steps", "value": div[r], "txt": f"{div[r]:,} km", "col": "#e8c170"} for r in (200, 100, 50, 25, 5)] +
                                  [{"label": "every bend", "value": CK, "txt": f"{CK:,} km", "col": "#8fd19e"}],
                          "foot": "the finer the ruler, the longer the coast: the coastline paradox"},
     f"Do that for the whole coast. With two-hundred-kilometre steps, Russia's coast comes to about {about(div[200])} kilometres. With a hundred, {about(div[100])}. With five, {about(div[5])}, and along every bend of this map, {about(CK)}. A more detailed map would add more again. This is the coastline paradox: the length depends on the size of your ruler. That is why published coastline figures differ so much, and why I will only compare like with like: the same map, measured the same way.",
     "bars: measured length by ruler size")
order = ["Canada", "Russia", "United States of America", "Australia", "Norway", "China"]
NAME = {"United States of America": "United States"}
beat("b08", ch, "hbars", {"head": "sea coast on the same map, measured the same way · Natural Earth 1:50m", "x0": 560, "max": CMP["Canada"]["coast_km"] * 1.05, "y0": 250, "lh": 96,
                          "rows": [{"label": NAME.get(k, k), "value": CMP[k]["coast_km"], "txt": f"{CMP[k]['coast_km']:,} km", "col": "#e8775a" if k == "Russia" else "#6fb7d6"} for k in order],
                          "foot": "Russia without Crimea and the Caspian"},
     f"Measured that way, Russia does not even have the longest coast. Canada's, with its maze of Arctic islands, comes to {about(CMP['Canada']['coast_km'])} kilometres on the same map. Russia is second here at {about(CK)}, ahead of the United States at {about(CMP['United States of America']['coast_km'])}. Length, though, is not the problem. The question is where that coast is.",
     "bars: coast length by country, same method")

# ---------------- 2 · where it runs ----------------
ch = "2 · Where the coast runs"
beat("b09", ch, "cn04_map", {"view": RU, "coast": "group", "coastW": 3.6, "scaleKm": 1000,
                             "legend": [{"col": "#d4e6f1", "txt": f"Arctic: {pc(G['Arctic'] / CK)}%"}, {"col": "#6fb7d6", "txt": f"Pacific: {pc(G['Pacific'] / CK)}%"}, {"col": "#e8c170", "txt": f"Baltic and Black Sea: {pc(bs / CK, 1)}%"}], "legendStep": 470},
     f"Colour the coast by ocean. The Arctic seas take {about(G['Arctic'])} kilometres, {pc(G['Arctic'] / CK)} per cent of the total. The Pacific side, from the Bering Strait down to North Korea, takes {about(G['Pacific'])}, about a third. And the two seas that face Europe, the Baltic and the Black Sea with the Sea of Azov, have just {km(bs)} kilometres between them: {pc(bs / CK, 1)} per cent.",
     "coast coloured by ocean with shares in the legend")
SEAS = [("Kara", "Kara Sea"), ("Barents and White", "Barents and White"), ("Okhotsk", "Sea of Okhotsk"), ("Laptev", "Laptev Sea"), ("Bering", "Bering Sea"), ("East Siberian", "East Siberian"),
        ("Japan", "Sea of Japan"), ("Chukchi", "Chukchi Sea"), ("PacKur", "Pacific, Kurils"), ("Black Sea and Azov", "Black Sea, Azov"), ("Baltic", "Baltic")]
S2 = dict(S); S2["PacKur"] = S["Pacific"] + S["Kurils"]
COLS = {"Kara": "#d4e6f1", "Barents and White": "#d4e6f1", "Laptev": "#d4e6f1", "East Siberian": "#d4e6f1", "Chukchi": "#d4e6f1", "Black Sea and Azov": "#e8c170", "Baltic": "#e8c170"}
beat("b10", ch, "hbars", {"head": "Russia's sea coast by sea · seas assigned by approximate boundaries · Natural Earth 1:50m", "x0": 600, "max": 11000, "y0": 220, "lh": 66, "step": 0.05,
                          "rows": [{"label": lab, "value": S2[k], "txt": f"{S2[k]:,} km", "col": COLS.get(k, "#6fb7d6")} for k, lab in sorted(SEAS, key=lambda kl: -S2[kl[0]])]},
     f"Sea by sea, the two longest stretches are both in the Arctic: the Kara Sea, at about {about(S['Kara'])} kilometres, and the Barents and White Seas together, about {about(S['Barents and White'])}. Then the Sea of Okhotsk, the Laptev Sea and the Bering Sea. Right at the bottom is the Baltic, the sea of St Petersburg, Russia's second city: {km(S['Baltic'])} kilometres, about one per cent of the coast.",
     "bars: coast length by sea, Arctic seas pale, Baltic and Black Sea gold")
beat("b11", ch, "cn04_latbars", {"head": "Russia's sea coast in each degree of latitude, km · computed from Natural Earth 1:50m", "big": f"{pc(north)}% north of it",
                                 "ticks": [["Vladivostok", vla["lat"]], ["Novorossiysk", P["Novorossiysk"]["lat"]], ["St Petersburg", P["St. Petersburg"]["lat"]], ["Arkhangelsk", ark["lat"]], ["Murmansk", mur["lat"]]]},
     f"Now sort the same coast by latitude, one bar for each degree. Everything in red is north of the Arctic Circle, and that is {pc(north)} per cent of Russia's coast, about {about(D['north_of_arctic_circle_km'])} kilometres. The tallest bars sit between sixty-eight and seventy-four degrees north: level with Murmansk, the most northerly of these ports, and beyond it.",
     "vertical bars by latitude; red north of the Arctic Circle; port latitudes as ticks")
beat("b12", ch, "cn04_map", {"view": RU, "coast": "arctic", "coastW": 3.6, "circle": True, "circleAt": 0.05, "circleLabelLon": 64, "scaleKm": 1000,
                             "legend": [{"col": "#e8775a", "txt": "north of the Arctic Circle"}, {"col": "#6fb7d6", "txt": "south of it"}], "legendStep": 520},
     f"On the map it looks like this. And {pc(D['island_coast_share'])} per cent of the coast is on islands, from Franz Josef Land and Novaya Zemlya, through Severnaya Zemlya and the New Siberian Islands, to Sakhalin and the Kurils in the Pacific. {pc(D['island_north_share'])} per cent of that island coast is north of the Arctic Circle, and Natural Earth lists just {D['island_arctic_places']} places on those Arctic islands, with {D['island_arctic_pop']} people between them.",
     "coast red north of the Arctic Circle, blue south; the circle dashed")
beat("b13", ch, "statement", {"lines": [f"{pc(D['land_north_of_arctic_share'])}% of Russia's land", "lies north of the Arctic Circle.", f"{pc(north)}% of its coast does."], "accent": [2], "sub": "Natural Earth 1:50m, computed"},
     f"Here is the imbalance. Only {pc(D['land_north_of_arctic_share'])} per cent of Russia's land lies north of the Arctic Circle. But {pc(north)} per cent of its coast does. The country leans south; its coast leans north.",
     "statement")

# ---------------- 3 · ice ----------------
ch = "3 · Which ports freeze"
beat("b14", ch, "quote", {"lines": ["The sea ice maximum marks the day of the year", "when sea ice reaches its largest extent.", "The Arctic summer melt season usually begins", "in March and ends sometime during September."], "hl": [0], "src": "US National Snow and Ice Data Center (NSIDC), “Quick facts about sea ice”, read 16 November 2026", "src_short": "NSIDC",
                          "foot": "a satellite measure for every kilometre of coast: not downloaded for this video"},
     "Up there, the sea itself turns solid. The US National Snow and Ice Data Center describes the yearly cycle: the ice grows all winter to its largest extent, and the Arctic summer melt season usually runs from March to September. To measure how many weeks of ice every kilometre of Russia's coast gets, I would need years of satellite ice maps, which I have not downloaded for this video. So instead, let us look at the ports, using what Russia's own port authorities publish.",
     "NSIDC quote card")
rows = [[q["label"], q["sea"], f"{q['lat']:.1f}° N", {"Murmansk": "open all year", "Archangel": "about 170 days of ice", "St. Petersburg": "ice 1 Dec to 30 Apr",
                                                    "Taganrog": "needs icebreakers", "Novorossiysk": "no icebreakers listed", "Magadan": "needs icebreakers",
                                                    "Vladivostok": "icebreakers when it freezes"}[q["name"]]] for q in D["ports"]]
beat("b15", ch, "table", {"head": "seven ports, north to south as listed · winter conditions from the port authorities", "hdr": ["port", "sea", "latitude", "in winter"], "cols": [0, 600, 860, 1440], "lh": 76, "y0": 240,
                          "rows": rows, "hl": [i for i, q in enumerate(D["ports"]) if not q["open"]], "step": 0.06, "foot": "Rosmorport; Vladivostok port regulations; Russia's Arctic investment portal · see the description"},
     f"Here are seven of them. St Petersburg, on the Baltic: Rosmorport, the state port company, gives its winter navigation as the first of December to the thirtieth of April, about a hundred and twenty days. Arkhangelsk, on the White Sea: almost a hundred and seventy days on average. Taganrog, on the Sea of Azov, and Magadan, on the Sea of Okhotsk, are both on Rosmorport's list of ports where it breaks ice. Only two of the seven escape that: Novorossiysk, on the Black Sea, is not on that list at all, and Murmansk is open all year.",
     "table of ports; frozen ones in red")
beat("b16", ch, "cn04_map", {"view": RU, "coast": "plain", "coastW": 2, "coastAlpha": 0.55, "dim": True, "ports": [q["name"] for q in D["ports"]], "portsAt": 0.08, "portStep": 0.06, "portLat": True,
                             "portLeft": ["St. Petersburg"], "portDy": {"Taganrog": -34, "Novorossiysk": 26}, "circle": True, "circleAt": 0.05, "circleLabelLon": 64, "scaleKm": 1000,
                             "legend": [{"col": "#8fd19e", "txt": "no icebreaking in the sources"}, {"col": "#e8775a", "txt": "ice in winter"}], "legendStep": 520},
     f"Put them on the map and latitude alone does not explain it. Vladivostok, Russia's great Pacific port, is at {vla['lat']:.0f} degrees north, about the latitude of Marseille, yet when its bays freeze the harbour master declares an icebreaker season; in the winter of 2017 it began on the twenty-ninth of December. Murmansk is almost {mur['lat'] - vla['lat']:.0f} degrees further north, well inside the Arctic Circle, and needs no such season. Russia's own Arctic investment portal says why: the warm North Atlantic Current, an extension of the Gulf Stream, keeps Kola Bay free of ice.",
     "the seven ports on the map, green or red, with latitudes")
beat("b17", ch, "cn04_map", {"view": RU, "view2": {"c": [38.5, 66.6], "w": 1900}, "zfrom": 0.05, "zto": 0.4, "coast": "plain", "coastW": 3, "ports": ["Murmansk", "Archangel"], "portsAt": 0.45, "portStep": 0.15, "portLat": True,
                             "cities": True, "minPop": 50000, "citiesAt": 0.5, "rk": 0.008, "scaleKm": 200, "circle": True, "circleAt": 0.4, "circleLabelLon": 29.5},
     f"Zoom in on the north-west and the contrast is sharp. Murmansk faces the open Barents Sea. Arkhangelsk, {mur['lat'] - ark['lat']:.0f} degrees further south, sits at the back of the White Sea, an inlet of the Barents Sea almost closed off by the Kola Peninsula, and that is where Rosmorport counts close to six months of winter navigation each year. Murmansk is the exception, not the rule, and it is {km(mur['from_moscow_km'])} kilometres from Moscow.",
     "zoom from Russia to the Kola Peninsula and the White Sea; Murmansk green, Arkhangelsk red")
beat("b18", ch, "statement", {"lines": ["The seas that stay open are small,", "and their exits belong to others:", "the Danish straits, the Bosporus."], "accent": [1]},
     "And the warm seas Russia does reach have another catch. The Baltic opens to the ocean only through the narrow Danish straits. The Black Sea reaches the Mediterranean only through the Bosporus and the Dardanelles, in Turkey. Russia's share of each is short, and each sits behind a narrow door.",
     "statement")

# ---------------- 4 · where the people are ----------------
ch = "4 · Where the people are"
LW = D["land_within_km"]; CW = D["city_pop_within_km"]; F = D["farthest_from_sea"]
beat("b19", ch, "cn04_map", {"view": RU, "raster": True, "rasterAt": 0.05, "coast": "plain", "coastW": 1.6, "rampLegend": True, "scaleKm": 1000,
                             "mark": {"lon": F["lon"], "lat": F["lat"], "txt": f"{km(F['km'])} km from the sea", "at": 0.6}},
     f"Now the other half of the story: the people. Shade Russia by how far each place is from its own sea coast. Only {pc(LW['100'])} per cent of the land is within a hundred kilometres of it. Half is within about five hundred. A quarter is more than a thousand kilometres away, and the farthest point, near the Mongolian border south-west of Lake Baikal, is {km(F['km'])} kilometres from Russia's nearest coast.",
     "Russia shaded by distance to its own sea coast; the farthest point marked")
beat("b20", ch, "cn04_map", {"view": RU, "coast": "plain", "coastW": 2, "coastAlpha": 0.7, "cities": True, "colourBy": "sea", "minPop": 20000, "citiesAt": 0.05, "rk": 0.011,
                             "labels": ["Moscow", "St. Petersburg", "Novosibirsk", "Yekaterinburg", "Vladivostok", "Rostov", "Kaliningrad"], "labelLeft": [], "labelsAt": 0.3, "scaleKm": 1000,
                             "legend": [{"col": "#8fd19e", "txt": "within 50 km of the sea"}, {"col": "#e8c170", "txt": "further inland"}], "legendStep": 520},
     f"Now the cities. My list is Natural Earth's: {D['cities_all_n']} places in Russia, each with a population estimate. In green, those within fifty kilometres of the sea. St Petersburg, Kaliningrad, Rostov-on-Don near the Sea of Azov, and Vladivostok. In gold, everything else: Moscow, the cities of the Volga and the Urals, and the line of Siberian cities along the south.",
     "cities coloured by distance to the sea")
cum = D["cumulative"]
beat("b21", ch, "stepcurve", {"head": "Russia: city-list population living within this distance of its own sea coast · computed", "points": [[x, v] for x, v, n in cum], "xmax": 2500, "xstep": 500,
                              "marks": [[CITY["St. Petersburg"]["sea_km"], "St Petersburg"], [mos["sea_km"], "Moscow"], [CITY["Novosibirsk"]["sea_km"], "Novosibirsk"], [CITY["Irkutsk"]["sea_km"], "Irkutsk"]],
                              "foot": "Natural Earth populated places, pop_max (metropolitan estimates, not a census); the Caspian shore not counted as sea"},
     f"Here it is as a curve. Start at the coast and walk inland, adding people as you pass their city. St Petersburg puts in a big step right at the start, and then the curve climbs slowly: only {pc(CW['50'])} per cent of the city-list population lives within fifty kilometres of the sea, and {pc(CW['500'])} per cent within five hundred. Then Moscow, at {km(mos['sea_km'])} kilometres, lifts it to {pc(D['cum_moscow'])} per cent, and by a thousand kilometres it has reached {pc(CW['1000'])} per cent. The tail runs out past Novosibirsk to Irkutsk, more than two thousand kilometres from the coast.",
     "step curve of cumulative city population against distance from the sea")
TOP = [c for c in D["cities"] if c["pop_max"] >= 900000][:12]
beat("b22", ch, "table", {"head": "Russia's largest places in Natural Earth's list · distance to Russia's own sea coast", "hdr": ["city", "population", "to the sea"], "cols": [0, 760, 1380], "lh": 56, "y0": 210,
                          "rows": [[c["label"], f"{c['pop_max']:,}", f"{c['sea_km']:,.0f} km"] for c in TOP], "hl": [i for i, c in enumerate(TOP) if c["sea_km"] <= 50], "step": 0.04,
                          "foot": "pop_max: metropolitan estimates, not a census"},
     f"The biggest cities make the point. Of the {len(TOP)} largest, only St Petersburg and Rostov-on-Don are within fifty kilometres of the sea. Moscow is {km(mos['sea_km'])} kilometres from the nearest coast, Nizhny Novgorod about {about(CITY['Nizhny Novgorod']['sea_km'], -2)}, Samara and Kazan more than a thousand, and Novosibirsk {km(CITY['Novosibirsk']['sea_km'])}. Of all {D['big_cities']} places with a hundred thousand people or more, the middle one is {km(D['big_city_median_sea_km'])} kilometres from the sea.",
     "table of the largest cities and their distance to the sea; the two coastal ones highlighted")
beat("b23", ch, "splitbar", {"head": "Russia: share of the sea coast, against share of the city-list population whose nearest coast it is",
                             "bars": [{"label": "sea coast", "parts": [{"share": bs / CK, "col": "#e8c170", "txt": f"{pc(bs / CK, 1)}%", "out": True}, {"share": G["Pacific"] / CK, "col": "#6fb7d6", "txt": f"{pc(G['Pacific'] / CK)}%"}, {"share": G["Arctic"] / CK, "col": "#d4e6f1", "txt": f"{pc(G['Arctic'] / CK)}%"}]},
                                      {"label": "people in the city list, by nearest coast", "parts": [{"share": ppl_bs, "col": "#e8c170", "txt": f"{pc(ppl_bs)}%"}, {"share": ppl["Pacific"], "col": "#6fb7d6", "txt": f"{pc(ppl['Pacific'])}%"}, {"share": ppl["Arctic"], "col": "#d4e6f1", "txt": f"{pc(ppl['Arctic'])}%"}]}],
                             "legend": [{"col": "#e8c170", "txt": "Baltic and Black Sea"}, {"col": "#6fb7d6", "txt": "Pacific"}, {"col": "#d4e6f1", "txt": "Arctic"}]},
     f"Ask which coast is nearest for each city, and the mismatch is stark. The Baltic and the Black Sea are {pc(bs / CK, 1)} per cent of Russia's coast, but they are the nearest coast for {pc(ppl_bs)} per cent of the people in the city list, Moscow included. The Pacific coast, a third of the total, is nearest for just {pc(ppl['Pacific'])} per cent. Vladivostok is {km(mos['to_vladivostok_km'])} kilometres from Moscow in a straight line.",
     "two 100% bars: coast and people by sea")
NB = NC["by_sea"]
beat("b24", ch, "cn04_map", {"view": RU, "coast": "plain", "coastW": 1.8, "coastAlpha": 0.6, "dim": True, "near": True, "nearAt": 0.05, "cities": True, "minPop": 100000, "rk": 0.009,
                             "labels": ["Taganrog", "Vladivostok", "Kaliningrad", "Yuzhno Sakhalinsk", "Petropavlovsk-Kamchatsky", "Murmansk", "St. Petersburg"], "labelLeft": ["Vladivostok", "Yuzhno Sakhalinsk", "Petropavlovsk-Kamchatsky"], "labelsAt": 0.35, "labelPx": 26, "scaleKm": 1000,
                             "note": [f"{km(NC['km'])} km", "of coast within 50 km", "of a city of 100,000+"], "noteAt": 0.6, "noteXY": [700, 760], "noteW": 470},
     f"So here is Russia's usable coast, by this measure: the {km(NC['km'])} kilometres within fifty kilometres of a city of at least a hundred thousand people. It comes in short pieces. Taganrog, Novorossiysk and Sochi in the south. St Petersburg, Vyborg and Kaliningrad on the Baltic. Murmansk, Arkhangelsk and Severodvinsk in the north-west. And in the Far East, Vladivostok and Nakhodka, Yuzhno-Sakhalinsk, and Petropavlovsk-Kamchatsky.",
     "near-city coast in green, the cities that own it labelled")
NBR = [("Black Sea and Azov", "Black Sea, Azov", "#e8c170"), ("Baltic", "Baltic", "#e8c170"), ("Japan", "Sea of Japan", "#6fb7d6"), ("Barents and White", "Barents and White", "#d4e6f1"), ("Okhotsk", "Sea of Okhotsk", "#6fb7d6"), ("Pacific", "Pacific", "#6fb7d6")]
beat("b25", ch, "hbars", {"head": "coast within 50 km of a city of 100,000 or more, by sea · computed", "x0": 600, "max": 450, "y0": 250, "lh": 92,
                          "rows": [{"label": lab, "value": NB.get(k, 0), "txt": f"{NB.get(k, 0):,} km", "col": col} for k, lab, col in NBR],
                          "foot": "Kara, Laptev, East Siberian, Chukchi and Bering Seas: 0 km"},
     f"Sorted by sea, the biggest share is in the south: {NB['Black Sea and Azov']} kilometres on the Black Sea and the Sea of Azov, then {NB['Baltic']} on the Baltic and {NB['Japan']} on the Sea of Japan. The Barents and White Seas have {NB['Barents and White']}. And the Kara, Laptev, East Siberian, Chukchi and Bering Seas, more than half of the entire coast, have none at all.",
     "bars: near-city coast by sea")

# ---------------- 5 · other countries ----------------
ch = "5 · Same method, other countries"
CO = ["Russia", "Canada", "United States of America", "China", "Australia", "Norway"]
beat("b26", ch, "table", {"head": "same map, same method · Natural Earth 1:50m outlines and city list", "hdr": ["country", "coast", "in the Arctic", "near big cities", "people by the sea"],
                          "cols": [0, 600, 900, 1200, 1500], "lh": 84, "y0": 260, "x0": 180,
                          "rows": [[NAME.get(k, k), f"{CMP[k]['coast_km']:,} km", f"{pc(CMP[k]['north_share'])}%", f"{pc(CMP[k]['near100k_50_share'], 1)}%", f"{pc(CMP[k]['city_pop_50_share'])}%"] for k in CO],
                          "hl": [0], "step": 0.08, "foot": "Arctic: north of the Arctic Circle · big cities: 100,000+, within 50 km · people: city list, within 50 km of the coast"},
     f"Is Russia unusual? Here is the same measurement for five other big coastal countries. Canada is the closest match: a longer coast, {pc(CMP['Canada']['north_share'])} per cent of it north of the Arctic Circle, and only {pc(CMP['Canada']['near100k_50_share'], 1)} per cent of it near a big city. China's short coast is {pc(CMP['China']['near100k_50_share'])} per cent near big cities; the United States, {pc(CMP['United States of America']['near100k_50_share'])}. The last column is where the difference shows: the share of each country's city-list population within fifty kilometres of its coast. Norway, {pc(CMP['Norway']['city_pop_50_share'])} per cent. Australia, {pc(CMP['Australia']['city_pop_50_share'])}. The United States, {pc(CMP['United States of America']['city_pop_50_share'])}. Canada, {pc(CMP['Canada']['city_pop_50_share'])}. Russia, {pc(CMP['Russia']['city_pop_50_share'])}.",
     "comparison table, Russia highlighted")
beat("b27", ch, "statement", {"lines": ["Canada's coast is almost as Arctic.", "Its people live nearer to it.", "Russia's live inland."], "accent": [2], "sub": "Natural Earth outlines and city list, computed"},
     f"So Russia's problem is not only that its coast is cold. Canada's is almost as Arctic, and even less of it is near a big city. The difference is where the people are. In Canada, more than a third of the city-list population lives within fifty kilometres of the sea. In Russia, about one in eight does, and the biggest city of all, Moscow, is {km(mos['sea_km'])} kilometres from the nearest coast.",
     "statement")

# ---------------- limits, summary, end ----------------
beat("b28", "Limits", "bullets", {"head": "Limits", "numbered": True, "items": ["A 1:50 million map: lengths depend on the scale", "Sea boundaries are my own approximate boxes", "City figures are estimates; one duplicate dropped", "Ice from port authorities, not satellite maps", "Crimea left out; the southern Kurils kept in"]},
     f"Now the limits. This is a world map at one to fifty million, so every length here is the length at that scale, not the length of the real shore. The borders between seas are my own approximate boxes. Natural Earth's populations are estimates, not a census, and I dropped one entry, a settlement in the Yamal Arctic that carried the population of the Pacific port of Nakhodka. The ice comes from what port authorities publish, not from satellite ice maps. And I left out Crimea, which is internationally recognised as part of Ukraine. The southern Kuril Islands, which Russia administers and Japan claims, are kept in.",
     "numbered limits")
beat("b29", "Three things", "bullets", {"head": "Three things", "numbered": True, "items": [f"{pc(north)}% of Russia's coast is north of the Arctic Circle", f"The Baltic and Black Sea: {pc(bs / CK, 1)}% of it, nearest for {pc(ppl_bs)}%", f"Near a big city: {km(NC['km'])} km, {pc(usable, 1)}% of the coast"]},
     f"Three things. {pc(north)} per cent of Russia's coast is north of the Arctic Circle. The Baltic and the Black Sea are just {pc(bs / CK, 1)} per cent of it, but they are the nearest coast for {pc(ppl_bs)} per cent of the people in the city list. And only {km(NC['km'])} kilometres, {pc(usable, 1)} per cent of the coast, lies within fifty kilometres of a city of a hundred thousand people.",
     "numbered summary")
beat("b30", "", "cn04_endcard", {"next_label": "Next on Contour Notes", "next": ["Why Chile is so long", "and so thin"]},
     "This is Contour Notes: why places are the way they are, drawn from the data. The sources, and how this was made, are in the description. Next time: why Chile is so long and so thin.",
     "end card with space for YouTube end-screen elements")
sb = {"episode": "cn04", "title": "Russia Is Huge. Its Usable Coast Isn't.", "voice": "bf_emma", "lang": "en-gb", "speed": 0.95, "gap": 0.6, "tail": 11, "beats": OUT}
(H / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(OUT), "beats", sum(len(b["text"].split()) for b in OUT), "words")
