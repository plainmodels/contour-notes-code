"""Write cn02/storyboard.json. Numbers come from data.json (the Natural Earth computation) and verified figures."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; D = json.loads((H / "data.json").read_text())
pc = lambda x, nd=0: f"{x * 100:.{nd}f}"
LS, PS, LA, PA = D["land_south"], D["pop_south"], D["land_any"], D["pop_any"]; DF = D["dist_for_share"]; OF = D["official"]
CT = {c["name"]: c for c in D["cities"]}; RT = {c["name"]: c for c in D["ru_cities"]}; CL = {c["name"]: c for c in D["climate"]}
km = lambda n: f"{CT[n]['dist_km']:.0f}"
SAY = {"Iqaluit": "Ee-kaloo-it", "Yekaterinburg": "Yeka-terin-burg", "Novosibirsk": "Novo-sibeersk", "Krasnoyarsk": "Krasno-yarsk", "Khabarovsk": "Kha-baro-vsk",
       "Saskatoon": "Saska-toon", "Regina": "Re-jyna", "Québec": "Kebeck", "Montréal": "Montreal", "Vladivostok": "Vladi-vo-stok", "Irkutsk": "Ear-kootsk", "Nunavut": "Noona-voot"}
OUT = []
def beat(id, chapter, scene, p, text, visual):
    b = {"id": id, "chapter": chapter, "scene": scene, "p": p, "text": text, "visual": visual}
    say = text
    for k, v in SAY.items(): say = say.replace(k, v)
    if say != text: b["say"] = say
    OUT.append(b)
CA = [-141.0, 41.0, -52.0, 83.5]
area_m = D["canada_area_poly_km2"] / 1e6
GREEN, GOLD, BLUE, RED = "#8fd19e", "#e8c170", "#6fb7d6", "#e8775a"

beat("b01", "", "cn02_map", {"view": CA, "fit": True, "cities": True, "citiesAt": 0.08, "draw": [0.55, 0.9], "labels": ["Toronto", "Montréal", "Vancouver", "Calgary", "Edmonton", "Iqaluit"], "labelsAt": 0.3,
                             "labelLeft": ["Vancouver"], "border": True},
     f"This is Canada. By the outline in Natural Earth, the free public map data I use on this channel, it covers about {area_m:.1f} million square kilometres, lakes included. These are its {D['cities_total']} towns and cities in that data, sized by population. Now look at the bottom edge. That gold line is the border with the United States.",
     "Canada outline; city dots appear; the southern border draws in")
beat("b02", "", "cn02_map", {"view": CA, "fit": True, "cities": True, "citiesAt": 0, "band": 160, "bandAt": 0.1, "colourNear": True, "nearKm": 160,
                             "note": [f"{pc(LS['160'], 1)}% of the land", f"{pc(PS['160'])}% of the city population"], "noteAt": 0.45, "noteW": 600},
     f"Draw a band 160 kilometres deep along that border. That is the famous hundred miles. It covers {pc(LS['160'], 1)} percent of Canada, and it holds {pc(PS['160'])} percent of the people in those cities. You have probably heard the number is ninety percent. On this map it is not, and the official figure is lower still.",
     "the 160 km band in green; cities inside in gold, outside in red; note card")
beat("b03", "", "title", {"title": ["Why most Canadians live", "close to the US border"], "sub": "measured from Natural Earth's map data, cell by cell"},
     "So how close to the border do Canadians really live? And why there, in a country that reaches almost to the North Pole?", "title card")
beat("b04", "In this video", "bullets", {"head": "We will find out", "items": ["What the official figure really says", "How close the cities really are", "Why the south, and not the north", "Whether another cold giant does the same"]},
     "We will check the famous claim against the official figure, measure how close the cities really are, look at why people live in the south and not the north, and try the same measurement on another cold giant.",
     "four bullets")
ch = "1 · The claim"
beat("b05", ch, "quote", {"lines": ["Most Canadians live relatively near the US border.", "90% of Canadians live within 100 miles (160 km)", "of the US border."], "hl": [1],
                          "src": "Geography Realm, “Interesting Geography Facts About the US-Canada Border”, read 16 November 2026", "src_short": "a popular claim", "foot": "no source is given for the 90%"},
     "Here is the claim as it usually appears, on a popular geography site: ninety percent of Canadians live within a hundred miles, or 160 kilometres, of the US border. The same line turns up on countless pages and videos. That page gives no source for it, and I could not find it anywhere in Statistics Canada's publications.",
     "quote card: the popular claim")
beat("b06", ch, "quote", {"lines": ["In 2016, two out of three people (66%) lived", "within 100 kilometres of the southern", "Canada–United States border, an area that", "represents about 4% of Canada's territory."], "hl": [0],
                          "src": "Statistics Canada, The Daily, 8 February 2017: key results from the 2016 Census", "src_short": "Statistics Canada", "foot": f"census count, May 2016: {OF['census_2016']:,} people"},
     f"What Statistics Canada does publish comes from the 2016 Census. Two out of three people, {pc(OF['statcan_share_100'])} percent, lived within 100 kilometres of the southern border, an area that represents about {pc(OF['statcan_territory_share'])} percent of Canada's territory. The census counted just over {OF['census_2016'] // 1000000} million people that year.",
     "quote card: Statistics Canada")
beat("b07", ch, "statement", {"lines": ["The popular claim: 90% within 160 km.", f"The census: {pc(OF['statcan_share_100'])}% within 100 km.", "So what happens in between?"], "accent": [1]},
     f"So the popular claim says ninety percent within 160 kilometres, and the census says {pc(OF['statcan_share_100'])} percent within 100. Those are different distances, so they do not flatly contradict each other. To see how the share grows as you move away from the border, I measured it myself, with one method, at every distance.",
     "statement")
ch = "2 · Measuring the band"
beat("b08", ch, "card", {"label": "the method", "big": f"{D['grid_cells_inside']:,} squares", "where": ["each 0.05 degrees, a few kilometres across", "each with its true area on the curved Earth", "inside Canada? how far from the border?"],
                         "foot": f"then {D['cities_total']} places, by their population estimates"},
     f"Here is how. I took Natural Earth's outlines of Canada and the United States and kept the edge they share. That is the border line, and it runs through the Great Lakes and the St Lawrence, where the real boundary does. Then I covered Canada with {D['grid_cells_inside']:,} small squares, each a few kilometres across, gave each one its true area on the curved Earth, and measured how far it is from that line. For people, I used Natural Earth's list of {D['cities_total']} Canadian places with their metropolitan population estimates, which add up to about {D['cities_pop_total'] / 1e6:.0f} million.",
     "method card")
beat("b09", ch, "cn02_map", {"view": [-128.0, 40.5, -60.0, 56.0], "draw": [0.05, 0.55], "alaska": False, "lats": [{"lat": 49, "label": "49° N", "at": 0.45, "col": "#a9b3c7", "labelLon": -127.5}], "scaleKm": 500,
                             "note": [f"{D['border_south_km']:,} km", f"{D['border_49_km']:,} km of it along 49° N"], "noteAt": 0.55, "noteXY": [420, 740], "noteW": 560},
     f"In this data the southern border runs {D['border_south_km']:,} kilometres from the Pacific to the Atlantic, and {D['border_49_km']:,} of them are dead straight, along the 49th parallel, from Lake of the Woods to the Pacific coast. Further east it follows lakes and rivers, and dips to {D['border_min_lat']:.1f} degrees north in Lake Erie. Another {D['border_alaska_km']:,} kilometres separate Yukon and British Columbia from Alaska. I measure from the southern border, because that is where the people are. Counting Alaska too changes the city shares by less than half a point.",
     "the southern border draws from west to east; the 49th parallel dashed")
beat("b10", ch, "hbars", {"head": "share of Canada's area this close to the southern border · computed from Natural Earth (lakes included)",
                          "rows": [{"label": f"{k} km", "value": LS[k] * 100, "txt": f"{pc(LS[k], 1)}%", "col": GREEN if k == "160" else GOLD} for k in ("50", "100", "160", "200", "300")], "max": 20,
                          "foot": f"160 km band: {D['land_south_km2']['160']:,} km² · Statistics Canada, 100 km: about 4%"},
     f"First the land. Within 50 kilometres of the border lies {pc(LS['50'], 1)} percent of Canada's area. Within 100, {pc(LS['100'], 1)}. Within 160 kilometres, the famous hundred miles, {pc(LS['160'], 1)} percent. Even a band 300 kilometres deep is only {pc(LS['300'])} percent of the country. My 100 kilometre figure is a little above Statistics Canada's 4 percent. The two use different outlines and methods; mine, for one, counts the Canadian half of the Great Lakes, which sits right on the border.",
     "bars: share of land by distance")
beat("b11", ch, "hbars", {"head": "share of the population in Natural Earth's list of Canadian places · computed",
                          "rows": [{"label": f"{k} km", "value": PS[k] * 100, "txt": f"{pc(PS[k], 1)}%", "col": GREEN if k == "160" else GOLD} for k in ("50", "100", "160", "200", "300")], "max": 100,
                          "foot": "pop_max: metropolitan estimates, not a census"},
     f"Now the people. Within 50 kilometres of the border: {pc(PS['50'])} percent of the city-list population. Within 100: {pc(PS['100'])} percent. Within 160: {pc(PS['160'])}. Within 200: {pc(PS['200'])}. You have to go out to 300 kilometres before the list reaches {pc(PS['300'])} percent.",
     "bars: share of city population by distance")
beat("b12", ch, "splitbar", {"head": "Canada, 160 km from the southern border: share of the land against share of the city-list population",
                             "bars": [{"label": "land", "parts": [{"share": LS["160"], "col": GREEN, "txt": f"{pc(LS['160'], 1)}%"}, {"share": 1 - LS["160"], "col": "#2c4068", "txt": ""}]},
                                      {"label": "people in the city list", "parts": [{"share": PS["160"], "col": GREEN, "txt": f"{pc(PS['160'])}%"}, {"share": 1 - PS["160"], "col": RED, "txt": f"{pc(1 - PS['160'])}%"}]}],
                             "legend": [{"col": GREEN, "txt": "within 160 km of the border"}, {"col": RED, "txt": "further north"}]},
     f"Side by side, at the famous distance: under a tenth of the land holds four in five of the people in the list. That is a remarkable pattern. But it is eighty, not ninety.",
     "two 100% bars: land and people")
marks = [[CT["Toronto"]["dist_km"], "Toronto"], [DF["0.5"], "Montréal: half"], [CT["Winnipeg"]["dist_km"], "Winnipeg"],
         [CT["Calgary"]["dist_km"], "Calgary"], [DF["0.9"], "Halifax: 90%"], [CT["Edmonton"]["dist_km"], "Edmonton"]]
beat("b13", ch, "stepcurve", {"head": "Canada: share of the city-list population living within this distance of the southern border",
                              "points": [[x, v] for x, v, n in D["cumulative"]], "xmax": 600, "xstep": 100, "marks": marks, "foot": "Natural Earth populated places, pop_max"},
     f"Here is the whole curve. Start at the border and walk north, adding people as you pass their city. Windsor is less than a kilometre from the line, across the river from Detroit. Toronto is {km('Toronto')} kilometres away, across Lake Ontario. Vancouver, {km('Vancouver')}. Montréal, {km('Montréal')}, and with Montréal you already have half the list. Ottawa, {km('Ottawa')}. Winnipeg, {km('Winnipeg')}. Then the curve flattens out. Regina at {km('Regina')}, Calgary at {km('Calgary')}, and Halifax at {km('Halifax')}, where the list finally passes ninety percent. Edmonton is out at {km('Edmonton')}.",
     "step curve: cumulative city population against distance from the border")
beat("b14", ch, "statement", {"lines": [f"The city list: {pc(PS['100'])}% within 100 km.", f"The census: {pc(OF['statcan_share_100'])}%.", "The list leans towards big cities."], "accent": [1],
                              "sub": f"{D['cities_total']} places worth about {D['cities_pop_total'] / 1e6:.0f} million, of Natural Earth's {D['ne_pop_est'] / 1e6:.1f} million"},
     f"Notice that my list puts {pc(PS['100'])} percent within 100 kilometres, against the census's {pc(OF['statcan_share_100'])}. That gap is a warning about my data. Natural Earth lists the big metropolitan areas in full, but only {D['cities_total']} places in all, worth about {D['cities_pop_total'] / 1e6:.0f} million people out of the {D['ne_pop_est'] / 1e6:.1f} million in its own national estimate. The people it leaves out live in small towns and on farms, spread more widely. So the real curve is probably lower than mine. If the census gives {pc(OF['statcan_share_100'])} percent at 100 kilometres, and even my generous list gives {pc(PS['160'])} at 160, ninety percent within 160 kilometres looks too high by either measure.",
     "statement")
ch = "3 · Where they actually live"
top = D["cities"][:12]
n100 = sum(1 for c in top if c["dist_km"] <= 100)
beat("b15", ch, "table", {"head": "largest places in Natural Earth's list for Canada · population estimate · distance from the US border", "hdr": ["place", "population", "from the border"], "cols": [0, 820, 1380],
                          "lh": 54, "y0": 215, "rows": [[("Québec City" if c["name"] == "Québec" else c["name"]), f"{c['pop_max']:,}", f"{c['dist_km']:.0f} km"] for c in top],
                          "hl": [i for i, c in enumerate(top) if c["dist_km"] > 160], "step": 0.035, "foot": "Natural Earth populated places, pop_max: metropolitan estimates, not a census"},
     f"Here are the twelve largest places in the list. {n100} of them are within 100 kilometres of the border, from Toronto and Montréal to Ottawa, Winnipeg and Québec City. Only three are further away than 160: Calgary, Edmonton, and Halifax on the Atlantic coast.",
     "table of the largest places, far ones highlighted")
beat("b16", ch, "cn02_map", {"view": [-84.5, 41.2, -69.5, 48.6], "band": 100, "bandAt": 0.05, "cities": True, "citiesAt": 0.05, "rk": 0.006, "scaleKm": 100, "nearKm": 100, "colourNear": True,
                             "labels": ["Windsor", "London", "Toronto", "Ottawa", "Montréal", "Québec", "Kingston", "Sudbury"], "labelsAt": 0.25, "labelLeft": ["Windsor"], "labelUp": ["Toronto"],
                             "note": [f"{pc(D['corridor_share_100'])}% of the whole list", "Windsor to Québec City, within 100 km"], "noteAt": 0.6, "notePos": "tl", "noteW": 620},
     f"Zoom in on the east, and the cities form a single line. It starts at Windsor, whose dot in this data actually sits a little south of Detroit's, runs through London, Hamilton and Toronto, along Lake Ontario, and up the St Lawrence through Kingston and Montréal to Québec City. Within 100 kilometres of the border, between Windsor and Québec City, live {pc(D['corridor_share_100'])} percent of everyone in the list.",
     "zoom on the Windsor to Québec City corridor, 100 km band")
NB = D["northernmost_big"]
beat("b17", ch, "cn02_map", {"view": [-126.5, 47.0, -94.0, 56.5], "band": 160, "bandAt": 0.05, "cities": True, "citiesAt": 0.05, "rk": 0.008, "scaleKm": 200, "colourNear": True, "labelKm": True,
                             "labels": ["Vancouver", "Calgary", "Edmonton", "Saskatoon", "Regina", "Winnipeg"], "labelsAt": 0.25, "labelLeft": ["Winnipeg"], "labelUp": ["Vancouver"],
                             "legend": [{"col": GOLD, "txt": "within 160 km"}, {"col": RED, "txt": "further"}]},
     f"The West is different. Vancouver hugs the border, but the prairie cities sit further back: Regina at {km('Regina')} kilometres, Calgary at {km('Calgary')}, Saskatoon at {km('Saskatoon')}, and Edmonton at {km('Edmonton')}. At {NB['lat']:.1f} degrees north, Edmonton is the most northerly of the {NB['n_big']} places in the list with half a million people or more. Even so, it is a long way from the north of the country.",
     "zoom on the West; cities labelled with their distance")
beat("b18", ch, "cn02_map", {"view": CA, "fit": True, "cities": True, "citiesAt": 0.05, "colourNear": True, "nearKm": 160, "lats": [{"lat": 60, "label": "60° N", "at": 0.1, "col": "#a9b3c7", "labelLon": -138}],
                             "labels": ["Whitehorse", "Yellowknife", "Iqaluit", "Inuvik", "Rankin Inlet"], "labelsAt": 0.3, "labelLeft": ["Iqaluit"],
                             "note": [f"north of 60°: {pc(D['land_north_of_60'])}% of the land", f"{D['n_cities_north_of_60']} places, {pc(D['pop_north_of_60'], 1)}% of the city population"], "noteAt": 0.5, "noteXY": [170, 150], "noteW": 700},
     f"And then the north. Everything above the 60th parallel, mostly Yukon, the Northwest Territories and Nunavut, is {pc(D['land_north_of_60'])} percent of Canada's area in this outline. Natural Earth lists {D['n_cities_north_of_60']} places up there, from Whitehorse and Yellowknife to Inuvik and Iqaluit. Together they hold {pc(D['pop_north_of_60'], 1)} percent of the city-list population.",
     "the whole country with the 60th parallel; the northern places labelled")
ch = "4 · Why the south"
beat("b19", ch, "cn02_map", {"view": CA, "fit": True, "cities": True, "citiesAt": 0, "lats": [{"lat": 49, "label": "49° N", "at": 0.1, "col": "#a9b3c7", "fill": GREEN, "labelLon": -138}],
                             "labels": ["Toronto", "Montréal", "Halifax"], "labelsAt": 0.4, "labelDown": ["Halifax"],
                             "note": [f"south of 49° N: {pc(D['land_south_of_49'], 1)}% of the land", f"{pc(D['pop_south_of_49'])}% of the city population"], "noteAt": 0.45, "noteW": 700},
     f"Here is a simpler way to see it. Draw the 49th parallel, the line the western border follows. Only {pc(D['land_south_of_49'], 1)} percent of Canada lies south of it: southern Ontario, southern Québec and the Maritimes. That {pc(D['land_south_of_49'], 1)} percent holds {pc(D['pop_south_of_49'])} percent of the city-list population. About two thirds of the people in the list live further south than Seattle.",
     "the 49th parallel; the land south of it shaded")
tc = ["Vancouver", "Toronto", "Winnipeg", "Yellowknife", "Iqaluit"]
beat("b20", ch, "cn02_temps", {"cities": tc, "cols": {"Vancouver": BLUE, "Toronto": GREEN, "Winnipeg": GOLD, "Yellowknife": "#d9a0c8", "Iqaluit": RED}, "step": 0.12,
                               "head": "average temperature by month, 1971–2000 (mean of the daily high and low)",
                               "foot": "data: Meteorological Service of Canada, via the WMO World Weather Information Service"},
     f"The first reason is warmth. These are average temperatures month by month, from the Meteorological Service of Canada's 1971 to 2000 averages, published by the World Meteorological Organization. In January, an average night in Toronto falls to about minus {abs(CL['Toronto']['jan_low']):.0f} degrees. In Winnipeg, minus {abs(CL['Winnipeg']['jan_low']):.0f}. In Yellowknife and Iqaluit, about minus {abs(CL['Yellowknife']['jan_low']):.0f}.",
     "monthly temperature lines for five cities")
order = ["Vancouver", "Toronto", "Montreal", "Winnipeg", "Edmonton", "Yellowknife", "Iqaluit"]
def dist_of(n): return CT["Montréal" if n == "Montreal" else n]["dist_km"]
beat("b21", ch, "hbars", {"head": "months averaging 10°C or more · city, distance from the US border · WMO normals 1971–2000", "x0": 720, "max": 7, "lh": 86, "y0": 250, "step": 0.08,
                          "rows": [{"label": f"{'Montréal' if n == 'Montreal' else n}, {dist_of(n):,.0f} km", "value": CL[n]["months_above_10"], "txt": str(CL[n]["months_above_10"]),
                                    "col": GREEN if CL[n]["months_above_10"] >= 5 else (GOLD if CL[n]["months_above_10"] > 0 else RED)} for n in order]},
     f"Count the months that average ten degrees or more. Vancouver and Toronto have {CL['Toronto']['months_above_10']}. Montréal, Winnipeg and Edmonton have {CL['Winnipeg']['months_above_10']}. Yellowknife has {CL['Yellowknife']['months_above_10']}, and Iqaluit none at all. Ten degrees is just a convenient mark, but the pattern holds whichever mark you pick: the warm months run out as you go north.",
     "bars: warm months by city, from the border northwards")
beat("b22", ch, "statement", {"lines": ["The warm edge is the south.", "So is the farmland, and the water route.", "And across the line is the United States."], "accent": [0]},
     "Warmth brings the rest with it. The farmland of the prairies and of southern Ontario and Québec is in the south. North of it lies the Canadian Shield, old hard rock with thin soils, and further north still, permafrost and tundra. In the east, the Great Lakes and the St Lawrence gave the old towns a water route to the Atlantic. The railways that tied the country together were built across the south. And just across the line is the United States, Canada's biggest trading partner. So Canadians are not drawn to the border itself. The border simply runs along Canada's warm southern edge, the part of the country where people could farm, build and trade.",
     "statement")
ch = "5 · Another cold giant"
RL, RPp = D["ru_land"], D["ru_pop"]
beat("c01", ch, "cn02_map", {"set": "ru", "view": [58.0, 41.0, 180.0, 78.0], "fitPts": [[57.0, 56.0], [60.0, 50.0], [131.0, 42.0], [179.0, 65.0], [100.0, 77.0], [140.0, 73.0], [80.0, 73.5]], "band": 300, "bandAt": 0.35, "cities": True, "citiesAt": 0.1, "colourNear": True, "nearKm": 300, "rk": 0.009, "scaleKm": 500,
                             "labels": ["Yekaterinburg", "Omsk", "Novosibirsk", "Krasnoyarsk", "Irkutsk", "Khabarovsk", "Vladivostok"], "labelsAt": 0.45, "labelUp": ["Krasnoyarsk"], "labelDown": ["Novosibirsk"], "labelLeft": ["Vladivostok"],
                             "legend": [{"col": GREEN, "txt": "within 300 km of the southern border"}, {"col": RED, "txt": "places further away"}]},
     f"If warmth is the reason, another cold country should show the same pull. Try Russia east of the Urals, cut here at 60 degrees east, with exactly the same method: distance from Russia's southern land border with Kazakhstan, Mongolia, China and North Korea. Natural Earth lists {D['ru_cities_total']} places there, worth about {D['ru_cities_pop_total'] / 1e6:.0f} million people. Yekaterinburg, Omsk, Novosibirsk, Krasnoyarsk, Irkutsk and Khabarovsk all lie in the south, strung along the line of the Trans-Siberian railway.",
     "Russia east of 60 E, its southern border, a 300 km band, cities near and far")
beat("c02", ch, "cn02_curves", {"head": "share of the city-list population within this distance of the country's southern land border · same method",
                                "series": [{"key": "cumulative", "col": GOLD, "label": "Canada", "half": "half: {km} km"}, {"key": "ru_cumulative", "col": BLUE, "label": "Russia east of 60° E", "half": "half: {km} km"}],
                                "xmax": 1000, "xstep": 100, "vlines": [[160, "160 km"]], "foot": "Natural Earth populated places, pop_max"},
     f"Here are the two curves together. Canada reaches half its list at {DF['0.5']:.0f} kilometres from the border. Siberia gets there at {D['ru_dist_for_half']:.0f}, with Yekaterinburg. Within 160 kilometres, Canada has {pc(PS['160'])} percent, Siberia {pc(RPp['160'])}. Siberia does lean south: by 500 kilometres it has {pc(RPp['500'])} percent of its list, on {pc(RL['500'])} percent of its land. But Canada's people sit right on the line, and Siberia's sit hundreds of kilometres back.",
     "two cumulative curves, Canada and Siberia")
beat("c03", ch, "hbars", {"head": "average latitude of the people in Natural Earth's city list (weighted by population)", "x0": 640, "max": 60, "lh": 110, "y0": 300,
                          "rows": [{"label": "Canada", "value": D["pop_weighted_lat"], "txt": f"{D['pop_weighted_lat']:.1f}° N", "col": GOLD},
                                   {"label": "Russia, all", "value": D["ru_all_pop_weighted_lat"], "txt": f"{D['ru_all_pop_weighted_lat']:.1f}° N", "col": BLUE},
                                   {"label": "Russia east of 60° E", "value": D["ru_east_pop_weighted_lat"], "txt": f"{D['ru_east_pop_weighted_lat']:.1f}° N", "col": BLUE}],
                          "foot": f"Moscow {D['moscow_lat']:.1f}° N · Edmonton {NB['lat']:.1f}° N · Toronto {CT['Toronto']['lat']:.1f}° N · Vladivostok {RT['Vladivostok']['lat']:.1f}° N"},
     f"The bigger difference is latitude. Weight every place by its population, and the average person in Canada's list lives at {D['pop_weighted_lat']:.1f} degrees north. In Russia's list, it is {D['ru_all_pop_weighted_lat']:.1f}, about {D['lat_gap_km']:,} kilometres further north. Moscow, at {D['moscow_lat']:.1f} degrees, is further north than every Canadian place of half a million people, and so are {D['ru_big_total'] - len(D['ru_big_south_of_edmonton'])} of Russia's {D['ru_big_total']}. Toronto sits at about the latitude of Vladivostok, at the far southern tip of Russia's Pacific coast.",
     "bars: population-weighted latitude")
beat("c04", ch, "statement", {"lines": ["Canada's warm edge is its border.", "Its people are pressed against it,", "because there is nowhere warmer to go."], "accent": [0]},
     "So both cold giants lean towards their warm edge. The difference is where that edge lies. Russia's people live mostly in the west, around Moscow, at latitudes where Canada has almost no one. Canada's warm edge is its border with the United States, and its people are pressed right up against it, because inside Canada there is nowhere warmer to go.",
     "statement")
beat("b23", "Limits", "bullets", {"head": "Limits", "numbered": True, "items": [f"{D['cities_total']} places, about {pc(D['list_cover'])}% of Natural Earth's national total", "Population estimates, not a census", "A border line on a world map; sea boundaries not drawn", "60° E is a rough stand-in for the Urals"]},
     f"Now the limits. Natural Earth lists {D['cities_total']} Canadian places, worth about {pc(D['list_cover'])} percent of its own national estimate, so these are shares of the city list, not of every Canadian, and the list leans towards big cities near the border. Its figures are metropolitan estimates, not a census. The border is a line on a world map at one to fifty million, measured where the two outlines meet; it stops at the coasts, so the sea boundary off Vancouver Island is not part of it. And cutting Russia at 60 degrees east is only a rough stand-in for the Urals. Read the Siberia comparison as a sketch, not a census.",
     "numbered limits")
beat("b24", "Three things", "bullets", {"head": "Three things", "numbered": True, "items": [f"Statistics Canada: {pc(OF['statcan_share_100'])}% within 100 km of the border", f"The city list: {pc(PS['160'])}% within 160 km; 90% only by about {round(DF['0.9'], -1):.0f} km", f"{pc(D['land_south_of_49'])}% of the land, south of 49° N: {pc(D['pop_south_of_49'])}% of the city population"]},
     f"Three things. Statistics Canada's own figure is {pc(OF['statcan_share_100'])} percent of Canadians within 100 kilometres of the border, and I could not find an official source for ninety percent within 160. Natural Earth's city list, which leans towards big border cities, has {pc(PS['160'])} percent within 160 kilometres, and only reaches ninety at about {round(DF['0.9'], -1):.0f}. And the {pc(D['land_south_of_49'])} percent of Canada that lies south of the 49th parallel holds {pc(D['pop_south_of_49'])} percent of the people in the list. Canada lives on its warm edge.",
     "numbered summary")
beat("b25", "", "cn02_endcard", {"next_label": "Next on Contour Notes", "next": ["Africa's ruler-straight", "borders"]},
     "This is Contour Notes: why places are the way they are, drawn from the data. The sources, and how this was made, are in the description. Next time: Africa's ruler-straight borders.",
     "end card with space for YouTube end-screen elements")
sb = {"episode": "cn02", "title": "Why Most Canadians Live Close to the US Border", "voice": "bf_emma", "lang": "en-gb", "speed": 0.95, "gap": 0.6, "tail": 11, "beats": OUT}
(H / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(OUT), "beats", sum(len(b["text"].split()) for b in OUT), "words")
