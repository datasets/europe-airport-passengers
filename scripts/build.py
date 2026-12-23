"""Build data/ from archive/: passengers by airport and year, and a list of airports with 2019 and the newest year side by side.
    python3 scripts/build.py        (standard library only)
"""
import csv, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
COUNTRY = dict(BE="Belgium", BG="Bulgaria", CZ="Czechia", DK="Denmark", DE="Germany", EE="Estonia", IE="Ireland", EL="Greece", ES="Spain", FR="France",
               HR="Croatia", IT="Italy", CY="Cyprus", LV="Latvia", LT="Lithuania", LU="Luxembourg", HU="Hungary", MT="Malta", NL="Netherlands", AT="Austria",
               PL="Poland", PT="Portugal", RO="Romania", SI="Slovenia", SK="Slovakia", FI="Finland", SE="Sweden", IS="Iceland", NO="Norway", CH="Switzerland",
               LI="Liechtenstein", BA="Bosnia and Herzegovina", ME="Montenegro", MK="North Macedonia", RS="Serbia", TR="Türkiye", AL="Albania", UA="Ukraine",
               MD="Moldova", GE="Georgia")
# Old and new codes for the same airport.
SAME = {"DE_EDTK": "DE_EDSB", "PT_LPFU": "PT_LPMA", "PT_LPPO": "PT_LPAZ", "SE_ESPC": "SE_ESNZ"}
# Groups of airports and catch-all codes, which would count passengers twice or name no airport. DE_EDOR is a gliding field listed with
# 30,000 to 50,000 passengers a year in 2003 to 2005, so its code must be wrong.
DROP = {"FR_LF90", "FR_LF96", "DE_EDOR"}
CLOSED = {"DE_EDDT": ("Berlin Tegel Airport", "Berlin", "TXL"), "DE_EDDI": ("Berlin Tempelhof Airport", "Berlin", "THF"),
          "NO_ENNK": ("Narvik Airport, Framnes", "Narvik", "NVK"), "FR_LFSR": ("Reims – Champagne Airport", "Reims", "RHE"),
          "FR_LFBV": ("Brive–La Roche Airport", "Brive-la-Gaillarde", "BVE")}
BEFORE = 2019
# What people call the busiest airports. Others get OurAirports' name without "International" and "Airport".
SHORT = dict(LTFM="Istanbul", LTFJ="Istanbul Sabiha Gökçen", LFPG="Paris Charles de Gaulle", LFPO="Paris Orly", EHAM="Amsterdam", LEMD="Madrid", EDDF="Frankfurt",
             LEBL="Barcelona", LIRF="Rome Fiumicino", EDDM="Munich", LTAI="Antalya", EIDW="Dublin", LPPT="Lisbon", LEPA="Palma de Mallorca", LGAV="Athens",
             LSZH="Zurich", LOWW="Vienna", EKCH="Copenhagen", LIMC="Milan Malpensa", ENGM="Oslo", LEMG="Málaga", EDDB="Berlin Brandenburg", ESSA="Stockholm Arlanda",
             EPWA="Warsaw Chopin", EBBR="Brussels", EDDL="Düsseldorf", LEAL="Alicante", LHBP="Budapest", LSGG="Geneva", LKPR="Prague", EFHK="Helsinki",
             LROP="Bucharest", LIME="Milan Bergamo", LPPR="Porto", GCLP="Gran Canaria", LFMN="Nice", EDDH="Hamburg", LTAC="Ankara", GCTS="Tenerife South",
             LIRN="Naples", EPKK="Kraków", LTBJ="Izmir", LICC="Catania", LIPZ="Venice", LEVC="Valencia", EBCI="Charleroi", LIPE="Bologna", LFML="Marseille",
             LIML="Milan Linate", LFLL="Lyon", LPFR="Faro", LMML="Malta", EDDK="Cologne Bonn", LGIR="Heraklion", LCLK="Larnaca", LEZL="Seville",
             LFSB="Basel-Mulhouse", EDDS="Stuttgart", LICJ="Palermo", LEIB="Ibiza", LYBE="Belgrade", GCRR="Lanzarote", LBSF="Sofia", BIKF="Reykjavík Keflavík",
             LIBD="Bari", LFBO="Toulouse", LFOB="Paris Beauvais", LPMA="Madeira", EPKT="Katowice", EPGD="Gdańsk", GCXO="Tenerife North", LGTS="Thessaloniki", LFBD="Bordeaux",
             LFRS="Nantes", ESGG="Gothenburg", EPWR="Wrocław", LDZA="Zagreb", LIRA="Rome Ciampino", EPPO="Poznań", LGKR="Corfu", LDSP="Split", LIPX="Verona",
             EETN="Tallinn", LRCL="Cluj", LTFE="Bodrum", LIEE="Cagliari", LIEO="Olbia", ELLX="Luxembourg", EDDV="Hanover", EPMO="Warsaw Modlin", LEGR="Granada", LZIB="Bratislava", LPPD="Ponta Delgada",
             LICT="Trapani", FMEE="Réunion", TFFR="Guadeloupe", TFFF="Martinique", SOCA="Cayenne", FMCZ="Mayotte", TFFJ="Saint Barthélemy", LIBP="Pescara",
             LEXJ="Santander", LIPY="Ancona", LKMT="Ostrava", LIPR="Rimini", EPBY="Bydgoszcz", EPSC="Szczecin", EPLL="Łódź", LIRZ="Perugia", LGPZ="Preveza",
             LTAZ="Nevşehir", LTCI="Van", LRSV="Suceava", LRBC="Bacău", LEST="Santiago de Compostela", LICA="Lamezia Terme", LTAJ="Gaziantep", LTAU="Kayseri",
             LDDU="Dubrovnik", LJLJ="Ljubljana", LIMJ="Genoa", LRTR="Timișoara", LYNI="Niš", LWOH="Ohrid", EDLV="Weeze", LGMK="Mykonos", LGPA="Paros",
             LGSK="Skiathos", LGHI="Chios", LGKV="Kavala", LGAL="Alexandroupoli", LIBC="Crotone", LPVZ="Viseu", LEMI="Murcia", LTCV="Şırnak", LTAR="Sivas",
             LFKJ="Ajaccio", LFKB="Bastia", LFKC="Calvi", LFKF="Figari", LIEA="Alghero", LFMT="Montpellier", LEGE="Girona", LTFH="Samsun", LTFD="Balıkesir",
             LRBS="Bucharest Băneasa", LELC="Murcia San Javier", LTAF="Adana", LTDB="Çukurova (Adana and Mersin)", LTAY="Denizli Çardak", ENRY="Moss Rygge", ESGP="Gothenburg Säve", ESSB="Stockholm Bromma", EDDT="Berlin Tegel", EDDI="Berlin Tempelhof")


def stop(msg):
    raise SystemExit("build: " + msg)


names = {r["icao"]: r for r in csv.DictReader(open(ROOT / "archive" / "airport-names.csv"))}
total, unsure, labels = {}, set(), {}
for code, a in json.load(open(ROOT / "archive" / "avia_paoa.json")).items():
    if code[:2] not in COUNTRY:
        stop(f"unknown country in {code}")
    if code in DROP or code.endswith("OTH") or re.search(r"\d\d$", code) and "nknown" in a["label"]:
        continue
    if "system" in a["label"].lower():
        stop(f"{code} looks like a group of airports")
    code = SAME.get(code, code)
    if code == "CH_LFSB":  # Basel-Mulhouse: France and Switzerland each report their own side; the airport is on French soil
        code = "FR_LFSB"
    labels.setdefault(code, a["label"])
    for y, (v, flag) in a["years"].items():
        if (code, a["label"][:8], y) == ("DE_EDSB", "SINSHEIM", "2003"):  # a part-year figure under the wrong code
            continue
        if v < 0 or v > 2e8:
            stop(f"{code} {y}: {v}")
        if v:
            total[code, int(y)] = total.get((code, int(y)), 0) + int(v)
            if "u" in flag:
                unsure.add((code, int(y)))
years = sorted({y for _, y in total})
last = years[-1]
if years != list(range(2003, last + 1)) or sum(y == last for _, y in total) < 300:
    stop(f"years {years[0]} to {last}, {sum(y == last for _, y in total)} airports in the last")


def info(code):
    icao = code[3:]
    if code in CLOSED:
        return [*CLOSED[code], icao, "", ""]
    r = names.get(icao)
    if r is None:
        if max(v for (c, _), v in total.items() if c == code) > 100000:
            stop(f"no name for {code} {labels[code]}")
        return [re.sub(r"\s*airport$", "", labels[code]).title() + " Airport", "", "", icao, "", ""]
    return [r["name"], r["municipality"], r["iata_code"], icao, f"{float(r['latitude_deg']):.4f}", f"{float(r['longitude_deg']):.4f}"]


def short(code, name):
    return SHORT.get(code[3:]) or re.sub(r"\s+(International )?Airport\b.*$|\s+International$", "", name, flags=re.I).strip(' "')


def country(code):
    return "France and Switzerland" if code == "FR_LFSB" else COUNTRY[code[:2]]


def write(file, head, out):
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / file, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(out)
    print(file, len(out))


codes = sorted({c for c, _ in total}, key=lambda c: (country(c), c))
write("passengers.csv", ["airport", "full_name", "country", "iata", "icao", "year", "passengers", "less_reliable"],
      [[short(c, info(c)[0]), info(c)[0], country(c), *info(c)[2:4], y, total[c, y], "yes" if (c, y) in unsure else "no"] for c in codes for y in years if (c, y) in total])
out = []
for c in sorted(codes, key=lambda c: -total.get((c, last), 0)):
    if (c, last) in total:
        a, b = total.get((c, BEFORE)), total[c, last]
        if c == "DE_EDDB":  # Schönefeld until October 2020, then the new airport that also replaced Tegel
            a = None
        n = info(c)
        out.append([len(out) + 1, short(c, n[0]), n[0], n[1], country(c), *n[2:], a or "", last, b, f"{100 * (b / a - 1):.1f}" if a else ""])
write("airports.csv", ["rank", "airport", "full_name", "place", "country", "iata", "icao", "latitude", "longitude", "passengers_2019", "latest_year", "passengers_latest", "change_percent"], out)
