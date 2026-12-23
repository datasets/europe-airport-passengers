"""Download Eurostat's yearly passengers by airport (avia_paoa) and airport names and places from OurAirports.
    python3 scripts/fetch.py        (standard library only)

Writes archive/avia_paoa.json (JSON-stat), archive/airport-names.csv (only the airports Eurostat lists) and archive/sources.json.
"""
import csv, datetime, hashlib, io, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
PASSENGERS = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/avia_paoa?format=JSON&lang=en&freq=A&unit=PAS"
              "&tra_meas=PAS_CRD&tra_cov=TOTAL&schedule=TOTAL&sinceTimePeriod=2003")
NAMES = "https://davidmegginson.github.io/ourairports-data/airports.csv"
# Eurostat doesn't allow commercial reuse of figures for countries outside the EU, EFTA and the candidates.
LEFT_OUT = ("UK_", "XK_")


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=240) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


d = json.loads(get(PASSENGERS))
if d["id"] != ["freq", "unit", "tra_meas", "rep_airp", "schedule", "tra_cov", "time"] or [d["size"][i] for i in (0, 1, 2, 4, 5)] != [1] * 5:
    raise SystemExit("fetch: Eurostat's table has changed shape")
airports, times = (sorted(d["dimension"][k]["category"]["index"], key=d["dimension"][k]["category"]["index"].get) for k in ("rep_airp", "time"))
rows = {}
for i, v in d["value"].items():
    a, t = divmod(int(i), len(times))
    if not airports[a].startswith(LEFT_OUT):
        rows.setdefault(airports[a], {})[times[t]] = [v, d.get("status", {}).get(i, "")]
if len(rows) < 500:
    raise SystemExit(f"fetch: only {len(rows)} airports")
label = d["dimension"]["rep_airp"]["category"]["label"]
passengers = "{\n" + ",\n".join(f"{json.dumps(a)}: " + json.dumps({"label": label[a], "years": rows[a]}, ensure_ascii=False) for a in sorted(rows)) + "\n}\n"

icao, names = {a[3:] for a in rows}, {}
KEEP = ["name", "municipality", "iata_code", "latitude_deg", "longitude_deg"]
for r in csv.DictReader(io.StringIO(get(NAMES).decode("utf-8"))):
    for rank, c in enumerate((r["icao_code"], r["ident"], r["gps_code"])):
        if c in icao and (c not in names or rank < names[c][0]):
            names[c] = (rank, [r[k] for k in KEEP])
buf = io.StringIO()
w = csv.writer(buf, lineterminator="\n")
w.writerow(["icao", *KEEP])
w.writerows([c, *names[c][1]] for c in sorted(names))

ARCHIVE.mkdir(exist_ok=True)
files = {"avia_paoa.json": (PASSENGERS, passengers), "airport-names.csv": (NAMES, buf.getvalue())}
for n, (_, text) in files.items():
    (ARCHIVE / n).write_text(text)
(ARCHIVE / "sources.json").write_text(json.dumps({"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "updatedByEurostat": d["updated"], "files": [
    {"name": n, "url": u, "bytes": len(t.encode()), "sha256": hashlib.sha256(t.encode()).hexdigest()} for n, (u, t) in files.items()]}, indent=2) + "\n")
print(len(rows), "airports,", len(names), "with a name from OurAirports, updated", d["updated"])
