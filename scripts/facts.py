"""Print the figures quoted in README.md and the chart titles, from data/.
    python3 scripts/facts.py
"""
import csv, pathlib

D = pathlib.Path(__file__).resolve().parent.parent / "data"
air = list(csv.DictReader(open(D / "airports.csv")))
p = {(r["icao"], int(r["year"])): int(r["passengers"]) for r in csv.DictReader(open(D / "passengers.csv"))}
print(len(air), "airports in", air[0]["latest_year"], "|", len({r["country"] for r in csv.DictReader(open(D / "passengers.csv"))}), "country labels")
print("busiest", [(r["airport"], r["passengers_latest"]) for r in air[:20]])
both = [r for r in air if r["passengers_2019"] and r["icao"] != "EDDB"][:30]
for r in sorted(both, key=lambda r: -float(r["change_percent"])):
    print(r["airport"], r["passengers_2019"], r["passengers_latest"], r["change_percent"])
berlin = [sum(p.get((c, y), 0) for c in ("EDDB", "EDDT")) for y in (2019, int(air[0]["latest_year"]))]
print("Berlin, both airports in 2019 and the one now", berlin, f"{100 * (berlin[1] / berlin[0] - 1):.1f}%")
print("Paris CDG", [(y, v) for (c, y), v in p.items() if c == "LFPG" and y >= 2019], "Madrid", [(y, v) for (c, y), v in p.items() if c == "LEMD" and y >= 2019])
