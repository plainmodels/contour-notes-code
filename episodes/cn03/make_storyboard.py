"""Write cn03/storyboard.json. Numbers come from data.json (the Natural Earth computation) and verified sources (factcheck.csv)."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; D = json.loads((H / "data.json").read_text())
A = D["af"]; BC = D["by_continent"]; S_ = D["src"]; P_ = S_["paine"]; L = D["lines"]; NR = D["near"]; BD = D["africa_bands"]
pc = lambda x, nd=0: f"{x * 100:.{nd}f}"
st = lambda c: BC[c]["straight_share"]; ll = lambda c: BC[c]["latlon_share"]
SAY = {"Ricart-Huguet": "Ricart-Oo-get", "Qiu": "Chew", "Matuszeski": "Matoo-shefski", "Okumu": "Oh-koo-moo", "Wafula": "Wa-foola",
       "Kalahari": "Kala-hari", "Barbour": "Barber", "Ubangi": "Oo-bangi"}
OUT = []
def beat(id, chapter, scene, p, text, visual, sfx=None):
    b = {"id": id, "chapter": chapter, "scene": scene, "p": p, "text": text, "visual": visual}
    say = text
    for k, v in SAY.items(): say = say.replace(k, v)
    if say != text: b["say"] = say
    if sfx: b["sfx"] = sfx
    OUT.append(b)
AFV = [-19.0, -36.0, 53.0, 38.0]; AFBOX = [90, 110, 1000, 920]
LEG = [{"col": "#e8c170", "txt": "straight, on a parallel or meridian"}, {"col": "#f4ead2", "txt": "straight, slanted"}, {"col": "rgba(244,234,210,0.55)", "txt": "the rest", "thin": True}]
GOLD, CREAM, BLUE, GREEN, RED, GREY = "#e8c170", "#f4ead2", "#6fb7d6", "#8fd19e", "#e8775a", "#7f93b8"

beat("b01", "", "cn03_map", {"view": AFV, "box": AFBOX, "conts": ["AF"], "plain": True, "note": ["Africa's land borders", f"{A['pairs']} borders between two countries", f"about {round(A['total'], -3):,} km in all"], "notePos": [1160, 300], "noteW": 660, "noteAt": 0.35},
     f"This is Africa, with every land border between two of its countries, drawn from Natural Earth, the free public map data I use on this channel. There are {A['pairs']} of them, about {round(A['total'], -3):,} kilometres in all. Most of these lines wander: along rivers, over ridges, along old frontiers. But some of them do something no river ever does.",
     "Africa's borders, all drawn plain")
beat("b02", "", "cn03_map", {"view": AFV, "box": AFBOX, "conts": ["AF"], "straightAt": 0.03, "straightDur": 2.5, "note": [f"{pc(st('Africa'), 1)}% ruler-straight", f"{A['straight']:,} of {A['total']:,} km", f"Europe, same test: {pc(st('Europe'), 1)}%"], "notePos": [1160, 250], "noteW": 660, "noteAt": 0.35,
                              "legend": LEG, "legendPos": [1160, 620], "legendCol": True, "legendAt": 0.2},
     f"They run dead straight. These are the stretches that hold one direction for at least fifty kilometres. I measured them: {A['straight']:,} kilometres, or {pc(st('Africa'), 1)} percent of all Africa's land borders. Run exactly the same test on Europe, and the answer is {pc(st('Europe'), 1)} percent.",
     "the straight stretches draw in, gold and cream", sfx=[[0.05, "hit"]])
beat("b03", "", "title", {"title": ["Why Africa's borders", "are ruler-straight"], "sub": "measured from Natural Earth's map data, border by border"},
     "So who drew these lines, and when? Why are they here, and not somewhere else? And is the famous story about them true?", "title card")
beat("b04", "In this video", "bullets", {"head": "We will find out", "items": ["What counts as a straight line", "How Africa compares with four other continents", "Who drew the lines, and when", "Where the ruler came out, and the limits"]},
     "We will define exactly what straight means, compare Africa with Europe, Asia and the Americas, find out who actually drew the lines and when, which is not quite the story you may have heard, and see where on the continent the ruler came out.",
     "four bullets")
ch = "1 · What counts as straight"
beat("b05", ch, "card", {"label": "the data", "big": f"{A['segments']:,} pieces", "where": [f"{A['pairs']} borders between two African countries", "every edge shared by exactly two country outlines", "Natural Earth 1:50m · length on the curved Earth"], "foot": "then: which way does each piece point?"},
     f"First, the data. Natural Earth draws each country as an outline, and neighbours share exactly the same points along their border. In Africa that gives {A['pairs']} borders between pairs of countries, made of {A['segments']:,} short pieces from one map point to the next. For every piece I measured its length on the curved Earth, and the direction it points on the map.",
     "data card")
ML, MR = D["method"]["left"], D["method"]["right"]
beat("b06", ch, "cn03_method", {"head": "the rule: every piece within 2° of the same direction, for at least 50 km",
                               "left": ["straight", f"{ML['km']} km, directions within {ML['spread']}°"], "right": ["not straight", "follows the river and keeps turning"]},
     f"Then the rule. A stretch counts as straight when every piece in it points within two degrees of the same direction, for at least fifty kilometres. On the left, part of the border between Kenya and Tanzania: {ML['km']} kilometres, and its pieces never vary by more than {ML['spread']} degrees. On the right, the border between the two Congos, which follows a river and keeps turning. And when a straight stretch runs due east-west along one line of latitude, or due north-south along one line of longitude, I count it as following a parallel or a meridian.",
     "two real borders side by side: a straight one and a river")
beat("b07", ch, "hbars", {"head": f"Africa's {A['total']:,} km of land border, by what it does · computed from Natural Earth", "x0": 700, "max": A["curved"] * 1.08, "bw": 900,
                         "rows": [{"label": "along a parallel", "value": A["parallel"], "txt": f"{A['parallel']:,} km", "col": GOLD}, {"label": "along a meridian", "value": A["meridian"], "txt": f"{A['meridian']:,} km", "col": GOLD},
                                  {"label": "straight, slanted", "value": A["oblique"], "txt": f"{A['oblique']:,} km", "col": CREAM}, {"label": "not straight", "value": A["curved"], "txt": f"{A['curved']:,} km", "col": GREY}],
                         "foot": f"straight in all: {A['straight']:,} km, {pc(st('Africa'), 1)}% · on a parallel or meridian: {pc(ll('Africa'), 1)}%"},
     f"Here is how Africa's {round(A['total'], -3):,} kilometres break down. {A['parallel']:,} kilometres run along parallels, east to west. {A['meridian']:,} run along meridians, north to south. That is {pc(ll('Africa'), 1)} percent of the total. A bigger share, {A['oblique']:,} kilometres, is straight but slanted: lines drawn from one point to another. The other {A['curved']:,} kilometres, about two thirds, are not straight by this test.",
     "bars: parallels, meridians, slanted, the rest")
G = {(r["X"], r["Y"]): r for r in D["grid"]}
rows = [[f"{int(Y)} km", f"{pc(G[(0.5, Y)]['Africa']['straight'])}%", f"{pc(G[(2.0, Y)]['Africa']['straight'])}%", f"{pc(G[(10.0, Y)]['Africa']['straight'])}%", f"{pc(G[(2.0, Y)]['Europe']['straight'], 1)}%"] for Y in (25.0, 50.0, 100.0, 200.0)]
beat("b08", ch, "table", {"head": "Africa: share of land border counted as straight, for other choices of the rule · last column: Europe", "hdr": ["straight for at least", "within 0.5°", "within 2°", "within 10°", "Europe, 2°"], "cols": [0, 700, 1000, 1300, 1560],
                         "rows": rows, "hl": [], "lh": 82, "y0": 300, "step": 0.08, "foot": "the setting used in this video: within 2°, at least 50 km"},
     f"Is two degrees and fifty kilometres a fair choice? Here is what happens if I change it. Ask for a hundred kilometres, and Africa's share falls to {pc(G[(2.0, 100.0)]['Africa']['straight'])} percent. Accept twenty-five, and it rises to {pc(G[(2.0, 25.0)]['Africa']['straight'])}. The exact number depends on the rule. But Europe, measured the same way, never gets above {pc(D['grid_eu_max'])} percent, and Africa's share is at least {int(D['grid_ratio_min'])} times Europe's at every setting.",
     "table: sensitivity to the angle and the length")
ch = "2 · Africa and the rest"
order = sorted(["Africa", "North America", "South America", "Asia", "Europe"], key=lambda c: -st(c))
beat("b09", ch, "hbars", {"head": "share of each continent's land borders that is straight (within 2°, at least 50 km) · Natural Earth 1:50m", "x0": 640, "max": 0.55, "bw": 1000,
                         "rows": [{"label": c, "value": st(c), "txt": f"{pc(st(c), 1)}%", "col": GOLD if c == "Africa" else GREY} for c in order],
                         "foot": "borders between countries on two different continents are left out of both"},
     f"Now the other continents, with the same rule. {pc(st('South America'), 1)} percent of South America's land borders are straight. {pc(st('Asia'), 1)} percent of Asia's. {pc(st('Europe'), 1)} percent of Europe's. Africa's {pc(st('Africa'), 1)} percent is more than twice the share of South America or Asia. But Africa is not at the top. North America is, at {pc(st('North America'), 1)} percent.",
     "bars: five continents")
beat("b10", ch, "cn03_map", {"view": [-172.0, 12.0, -48.0, 72.0], "conts": ["NA"], "straightAt": 0.05, "labels": ["CAN", "USA", "MEX"], "labelPx": 26,
                            "tags": [{"t": "49° N", "lon": -112.0, "lat": 50.6, "col": GOLD, "at": 0.25}, {"t": "141° W", "lon": -140.0, "lat": 66.0, "col": GOLD, "at": 0.3}],
                            "note": [f"{pc(st('North America'))}% straight", f"{round(BC['North America']['straight']):,} km of straight border", f"Africa: {A['straight']:,} km"], "notePos": [1170, 650], "noteW": 600, "noteAt": 0.45},
     f"That is mostly one border. Canada and the United States share about {L['can_usa_49']:,} kilometres along the forty-ninth parallel in this data, and another {L['can_usa_141']:,} along the 141st meridian west, in Alaska. Add the slanted lines to Mexico, and a few long lines make up half the border of a continent with few borders. In kilometres, Africa has about {D['af_vs_na_km']} times as much straight border as North America.",
     "North America with its straight lines", sfx=[[0.02, "whoosh"]])
pan = [{"view": [-12.0, 35.0, 45.0, 71.0], "conts": ["EU"], "title": "Europe", "sub": f"{pc(st('Europe'), 1)}% straight"},
       {"view": [30.0, 10.0, 64.0, 40.0], "conts": ["AS"], "title": "Arabia and its neighbours", "sub": f"Asia: {pc(st('Asia'), 1)}%"},
       {"view": [-82.0, -56.0, -33.0, 13.0], "conts": ["SA"], "title": "South America", "sub": f"{pc(st('South America'), 1)}% straight"}]
beat("b11", ch, "cn03_panels", {"panels": pan, "head": "the same rule, drawn the same way", "y": 220, "h": 660},
     f"Where the other continents do have straight lines, they cluster. In Asia, {pc(D['asia_arabia_share'])} percent of the straight border length belongs to the countries of the Arabian Peninsula and their northern neighbours, Jordan, Iraq and Syria. In South America, {pc(D['sa_bolivia_share'])} percent is on the borders of Bolivia and Paraguay. In Europe there is almost nothing: the longest straight stretch is {L['pol_rus']} kilometres, between Poland and the Kaliningrad region of Russia.",
     "three panels: Europe, Arabia, South America")
order2 = sorted(["Africa", "North America", "South America", "Asia", "Europe"], key=lambda c: -ll(c))
beat("b12", ch, "hbars", {"head": "share of each continent's land borders that runs along a parallel or a meridian · same rule", "x0": 640, "max": 0.36, "bw": 1000,
                         "rows": [{"label": c, "value": max(ll(c), 0.002), "txt": f"{pc(ll(c), 1)}%", "col": GOLD if c == "Africa" else GREY} for c in order2]},
     f"Lines of latitude and longitude are rarer still. {pc(ll('Africa'), 1)} percent of Africa's land borders run along a parallel or a meridian. In South America it is {pc(ll('South America'), 1)} percent, in Asia {pc(ll('Asia'), 1)}, and in Europe, by this test, none at all. Again only North America, with its forty-ninth parallel, has a higher share.",
     "bars: parallels and meridians by continent")
ch = "3 · The lines on the map"
T = D["top_af"]
beat("b13", ch, "table", {"head": "Africa's longest straight lines in this data · Natural Earth 1:50m", "hdr": ["border", "length", "what it follows"], "cols": [0, 820, 1440],
                         "rows": [[f"{r['a']} – {r['b']}", f"{r['km']:,} km", r["what"]] for r in T], "hl": [], "lh": 70, "y0": 230, "step": 0.06, "foot": "the Egypt–Sudan line is broken in two near the Nile"},
     f"These are Africa's longest straight lines in this data. At the top, Egypt and Sudan, {T[0]['km']:,} kilometres along the twenty-second parallel north, broken only near the Nile. Then two slanted lines, each over nine hundred kilometres: Mali and Mauritania, and Libya and Chad. Then Egypt and Libya along the twenty-fifth meridian east. Then more slanted lines, in the Sahara and in the east.",
     "table of the longest straight lines")
beat("b14", ch, "cn03_map", {"view": [13.0, 14.0, 40.0, 33.0], "conts": ["AF"], "hl": ["EGY-SDN", "EGY-LBY", "SDN-TCD", "LBY-TCD", "LBY-SDN"], "straightAt": 0.05,
                            "grat": [{"lat": 22, "lab": "22° N"}, {"lon": 25, "lab": "25° E"}], "gratAt": 0.15, "labels": ["EGY", "LBY", "SDN", "TCD"], "labelPx": 28, "scaleKm": 300},
     f"Zoom in on the north east. Egypt's southern border sits on the twenty-second parallel. Its western border with Libya follows the twenty-fifth meridian for {L['egy_lby_25']} kilometres in this data, and further south Sudan meets Chad along the twenty-fourth meridian for {L['sdn_tcd_24']}. The slanted line between Libya and Chad runs {L['lby_tcd']} kilometres without a bend.",
     "north-east Africa with 22° N and 25° E")
beat("b15", ch, "quote", {"lines": ["The word 'Sudan' in this Agreement", "means all the territories", "South of the 22nd parallel of latitude …"], "hl": [2],
                         "src": "Anglo-Egyptian Agreement, Cairo, 19 January 1899, Article I · Wikisource transcription, read 16 November 2026", "src_short": "1899 agreement",
                         "foot": f"in this data: {L['egy_sdn_22']:,} km along 22° N"},
     "That parallel came from paper, not from the ground. It is written into an agreement between Britain and Egypt, signed in Cairo on 19 January 1899. Its first article defines the Sudan as all the territories south of the twenty-second parallel of latitude. A line of latitude became a border.",
     "quote card: the 1899 agreement")
beat("b16", ch, "cn03_map", {"view": [10.5, -30.5, 27.5, -15.5], "conts": ["AF"], "hl": ["NAM-ZAF", "BWA-NAM", "AGO-NAM"], "straightAt": 0.05,
                            "grat": [{"lon": 20, "lab": "20° E"}, {"lon": 21, "lab": "21° E", "dy": 34}, {"lat": -22, "lab": "22° S"}], "gratAt": 0.2, "labels": ["NAM", "BWA", "ZAF", "AGO"], "labelPx": 28, "scaleKm": 200},
     f"In the south west, the paper trail is just as clear. An agreement between Britain and Germany, signed in Berlin on 1 July 1890, set the eastern edge of German South West Africa, today's Namibia: up the twentieth meridian east to the twenty-second parallel south, along it to the twenty-first meridian, and north along that. In this data, Namibia meets South Africa on the twentieth meridian for {L['nam_zaf_20']} kilometres, and Botswana on the twentieth and twenty-first for {L['bwa_nam_20'] + L['bwa_nam_21']} more. Signed in Berlin, but five years after the famous conference, and by just two powers.",
     "Namibia's meridian borders")
beat("b17", ch, "cn03_map", {"view": [-18.0, 11.0, 26.0, 33.0], "conts": ["AF"], "kinds": ["o"], "straightAt": 0.05, "labels": ["MRT", "MLI", "DZA", "NER", "LBY", "TCD"], "labelPx": 28, "scaleKm": 500,
                            "legend": [{"col": CREAM, "txt": "straight, slanted"}], "legendAt": 0.1},
     f"But most of Africa's straight border is not on a parallel or a meridian at all. {A['oblique']:,} kilometres are slanted lines from one point to another, like these across the Sahara between Mauritania, Mali, Algeria, Niger, Libya and Chad. A parallel or a meridian can be written down as one number. A slanted line needs only two points. Neither needs anyone to have walked the ground in between.",
     "the Sahara's slanted lines")
ch = "4 · Who drew them, and when"
beat("b18", ch, "quote", {"lines": ["Any Power which henceforth takes possession", "of a tract of land on the coasts", "of the African Continent …"], "hl": [1],
                         "src": "General Act of the Berlin Conference, signed 26 February 1885, Article 34 · read 16 November 2026", "src_short": "General Act, 1885",
                         "foot": "the rest of the article: notify the other signatories"},
     "You have probably heard that Africa's borders were drawn at the Berlin Conference, which met from November 1884 to February 1885. That is not really what it did. Its General Act, signed on 26 February 1885, set rules. Article 34, for example, says that any power which takes new land on the coasts of Africa must notify the others. A recent study of every border between two African countries concludes that the conference addressed the Congo region only, and that even the boundaries it created there were later revised.",
     "quote card: Article 34 of the General Act")
beat("b19", ch, "quote", {"lines": ["The Berlin Congo Conference exemplified", "European greed and shamelessness,", "but minimally impacted borders."], "hl": [2],
                         "src": "J. Paine, X. Qiu, J. Ricart-Huguet, American Political Science Review 119(1), 2025 · read 16 November 2026", "src_short": "APSR, 2025"},
     "That study is by the political scientists Jack Paine, Xiaoyan Qiu and Joan Ricart-Huguet. Their verdict, in one sentence: the Berlin Congo Conference exemplified European greed and shamelessness, but minimally impacted borders.",
     "quote card: Paine, Qiu and Ricart-Huguet")
beat("b20", ch, "hbars", {"head": f"Africa's {P_['n']} borders between two countries, by 1887 · Paine, Qiu and Ricart-Huguet (2025)", "x0": 720, "max": 100, "bw": 900,
                         "rows": [{"label": "first drawn, in some form", "value": P_["init_1887"], "txt": f"{P_['init_1887']}%", "col": GOLD}, {"label": "in their final form", "value": P_["final_1887"], "txt": f"{P_['final_1887']}%", "col": RED}],
                         "foot": f"the median border: first drawn in {P_['median_init']}, in its final form by {P_['median_final']}"},
     f"They traced the history of all {P_['n']} borders. By 1887, two years after the conference, {P_['init_1887']} percent had been drawn in some first form, but only {P_['final_1887']} percent were in their final form. The median border was first drawn in {P_['median_init']} and settled in {P_['median_final']}. Africa's borders were made one at a time, mostly in agreements between two European powers.",
     "bars: borders drawn by 1887")
CU = D["cod_uga"]
beat("b21", ch, "quote", {"lines": ["It was easy to write down the meridian on paper", "at a conference in Brussels, but […] the colonial", "administrators in the Congo and Uganda could not", "easily trace the meridian on the ground."], "hl": [0],
                         "src": "W. Okumu, quoted in AU Border Programme, Delimitation and Demarcation of Boundaries in Africa, 2013", "src_short": "AU Border Programme",
                         "foot": f"today, in this data, that border winds between {CU['lon_min']:.1f}° and {CU['lon_max']:.1f}° E"},
     f"And a line on paper did not always survive the ground. The African Union's own guide to border demarcation recalls an agreement between Britain and Belgium in 1894 that first put the border between Lakes Edward and Albert on the thirtieth meridian east. As the scholar Wafula Okumu writes, it was easy to write down the meridian on paper at a conference in Brussels, but the administrators in the Congo and Uganda could not easily trace it on the ground. Today, in this data, the border there is not a straight line at all.",
     "quote card: Okumu on the 30th meridian")
ch = "5 · Where the ruler came out"
bn = BD["north of 15N"]["straight_share"]; bm = BD["15N to 15S"]["straight_share"]; bs = BD["south of 15S"]["straight_share"]
beat("b22", ch, "hbars", {"head": "share of Africa's land border that is straight, by latitude (middle of each stretch) · computed", "x0": 700, "max": 0.75, "bw": 900,
                         "rows": [{"label": "north of 15° N", "value": bn, "txt": f"{pc(bn)}%", "col": GOLD}, {"label": "15° N to 15° S", "value": bm, "txt": f"{pc(bm)}%", "col": GREY}, {"label": "south of 15° S", "value": bs, "txt": f"{pc(bs)}%", "col": GOLD}],
                         "foot": f"border length: {BD['north of 15N']['straight'] + BD['north of 15N']['curved']:,} km north, {BD['15N to 15S']['straight'] + BD['15N to 15S']['curved']:,} km in the middle, {BD['south of 15S']['straight'] + BD['south of 15S']['curved']:,} km south"},
     f"So where did the ruler come out? Split Africa's borders by latitude. North of fifteen degrees north, a band that takes in the Sahara, {pc(bn)} percent of the border length is straight. In the wide middle of the continent, between fifteen north and fifteen south, only {pc(bm)} percent. South of fifteen south, {pc(bs)} percent, and {pc(D['south_namibia_share'])} percent of that straight length is on Namibia's borders.",
     "bars: straight share by latitude band")
beat("b23", ch, "cn03_map", {"view": AFV, "box": AFBOX, "conts": ["AF"], "places": True, "placesAt": 0.1, "note": ["towns within 25 km", f"of straight borders: {NR['straight']['places_per_1000km']} per 1,000 km", f"of other borders: {NR['curved']['places_per_1000km']} per 1,000 km"],
                            "notePos": [1160, 250], "noteW": 680, "noteAt": 0.4,
                            "legend": [{"col": GOLD, "txt": "town near a straight border"}, {"col": CREAM, "txt": "town near another border"}], "legendPos": [1160, 620], "legendCol": True},
     f"Now add people. Natural Earth lists {NR['n_places']:,} towns and cities in Africa. Within twenty-five kilometres of a straight border there are {NR['straight']['places_within_25km']}: about {NR['straight']['places_per_1000km']} for every thousand kilometres of border. Near the other borders there are {NR['curved']['places_within_25km']}, or {NR['curved']['places_per_1000km']} per thousand kilometres. Add up their listed populations and it is about {NR['straight']['pop_per_km']} city dwellers per kilometre of straight border, against {NR['curved']['pop_per_km']} for the rest. The straight lines run through emptier land.",
     "Africa's towns and cities, gold near straight borders")
beat("b24", ch, "statement", {"lines": [f"Borders mostly in deserts: {P_['desert_straight']}%", "have straight lines as their main feature.", f"All the other borders: {P_['nondesert_straight']}%."], "accent": [0], "sub": f"Paine, Qiu and Ricart-Huguet (2025): {P_['desert_n']} desert and {P_['nondesert_n']} other borders"},
     f"The historians' count says the same. Among the {P_['desert_n']} borders that lie mostly in deserts, straight lines are the main feature of {P_['desert_straight']} percent. Among the other {P_['nondesert_n']}, of {P_['nondesert_straight']} percent. Their explanation: deserts had few people, fewer natural features to follow, and mattered less to the European powers.",
     "statement: deserts and straight lines")
ch = "6 · The 80 percent claim"
claims = [{"label": "Alesina, Easterly, Matuszeski 2011", "value": S_["aem_latlon"], "txt": f"{S_['aem_latlon']}%", "col": RED},
          {"label": "Barbour 1961, by length", "value": S_["barbour_latlon"], "txt": f"{S_['barbour_latlon']}%", "col": RED},
          {"label": "Paine et al. 2025, by count", "value": P_["latlon"], "txt": f"{P_['latlon']}%", "col": GOLD},
          {"label": "this measure, by length", "value": ll("Africa") * 100, "txt": f"{pc(ll('Africa'), 1)}%", "col": GREEN}]
beat("b25", ch, "hbars", {"head": "share of African borders said to follow parallels and meridians", "x0": 820, "max": 100, "bw": 820, "rows": claims, "lh": 96,
                         "foot": f"Paine et al.: main feature of each border, quoting the 80% and 44% figures · loosest rule I tried here: {pc(D['latlon_max_af'])}%"},
     f"Which brings us to a number you will find in books and articles: that eighty percent of African borders follow lines of latitude and longitude. It appears in a 2011 economics paper by Alesina, Easterly and Matuszeski, and Paine and his co-authors quote it as an example of overstatement. An older estimate, by K. M. Barbour in 1961, put parallels and meridians at {S_['barbour_latlon']} percent of border length. Counting borders by their main feature, Paine's team found {P_['latlon']} percent. My measure, by length, gives {pc(ll('Africa'), 1)} percent.",
     "bars: four estimates")
sm = {r["km"]: r for r in D["simplify"]}
beat("b26", ch, "cn03_curve", {"head": "share of land border counted as straight, after simplifying every border further · same rule", "xlab": "extra simplification (Douglas–Peucker tolerance)",
                              "series": [{"c": "Africa", "col": GOLD, "label": "Africa", "lw": 7, "dy": -20}, {"c": "North America", "col": GREY, "label": "N. America", "dy": 12}, {"c": "South America", "col": GREEN, "label": "S. America", "dy": 26},
                                         {"c": "Asia", "col": BLUE, "label": "Asia", "dy": 34}, {"c": "Europe", "col": CREAM, "label": "Europe"}],
                              "foot": "smoothing makes every continent look straighter; Africa stays above Europe, Asia and South America at every step"},
     f"One more check, because the map itself is a simplification. At one to fifty million, small bends are smoothed away, and a smoothed line looks straighter. So I simplified every border further, from half a kilometre up to ten, and measured again. Straightness rises everywhere. Europe goes from {pc(sm[0]['Europe']['straight'], 1)} percent to {pc(sm[5]['Europe']['straight'])} percent at five kilometres. So against a detailed map, the shares in this video are probably too high, on every continent. But the order holds: Africa stays above Europe, Asia and South America at every step.",
     "line chart: straight share against extra simplification")
beat("b27", "Limits", "bullets", {"head": "Limits", "numbered": True, "items": ["A world map at 1:50m: smoothed, so straighter", "Borders across lakes count, like Lake Victoria's", "Two de facto lines left out (Western Sahara, Somaliland)", "History from the sources read; the numbers are computed"]},
     f"Now the limits. This is a world map at one to fifty million, so every border is smoothed, which pushes all the straight shares up. Borders across lakes count too: Tanzania and Uganda share {L['tza_uga_1s']} kilometres along the first parallel south, much of it across Lake Victoria. I left out two lines Natural Earth draws inside disputed territory: one inside Western Sahara, and the Somaliland line. Keeping them gives {pc(D['as_drawn']['Africa']['straight_share'], 1)} percent instead of {pc(st('Africa'), 1)}. Borders between two continents, like Egypt and Israel, are left out.",
     "numbered limits")
beat("b28", "Three things", "bullets", {"head": "Three things", "numbered": True, "items": [f"{pc(st('Africa'))}% of Africa's land borders run straight; Europe's {pc(st('Europe'), 1)}%", "Drawn treaty by treaty, mostly after Berlin", "The ruler came out where few people lived"]},
     f"Three things. About {pc(st('Africa'))} percent of Africa's land borders run dead straight for fifty kilometres or more, against {pc(st('Europe'), 1)} percent of Europe's, and only {pc(ll('Africa'))} percent follow a parallel or a meridian. They were drawn one agreement at a time, mostly in the decades after the Berlin Conference, not at it. And the ruler came out where few people lived.",
     "numbered summary")
beat("b29", "", "cn03_endcard", {"next_label": "Next on Contour Notes", "next": ["How much of Russia's coast", "can actually be used?"]},
     "This is Contour Notes: why places are the way they are, drawn from the data. The sources, and how this was made, are in the description. Next time: Russia's enormous coastline, and how much of it can actually be used.",
     "end card with space for YouTube end-screen elements")
sb = {"episode": "cn03", "title": "Why Africa's Borders Are Ruler-Straight", "voice": "bf_emma", "lang": "en-gb", "speed": 0.95, "gap": 0.6, "tail": 11, "beats": OUT}
(H / "storyboard.json").write_text(json.dumps(sb, indent=1, ensure_ascii=False))
print(len(OUT), "beats", sum(len(b["text"].split()) for b in OUT), "words")
