"""Write cn05/storyboard.json. Numbers come from data.json (the Natural Earth computation) and verified figures (factcheck.csv)."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; D = json.loads((H / "data.json").read_text())
pc = lambda x, nd=0: f"{x * 100:.{nd}f}"
km = lambda x: f"{round(x):,}"
SAY = {"Biobío": "Bee-oh-bee-oh", "Iquique": "Ee-kee-keh", "Coyhaique": "Koy-eye-keh", "Concepción": "Con-sep-see-own", "Valparaíso": "Valpa-ra-eeso",
       "Antofagasta": "Anto-fa-gasta", "Arica": "A-ree-ka", "Illapel": "Ee-ya-pel", "Neuquén": "Neh-oo-ken", "Chubut": "Chu-boot", "Ancón": "An-kon",
       "Tarapacá": "Tara-pa-ka", "Calama": "Ka-lama", "Chiloé": "Chee-lo-eh", "Temuco": "Teh-moo-ko", "La Serena": "La Seh-reh-na", "Dungeness": "Dunj-ness",
       "Tierra del Fuego": "Tee-erra del Fway-go", "Puerto Montt": "Pwerto Mont", "Punta Arenas": "Poonta A-reh-nas"}
OUT = []
def beat(id, chapter, scene, p, text, visual):
    b = {"id": id, "chapter": chapter, "scene": scene, "p": p, "text": text, "visual": visual}
    say = text
    for k, v in SAY.items(): say = say.replace(k, v)
    if say != text: b["say"] = say
    OUT.append(b)
W = D["width"]; WM = W["mainland_north_of_41_5"]; WS = W["span"]; SH = D["shape"]; pick = {s["name"]: s for s in SH["pick"]}
ratio = D["straight_km"] / D["mean_width_km"]; dist = {f"{x['a']}-{x['b']}": x["km"] for x in D["dists"]}
Z = D["zones"]; N24 = D["north24"]; O = D["official"]; CS = D["coast_share"]; CQ = D["coast_quantiles_km"]; FAR = D["farthest_from_coast"]
rain = {r["name"]: r["total_mm"] for r in D["rain"]}; AR = D["arica_record"]; KS = D["city_km_south"]; cum = D["cum_south"]
def cum_at(x):
    v = 0.0
    for k, s in cum:
        if k <= x: v = s
    return v
city = {c["name"]: c for c in D["cities"]}
TICKS = [-20, -25, -30, -35, -40, -45, -50, -55]
SIDE = {"c": [-70.4, -36.7], "s": 0.392, "rot": 90}
UP = {"c": [-70.0, -36.7], "s": 0.190, "rot": 0}
ns = lambda la: f"{abs(la):.1f}"

# ---------------- hook ----------------
beat("b01", "", "cn05_side", {"from": UP, "to": SIDE, "turn": [0.22, 0.55], "ticks": TICKS, "ticksAt": 0.6, "scaleKm": 500,
                              "labels": [["Arica", 0, -60, "Arica", 0.62], ["Santiago", 0, -70, "Santiago", 0.66], ["Punta Arenas", 0, 150, "Punta Arenas", 0.7]],
                              "tags": [{"ll": [-77.5, -33.0], "txt": "Pacific Ocean", "at": 0.7, "col": "#6fb7d6", "px": 32}, {"ll": [-64.0, -36.0], "txt": "Argentina", "at": 0.7, "col": "#a9b3c7"}]},
     f"This is Chile, the whole of the mainland and its islands, from the border with Peru down to Cape Horn. It does not fit on a screen the usual way up, so let me turn it on its side. North is now on the left, and the Pacific runs along the bottom. In a straight line it is {km(D['straight_km'])} kilometres from end to end, and on average only about {round(D['mean_width_km'], -1):.0f} kilometres wide.",
     "Chile north-up, then turning on its side to fill the frame")
beat("b02", "", "cn05_overlay", {"set": "europe", "view": [-8.0, 27.0, 40.0, 73.5], "chileAt": 0.15, "scaleKm": 1000,
                                 "ends": [{"key": "north_end", "txt": "northern tip", "at": 0.45, "dx": 0, "dy": -22}, {"key": "south_end", "txt": "southern tip", "at": 0.6, "dx": 0, "dy": 44}],
                                 "head": "Chile moved onto Europe, true size and shape (a rotation of the globe, not a stretch of the map)"},
     "To feel what that means, here it is moved onto Europe at its true size and shape. Put its northern tip in the far north of Norway, and its southern tip lands in Libya, on the far side of the Mediterranean.",
     "Chile's outline moved onto Europe by a rotation of the sphere")
beat("b03", "", "title", {"title": ["Why is Chile", "so long and thin?"], "sub": "measured from Natural Earth's map data, slice by slice"},
     f"So how does a country end up nearly {round(ratio)} times as long as it is wide? And what is it like to live on a ribbon?", "title card")
beat("b04", "In this video", "bullets", {"head": "We will find out", "items": ["How long and how thin Chile really is", "Why its eastern edge is a mountain range", "Where all that length came from", "Where Chileans live along it"]},
     "We will measure how long and how thin Chile really is, see why its eastern edge is a mountain range, find out where all that length came from, and see where Chileans actually live along it.",
     "four bullets")

# ---------------- 1 ----------------
ch = "1 · Measuring a ribbon"
nsl = len(D["profile"])
beat("b05", ch, "card", {"label": "the method", "big": f"{nsl} slices", "where": ["one every 0.05 degrees of latitude, about 5.5 km apart", "each measured in kilometres along its parallel", "plus the longest straight line, and the area"], "foot": "far Pacific islands, like Easter Island, left out"},
     f"Here is how I measured it. I used Natural Earth, free public map data, for Chile's outline, leaving out the far Pacific islands like Easter Island. I cut the country into {nsl} east to west slices, one every five and a half kilometres from north to south, and measured each slice in kilometres along its line of latitude. I also measured the longest straight line across the country, along the curve of the Earth, and its area.",
     "method card")
beat("b06", ch, "statement", {"lines": [f"{km(D['straight_km'])} km in a straight line", f"about {km(round(D['axis_km'], -1))} km along its middle", f"{D['lat_span_deg']:.1f}° of latitude"], "accent": [0], "sub": "Natural Earth outline, computed"},
     f"The straight line from the northern tip to the islands near Cape Horn is {km(D['straight_km'])} kilometres. Follow the middle of the country instead, as it bends east at the bottom, and it is about {km(round(D['axis_km'], -1))}. It spans {D['lat_span_deg']:.1f} degrees of latitude, more than a fifth of the way from one pole to the other.",
     "statement")
beat("b07", ch, "quote", {"lines": ["“…a length of 4,270 kilometres", "(from the border with Peru to Cape Horn)", "and an average width of 200 kilometres.”"], "hl": [0], "src": "Memoria Chilena, Biblioteca Nacional de Chile, “Geografía” (translated from Spanish), read 16 November 2026", "src_short": "Chile's National Library",
                           "foot": f"this video's measure: {km(D['straight_km'])} km long · area ÷ length = {D['mean_width_km']:.0f} km wide"},
     f"Chile's own National Library gives almost exactly the same length: 4,270 kilometres from the border with Peru to Cape Horn, with an average width of 200 kilometres. My average, the area divided by the length, comes out a little narrower, at {D['mean_width_km']:.0f} kilometres; the two are measured in different ways.",
     "quote card, Memoria Chilena")
beat("b08", ch, "cn05_overlay", {"set": "namerica", "view": [-128.0, 22.0, -62.0, 54.0], "chileAt": 0.12, "scaleKm": 1000,
                                 "ends": [{"key": "north_end", "txt": "northern tip", "at": 0.35, "dx": -20, "dy": -70}, {"key": "south_end", "txt": "southern tip", "at": 0.45, "dx": 30, "dy": 70}],
                                 "head": "Chile turned on its side and moved onto North America, true size and shape"},
     f"Turn it on its side and lay it across the United States, and from north of San Francisco it runs right across the continent and out past the Atlantic coast. In a straight line, Los Angeles to New York is {km(dist['Los Angeles-New York'])} kilometres, and Lisbon to Moscow is {km(dist['Lisbon-Moscow'])}. Chile is longer than both.",
     "Chile turned 90 degrees and moved onto the United States")
beat("b09", ch, "hbars", {"head": "straight-line distance along the curve of the Earth · Natural Earth places and outline, computed", "x0": 660, "max": 4400, "lh": 100, "bw": 900,
                          "rows": [{"label": "Chile, end to end", "value": D["straight_km"], "txt": f"{km(D['straight_km'])} km", "col": "#e8c170"},
                                   {"label": "Los Angeles to New York", "value": dist["Los Angeles-New York"], "txt": f"{km(dist['Los Angeles-New York'])} km", "col": "#a9b3c7"},
                                   {"label": "Lisbon to Moscow", "value": dist["Lisbon-Moscow"], "txt": f"{km(dist['Lisbon-Moscow'])} km", "col": "#a9b3c7"},
                                   {"label": "Vancouver to Montréal", "value": dist["Vancouver-Montréal"], "txt": f"{km(dist['Vancouver-Montréal'])} km", "col": "#a9b3c7"},
                                   {"label": "London to Cairo", "value": dist["London-Cairo"], "txt": f"{km(dist['London-Cairo'])} km", "col": "#a9b3c7"}]},
     f"Here they are side by side, all measured the same way, between city points in the same map data. Vancouver to Montréal is {km(dist['Vancouver-Montréal'])} kilometres. London to Cairo, {km(dist['London-Cairo'])}. Chile, end to end, {km(D['straight_km'])}.",
     "bars: Chile's length against familiar distances")
beat("b10", ch, "cn05_profile", {"head": "Chile's east–west width on every parallel, coast or outer island to border · Natural Earth, computed",
                                 "median": [WS["median"], f"median slice {WS['median']:.0f} km"], "medianAt": 0.62,
                                 "marks": [{"lat": WM["max_lat"], "km": WM["max"], "txt": f"{WM['max']:.0f} km", "dy": -22}, {"lat": WM["min_lat"], "km": WM["min"], "txt": f"{WM['min']:.0f} km", "dy": 46},
                                           {"lat": WS["max_lat"], "km": WS["max"], "txt": f"{WS['max']:.0f} km", "dy": -22}],
                                 "foot": "first and last degree of latitude (the tapering tips) left out of the median"},
     f"Now the width. This is every one of those slices, from the north on the left to the south on the right. For most of its length the line stays between about one hundred and two hundred and fifty kilometres, and the median slice is {WS['median']:.0f} kilometres wide. There are three places worth a closer look.",
     "width profile, swept north to south")
beat("b11", ch, "cn05_panels", {"widths": [{"lat": WM["min_lat"], "at": 0.15}, {"lat": WM["max_lat"], "at": 0.4}, {"lat": WS["max_lat"], "at": 0.62}], "cities": True, "minPop": 100000, "rk": 0.014,
                                "labels": [["Illapel", 70, 60, "Illapel", 0.15], ["Calama", 90, -45, "Calama", 0.4], ["Punta Arenas", 90, 50, "Punta Arenas", 0.62]],
                                "tags": [{"ll": [0, WM["min_lat"]], "eastOf": 0.25, "dy": 10, "txt": f"{WM['min']:.0f} km", "at": 0.2, "col": "#e8775a", "align": "left"},
                                         {"ll": [0, WM["max_lat"]], "eastOf": 0.25, "dy": 10, "txt": f"{WM['max']:.0f} km", "at": 0.45, "col": "#e8775a", "align": "left"},
                                         {"ll": [0, WS["max_lat"]], "eastOf": 0.25, "dy": 10, "txt": f"{WS['max']:.0f} km", "at": 0.66, "col": "#e8775a", "align": "left"}],
                                "scaleKm": 200, "head": "Chile in three north-up panels at the same scale · the narrowest and widest slices in red"},
     f"Where the mainland is unbroken, north of the island of Chiloé, the narrowest slice is {WM['min']:.0f} kilometres, at {ns(WM['min_lat'])} degrees south, near the town of Illapel. The widest is {WM['max']:.0f} kilometres, at {ns(WM['max_lat'])} degrees south in the Atacama, where the border swings east into the high plateau. And at the Strait of Magellan the slice reaches {WS['max']:.0f} kilometres, though some of that is water between the islands.",
     "three north-up panels with the narrowest and widest slices")
cuba, nor, ita, ind = pick["Cuba"], pick["Norway"], pick["Italy"], pick["India"]
beat("b12", ch, "cn05_rects", {"names": ["Chile", "Cuba", "Norway", "Italy", "India"], "head": "each state as a rectangle: as long as its longest straight line, as wide as its area divided by that length · one scale",
                               "foot": f"Natural Earth outlines; islands within 300 km of the main land counted; {SH['n_states']} states over 10,000 km² measured the same way"},
     f"Is that unusual? To compare countries fairly, I measured every state in the map data the same way: its longest straight line, and its area divided by that line, which gives an average width. Turn each country into a rectangle of that size, all at one scale, and here is the result. Chile is about {ratio:.0f} to 1. Cuba is {cuba['L_km'] / cuba['mean_width_km']:.0f} to 1, Norway {nor['L_km'] / nor['mean_width_km']:.0f}, Italy {ita['L_km'] / ita['mean_width_km']:.0f}, and India just {ind['L_km'] / ind['mean_width_km']:.0f}. Of {SH['n_one']} states that are mostly one piece of land, Chile is the most stretched, by more than double. Only scattered island chains, like the Bahamas, score higher, because the sea between their islands stretches the line out.",
     "rectangles at one scale")
cc = D["coast_city"]
beat("b13", ch, "cn05_side", {"to": SIDE, "coastKm": 50, "coastAt": 0.1, "ticks": TICKS, "scaleKm": 500,
                              "tags": [{"ll": [FAR["lon"] + 1.6, FAR["lat"]], "txt": f"farthest from the sea: {FAR['coast_km']:.0f} km", "at": 0.6, "col": "#e8c170", "align": "left", "px": 28}],
                              "note": [f"{pc(CS['50'])}% of Chile", "is within 50 km of the sea,", f"and {pc(cc['100'])}% of the city population", "within 100 km"], "noteAt": 0.35, "noteX": 1150, "noteY": 170, "noteW": 620,
                              "legend": [{"col": "#6fb7d6", "txt": "within 50 km of the sea"}]},
     f"Being this thin has a simple consequence. Shade everything within fifty kilometres of the sea, and you cover {pc(CS['50'])} percent of the country. Half of Chile's land is within {CQ['50']:.0f} kilometres of salt water, and no point is more than {FAR['coast_km']:.0f} kilometres from it. The farthest spot is up on the border in the far north-east. And {pc(cc['100'])} percent of the city-list population lives within a hundred kilometres of the coast, Santiago included, about {city['Santiago']['coast_km']:.0f} kilometres inland.",
     "side-on map with the 50 km coastal strip")

# ---------------- 2 ----------------
ch = "2 · A wall in the east"
BK = D["border_km"]
beat("b14", ch, "cn05_side", {"to": SIDE, "border": True, "borderAt": 0.1, "borderTo": 0.55, "ticks": TICKS, "scaleKm": 500,
                              "legend": [{"col": "#e8c170", "txt": f"border with Argentina, {km(BK['Argentina'])} km"}, {"col": "#e8775a", "txt": f"Bolivia and Peru, {km(BK['Bolivia'] + BK['Peru'])} km"}],
                              "tags": [{"ll": [-64.5, -30.0], "txt": "Argentina", "at": 0.3, "col": "#a9b3c7"}, {"ll": [-66.0, -19.0], "txt": "Bolivia", "at": 0.3, "col": "#a9b3c7"}]},
     f"So why is the country this shape? Start with its eastern edge. In this map data, Chile's land border with Argentina runs for {km(BK['Argentina'])} kilometres, almost the whole length of the country. The borders with Bolivia and Peru, in the far north, add only {km(BK['Bolivia'])} and {km(BK['Peru'])}.",
     "the border drawn in along the side-on map")
beat("b15", ch, "cn05_panels", {"segs": [[-30.0, -40.0], [-40.6, -50.6]], "pw": 760, "x0": 160, "border": True, "borderAt": 0.0, "borderTo": 0.05, "rivers": True, "riversAt": 0.15,
                                "tags": [{"ll": [-69.2, -38.6], "txt": "Neuquén", "at": 0.35, "col": "#6fb7d6", "px": 26}, {"ll": [-67.8, -43.5], "txt": "Chubut", "at": 0.45, "col": "#6fb7d6", "px": 26},
                                         {"ll": [-70.6, -49.85], "txt": "Santa Cruz", "at": 0.5, "col": "#6fb7d6", "px": 26}, {"ll": [-73.6, -37.0], "txt": "Biobío", "at": 0.6, "col": "#6fb7d6", "px": 26, "align": "right"}],
                                "head": "rivers in Natural Earth's 1:50m map, with the border in gold"},
     "That border follows the Andes, the mountain range that runs down the whole western side of South America, and you can see what the mountains do to water. Rivers like the Neuquén, the Chubut and the Santa Cruz begin in the Andes, close to the border, and run east across Argentina to the Atlantic. Chile's rivers, like the Biobío, run west to the Pacific.",
     "two north-up panels with rivers and the border")
beat("b16", ch, "quote", {"lines": ["“The boundary between the Argentine Republic and Chili", "from North to South as far as the parallel of latitude 52° S.,", "is the Cordillera of the Andes. The frontier line shall run", "…along the most elevated crests of said Cordilleras", "that may divide the waters…”"], "hl": [2, 3],
                          "src": "Boundary Treaty of 23 July 1881, Article 1 · English text in UN Reports of International Arbitral Awards, vol. IX", "src_short": "the 1881 treaty"},
     "That line was written into a treaty in 1881. The Boundary Treaty between Chile and Argentina says, in its first article, that from north to south, as far as fifty-two degrees south, the boundary is the Cordillera of the Andes, running along the highest crests that divide the waters.",
     "quote card: Article 1 of the 1881 treaty")
beat("b17", ch, "cn05_side", {"to": {"c": [-70.2, -53.0], "s": 1.15, "rot": 0}, "box": [60, 120, 1800, 840], "border": True, "borderAt": 0.0, "borderTo": 0.05, "scaleKm": 100,
                              "tags": [{"ll": [-68.35, -52.4], "txt": "Point Dungeness", "at": 0.15, "align": "left", "dx": 14, "px": 26}, {"ll": [-71.6, -53.55], "txt": "Strait of Magellan", "at": 0.3, "col": "#6fb7d6", "px": 28},
                                       {"ll": [-68.9, -53.9], "txt": "Tierra del Fuego", "at": 0.45, "px": 28}, {"ll": [-68.0, -56.0], "txt": "Cape Horn islands", "at": 0.6, "px": 26},
                                       {"ll": [-66.5, -50.5], "txt": "Argentina", "at": 0.1, "col": "#a9b3c7", "px": 30}, {"ll": [-73.5, -51.0], "txt": "Chile", "at": 0.1, "col": "#e8c170", "px": 30}]},
     "The same treaty settled the far south. North of the Strait of Magellan, the line runs west from Point Dungeness to the Andes. Chile kept the land south of it and the strait itself, Tierra del Fuego was cut in two along a meridian, and the islands south of the Beagle Channel, down to Cape Horn, went to Chile. Chile's National Library sums up the price: Chile gave up its historical claim to eastern Patagonia, the wide plains east of the mountains.",
     "zoom on the far south with the treaty lines")
beat("b18", ch, "quote", {"lines": ["“…Chili cannot lay claim to any point", "toward the Atlantic, just as the Argentine", "Republic can lay no claim to any toward", "the Pacific.”"], "hl": [0, 1],
                          "src": "Additional and Explanatory Protocol, Santiago, 1 May 1893 · UN Reports of International Arbitral Awards, vol. IX", "src_short": "the 1893 protocol"},
     "A protocol in 1893 spelled out the principle behind the shape. Chile could lay claim to no point towards the Atlantic, and Argentina to none towards the Pacific. One country faces one ocean, the other faces the other, and the mountains sit in between.",
     "quote card: the 1893 protocol")
beat("b19", ch, "bullets", {"head": "When the mountains were not a clean line", "items": ["Chile argued for the water divide", "Argentina argued for the highest peaks", "1902: an award by Edward VII fixed it", "valley by valley, basin by basin"]},
     "Even so, the mountains did not draw a clean line everywhere. In the south, the highest peaks and the line where the waters divide are not always the same. Chile argued for the water divide, Argentina for the highest peaks. In 1902 an award by the British king, Edward the Seventh, fixed the disputed stretches valley by valley, giving the upper parts of some river basins to Argentina and the lower parts to Chile.",
     "bullets on the 1902 award")

# ---------------- 3 ----------------
ch = "3 · Where the length came from"
beat("b20", ch, "cn05_side", {"to": SIDE, "bands": [[-17.0, -24.0, "rgba(232,119,90,0.85)"]], "bandsAt": 0.2, "ticks": TICKS, "scaleKm": 500, "cities": True, "minPop": 100000, "rk": 0.012, "citiesAt": 0.5,
                              "labels": [["Arica", 0, -55, "Arica", 0.55], ["Iquique", 0, 125, "Iquique", 0.6], ["Antofagasta", 0, 125, "Antofagasta", 0.65], ["Calama", 0, -60, "Calama", 0.7]],
                              "note": [f"{N24['meridian_km']} km of the length", f"{pc(N24['area_share'])}% of the land, north of 24°S"], "noteAt": 0.75, "noteX": 1150, "noteY": 170, "noteW": 620},
     f"The Andes explain why Chile is thin. They do not explain why it is so long. In 1866, and again in 1874, Chile and Bolivia set their border at the 24th parallel. North of that line the coast belonged to Bolivia and, beyond it, to Peru. Today that northern stretch is {N24['meridian_km']} kilometres of Chile's length and {pc(N24['area_share'])} percent of its land, with Antofagasta, Iquique, Calama and Arica.",
     "side-on map: north of 24 degrees south in red")
beat("b21", ch, "bullets", {"head": "How the north became Chilean", "items": ["1879: war with Bolivia and Peru", "1883: Peru cedes Tarapacá (Treaty of Ancón)", "1904: Bolivia's coast, Antofagasta, to Chile", "1929: Tacna to Peru, Arica stays in Chile"]},
     "The change came with the War of the Pacific, which Chile declared on Bolivia and Peru in 1879. By the Treaty of Ancón in 1883, Peru ceded the province of Tarapacá. In 1904 a peace treaty gave Chile the Antofagasta coast for good, leaving Bolivia without a coastline. And in 1929 Tacna went back to Peru, while Arica stayed Chilean. That is where the northern end of the ribbon was fixed.",
     "timeline bullets")
beat("b22", ch, "hbars", {"head": "average rain in a whole year, 1981–2010, north to south · WMO, from Chile's Dirección Meteorológica", "x0": 560, "max": 1700, "lh": 88, "bw": 980, "y0": 250, "step": 0.08,
                          "rows": [{"label": f"{k}, {abs(city[k]['lat']):.0f}°S", "value": rain[k], "txt": (f"{rain[k]:,.0f} mm" if rain[k] >= 10 else "under 1 mm"), "col": "#6fb7d6"} for k in ("Iquique", "La Serena", "Santiago", "Concepción", "Puerto Montt", "Coihaique", "Punta Arenas")]},
     f"That northern land is the Atacama Desert, and the length shows up in the weather. These are average yearly rainfall totals from Chile's weather service, published by the World Meteorological Organization, from north to south. Iquique: under one millimetre. La Serena: {rain['La Serena']:.0f}. Santiago: {rain['Santiago']:.0f}. Concepción: {rain['Concepción']:,.0f}. Puerto Montt: {rain['Puerto Montt']:,.0f}. Further south, Coyhaique gets {rain['Coihaique']:.0f}, and Punta Arenas, on the Strait of Magellan, {rain['Punta Arenas']:.0f}.",
     "bars: yearly rain by city, north to south")
beat("b23", ch, "quote", {"lines": [f"Lowest average yearly rainfall in South America:", f"{AR['mm']} mm at Arica, over {AR['years']} years.", f"Longest dry period on record anywhere:", f"{AR['dry_months']} months at Arica, {AR['dry_from']} to {AR['dry_to']}."], "hl": [1, 3],
                          "src": "WMO, Records of Weather and Climate Extremes table, as of 31 July 2025, read 16 November 2026", "src_short": "WMO"},
     f"And at Arica, the northernmost city, the World Meteorological Organization lists the lowest average yearly rainfall in South America: {AR['mm']} millimetres, over {AR['years']} years. Arica also holds the WMO's world record for the longest dry period: {AR['dry_months']} months without rain, from {AR['dry_from']} to {AR['dry_to']}. So one country runs from the longest dry spell ever recorded to more than a metre and a half of rain a year.",
     "quote card: WMO records")

# ---------------- 4 ----------------
ch = "4 · Living on a ribbon"
BANDS = [[0.0, -32.0, "rgba(201,168,106,0.45)"], [-32.0, -38.0, "rgba(143,209,158,0.55)"], [-38.0, -44.0, "rgba(111,183,214,0.45)"], [-44.0, -57.0, "rgba(169,179,199,0.35)"]]
beat("b24", ch, "cn05_panels", {"bands": BANDS, "bandsAt": 0.05, "bandStep": 0.0, "cities": True, "dotCol": "rgba(244,234,210,0.92)", "rk": 0.016, "citiesAt": 0.2,
                                "labels": [["Antofagasta", 120, 0, "Antofagasta", 0.4], ["Santiago", 150, 0, "Santiago", 0.45], ["Concepción", 160, 20, "Concepción", 0.5], ["Valparaíso", -10, -50, "Valparaíso", 0.5],
                                           ["Puerto Montt", 140, 10, "Puerto Montt", 0.55], ["Punta Arenas", 100, -40, "Punta Arenas", 0.6]],
                                "scaleKm": 200, "head": f"all {D['cities_total']} places in Natural Earth's list for Chile, sized by population, coloured by latitude band"},
     f"So where do Chileans live along all this? Here are the {D['cities_total']} towns and cities in Natural Earth's list for Chile, sized by population and coloured by latitude: the north down to 32 degrees south, the centre from 32 to 38, then 38 to 44, and the far south.",
     "three panels, cities coloured by band")
beat("b25", ch, "splitbar", {"head": "Chile: share of the land against share of the population in Natural Earth's city list, by latitude",
                            "bars": [{"label": "land", "parts": [{"share": z["area_share"], "col": c, "txt": f"{pc(z['area_share'])}%"} for z, c in zip(Z, ["#c9a86a", "#8fd19e", "#6fb7d6", "#a9b3c7"])]},
                                     {"label": "people in the city list", "parts": [{"share": z["pop_share"], "col": c, "txt": f"{pc(z['pop_share'], 0 if z['pop_share'] > 0.05 else 1)}%", "out": True} for z, c in zip(Z, ["#c9a86a", "#8fd19e", "#6fb7d6", "#a9b3c7"])]}],
                            "legend": [{"col": c, "txt": z["name"]} for z, c in zip(Z, ["#c9a86a", "#8fd19e", "#6fb7d6", "#a9b3c7"])]},
     f"The pattern is stark. Between 32 and 38 degrees south, around Santiago, Valparaíso and Concepción, is {pc(Z[1]['area_share'])} percent of the land and {pc(Z[1]['pop_share'])} percent of the people in the city list. The whole north, {pc(Z[0]['area_share'])} percent of the land, holds {pc(Z[0]['pop_share'])}. And everything south of 44 degrees, almost a third of Chile, holds just {pc(Z[3]['pop_share'], 1)} percent.",
     "two 100% bars: land and people by band")
x1 = KS["Santiago"]
beat("b26", ch, "stepcurve", {"head": "Chile: share of the city-list population passed, walking south from the northern tip", "points": cum, "xmax": 4300, "xstep": 500,
                             "marks": [[KS["Antofagasta"], "Antofagasta"], [KS["Santiago"], "Santiago"], [KS["Puerto Montt"], "Puerto Montt"], [KS["Punta Arenas"], "Punta Arenas"]],
                             "foot": "distance measured north to south along the meridian · Natural Earth populated places, pop_max"},
     f"Here is the same thing as a walk. Start at the northern tip and head south, adding people up as you pass their city. For the first {km(round(KS['Valparaíso'] - 30, -2))} kilometres, through the whole desert, you collect only {pc(cum_at(KS['Valparaíso'] - 30))} percent. Then Valparaíso and Santiago, about {km(round(x1, -2))} kilometres south, take it past {int(cum_at(x1) * 100)} percent. By Puerto Montt, {km(round(KS['Puerto Montt'], -2))} kilometres in, you have counted {pc(cum_at(KS['Puerto Montt']))} percent, and the last {km(round(D['meridian_km'] - KS['Puerto Montt'], -2))} kilometres add only {pc(1 - cum_at(KS['Puerto Montt']), 1)}.",
     "step curve of the city population against distance south")
beat("b27", ch, "quote", {"lines": [f"{O['census_total']:,} people counted.", f"Región Metropolitana: {O['census_rm']:,},", "40% of the residents counted."], "hl": [1, 2],
                          "src": "INE (Instituto Nacional de Estadísticas), first results of Censo 2024, 27 March 2025 (translated)", "src_short": "INE Chile",
                          "foot": f"with Valparaíso ({O['census_valpo']:,}) and Biobío ({O['census_biobio']:,}): {pc(O['census_three_share'])}% in three central regions"},
     f"The official census tells the same story in its own way. Chile's 2024 census counted {O['census_total'] / 1e6:.1f} million people, and 40 percent of them live in the Santiago Metropolitan Region alone. Add the Valparaíso and Biobío regions, and three regions in the middle of the country hold {pc(O['census_three_share'])} percent.",
     "quote card: INE census")

# ---------------- limits, summary, end ----------------
beat("b28", "Limits", "bullets", {"head": "Limits", "numbered": True, "items": ["Natural Earth's 1:50m outline drops many small southern islands", "Widths are measured along parallels, not across the axis", "Straight-line length favours straight countries over curved ones", f"{D['cities_total']} places with estimated populations, not a census"]},
     f"Now the limits. This is a world map at one to fifty million, so it leaves out many of the small islands of the far south, and borders and coasts would come out longer on a more detailed map. The widths are measured along lines of latitude, not across the country's own axis, which matters most in the far south where Chile bends east. Measuring length as one straight line favours straight countries: a curved one like Norway would score higher if you followed its curve. And Natural Earth lists {D['cities_total']} places with estimated populations, so the shares are of that list, not of every Chilean; that is why I checked them against the census.",
     "numbered limits")
beat("b29", "Three things", "bullets", {"head": "Three things", "numbered": True, "items": [f"{km(D['straight_km'])} km long, about {D['mean_width_km']:.0f} km wide on average", "Width set by the Andes (1881); length by war (1879–1904)", f"{pc(Z[1]['area_share'])}% of the land holds {pc(Z[1]['pop_share'])}% of the city population"]},
     f"Three things. Chile is {km(D['straight_km'])} kilometres long and, on average, about {D['mean_width_km']:.0f} kilometres wide, the most stretched single landmass of any state. Its width was set by the Andes and the treaty of 1881; much of its length was added by the war that began in 1879. And {pc(Z[1]['area_share'])} percent of the land, in the middle, holds {pc(Z[1]['pop_share'])} percent of the people in the city list.",
     "numbered summary")
beat("b30", "", "cn05_endcard", {"next_label": "Next on Contour Notes", "next": ["India's languages,", "mapped"]},
     "This is Contour Notes: why places are the way they are, drawn from the data. The sources, and how this was made, are in the description. Next time: India's languages, mapped.",
     "end card with space for YouTube end-screen elements")
sb = {"episode": "cn05", "title": "Why Chile Is So Long and Thin", "voice": "bf_emma", "lang": "en-gb", "speed": 0.95, "gap": 0.6, "tail": 11, "beats": OUT}
(H / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(OUT), "beats", sum(len(b["text"].split()) for b in OUT), "words")
