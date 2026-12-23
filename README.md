Málaga's airport handled 27 million passengers in 2025, more than a third up on 2019. Helsinki's handled 17 million, almost a quarter fewer. This dataset gives the number of passengers at about 400 airports in 35 European countries, each year since 2003. Six of them are in French overseas regions, such as Réunion and Guadeloupe. Airports in the United Kingdom, such as London Heathrow, are not in it.

Updated annually, in stages, as countries report to Eurostat. The latest figures are for 2025.

## What stands out

- **Many southern and Polish airports have grown fast since the pandemic.** Of the 30 busiest airports that can be compared with 2019, Málaga is up 36%, Alicante 33% and Athens 32%. Porto and Warsaw Chopin are up 28%. Kraków, just outside the 30, is up 58%.
- **Germany's big airports are still smaller.** Frankfurt is down 10%, Munich 9% and Düsseldorf 18%. Berlin's airports together went from 36 million passengers to 26 million, down 27%. Berlin has had only one since late 2020.
- **Istanbul is the busiest airport here,** with 85 million passengers in 2025. Next come Paris Charles de Gaulle with 72 million, Amsterdam with 69 million and Madrid with 68 million.
- **Paris Charles de Gaulle hasn't got back to 2019,** when it had 76 million. Madrid passed its 2019 figure in 2023.

## Data

- `data/airports.csv`: the airports with a figure for 2025, ranked, with 2019 beside it, codes and location. Start here.
- `data/passengers.csv`: passengers by airport and year since 2003.

A passenger is counted at each airport where they get on or off, so someone who flies from Madrid to Paris counts once at each. People changing planes count when they arrive and again when they leave.

## Caveats

- **Don't add airports up to get a country's passengers.** Each domestic trip is counted at both ends.
- **United Kingdom airports are left out.** Eurostat's figures for them stop in 2019, and it doesn't allow commercial reuse of figures for countries outside the EU, its candidates and the European Free Trade Association. London Heathrow had 81 million passengers in 2019, more than any airport here that year. Kosovo's airport, Pristina, is left out for the same reason.
- **Türkiye starts in 2023,** so its airports can't be compared with 2019 here. Bosnia and Herzegovina has figures for 2021 to 2024 only. Some other countries start after 2003, such as Poland in 2004, Bulgaria in 2007 and Serbia in 2016.
- **Some years are missing.** An airport with under 15,000 passengers a year (or the same in freight) doesn't have to report. A few larger ones have gaps too: Svalbard and Hammerfest in 2009 to 2014, Caen in 2010 to 2018, and several in Romania before 2018. A gap doesn't mean the airport was closed.
- **Berlin Brandenburg has no change since 2019.** Its code belonged to the smaller Schönefeld airport until October 2020, and it has also replaced Tegel, so the two years don't compare. In `passengers.csv` its figures before 2020 are Schönefeld's.
- **2019 was an odd year for some airports.** Milan Malpensa took flights from Linate, which was closed for three months, and Paris Orly had a runway shut for part of the year.
- **Some figures are estimates.** `less_reliable` is `yes` where Eurostat marks a figure as having low reliability. Its notes also call Greek figures since November 2023 estimated.
- **We start in 2003,** when EU rules made countries report in the same way. Eurostat has some figures from 1993.
- **We tidied some airports.** Basel-Mulhouse is one airport reported by both France and Switzerland, so we added the two. We joined old and new codes for Karlsruhe, Madeira, Santa Maria and Östersund, and left out Eurostat's groups of airports and its "unknown airport" lines.

The data doesn't show why airports grow or shrink.

## Source and licence

Passengers: Eurostat, [air passenger transport by main airports](https://ec.europa.eu/eurostat/databrowser/view/avia_paoa/default/table?lang=en) (table avia_paoa, passengers carried), updated 3 December 2026 and retrieved 23 December 2026. The definitions are in Eurostat's [reference metadata](https://ec.europa.eu/eurostat/cache/metadata/en/avia_pa_esms.htm). Airport names, codes and locations: [OurAirports](https://ourairports.com/data/), public domain.

Licence: free to reuse with credit. [Eurostat's notice](https://ec.europa.eu/eurostat/help/copyright-notice) says: "Reuse of statistical data, metadata, publications, and other dissemination tools published on this website for commercial or non-commercial purposes is authorised provided the source is acknowledged." The changes since 2019 and the merged airports are DataHub's, and Eurostat is not responsible for them or for this version. DataHub's own work is offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

See also [US airport security checkpoint numbers](https://datahub.io/core/us-airport-checkpoint-numbers).

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/europe-airport-passengers/blob/main/.github/workflows/update.yml) downloads the table on the 18th of February, May, August and November. The build stops if the table's shape changes, airports go missing or a new group of airports appears. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
