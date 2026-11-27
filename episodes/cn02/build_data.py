"""cn02 data.json from experiments/cn02-canada/results.json + extras.json plus verified outside figures (see factcheck.csv)."""
import json, pathlib
H = pathlib.Path(__file__).resolve().parent; EX = H.parent / "experiments/cn02-canada"
R = json.loads((EX / "results.json").read_text()); X = json.loads((EX / "extras.json").read_text())
C = R["cities"]; P = R["cities_pop_total"]
keep = ("canada_area_grid_km2", "canada_area_poly_km2", "border_km", "land_south", "land_any", "land_south_km2", "land_south_of_49", "land_curve", "cities_total",
        "cities_pop_total", "ne_pop_est", "ne_pop_year", "pop_south", "pop_any", "n_south", "cumulative", "dist_for_share", "pop_south_of_49", "seattle_lat",
        "pop_south_of_seattle", "pop_weighted_lat", "n_cities_north_of_60", "pop_north_of_60", "land_north_of_60", "check_max_abs_km", "outline_rings",
        "border_south", "border_alaska", "land", "neighbours", "ru_border_km", "ru_east_area_km2", "ru_land", "ru_cities_total", "ru_cities_pop_total", "ru_pop",
        "ru_cumulative", "ru_all_pop_weighted_lat", "ru_east_pop_weighted_lat", "ru_border", "ru_outline", "ru_neighbours", "ru_land_layer")
data = {k: R[k] for k in keep}
data["cities"] = [{k: c[k] for k in ("name", "lon", "lat", "pop_max", "dist_km", "dist_alaska_km")} for c in C]
data["ru_cities"] = R["ru_cities"]
data.update({k: X[k] for k in X})
data["corridor_share_100"] = round(sum(c["pop_max"] for c in C if c["dist_km"] <= 100 and -83.2 < c["lon"] < -71) / P, 4)   # Windsor to Québec City
data["border_min_lat"] = min(y for r in R["border_south"] for x, y in r)
data["alaska_max_diff_300"] = max(R["pop_any"][k] - R["pop_south"][k] for k in ("50", "100", "160", "200", "300"))
data["list_cover"] = round(P / R["ne_pop_est"], 3)
# Statistics Canada, The Daily, 8 February 2017 (2016 Census), read in full 16 Nov 2026
data["official"] = {"statcan_share_100": 0.66, "statcan_territory_share": 0.04, "census_2016": 35151728, "statcan_land_km2_text": "close to 9 million square kilometres",
                    "quote": "In 2016, two out of three people (66%) lived within 100 kilometres of the southern Canada–United States border, an area that represents about 4% of Canada's territory.",
                    "url": "https://www150.statcan.gc.ca/n1/daily-quotidien/170208/dq170208a-eng.htm"}
data["claim"] = {"quote": "90% of Canadians live within 100 miles (160 km) of the US border.", "src": "Geography Realm, “Interesting Geography Facts About the US-Canada Border”",
                 "url": "https://www.geographyrealm.com/interesting-geography-facts-about-the-us-canada-border/"}
(H / "data.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
print("data.json", round((H / "data.json").stat().st_size / 1e3), "kB; corridor", data["corridor_share_100"], "cover", data["list_cover"], "min lat", data["border_min_lat"], "alaska diff", data["alaska_max_diff_300"])
