# Airport Operations Control Centre (AOCC) | Delhi T3

**Devang Suman** · Power BI, DAX, Power Query and Python

Does the busiest departure hour also account for the most delay? I looked at 1,000 simulated departures from Delhi Terminal 3 between 1 October and 30 December 2024. The sample covers 12 airlines, 14 destinations and 50 gates.

[Download the Power BI report](AOCC_Dashboard.pbix?raw=true) · [Data dictionary](docs/data_dictionary.md) · [DAX measures and Power Query](AOCC.SemanticModel/definition/tables/flights.tmdl)

## Departure overview

The 17:00 hour was the busiest, with **50 departures** across the sample. The most delay minutes came from flights scheduled during the 05:00 and 07:00 hours, with **1,140 minutes each**.

![Departures, punctuality, seat load and airline performance](screenshots/01_Departure_Overview.png)

## Delay analysis

The reason that came up most often was air traffic control, with 70 delayed flights. Technical issues cost more time, totalling 3,510 minutes across 66 flights.

Of the 307 delayed flights, **122 were at least an hour late**. Those flights accounted for **64.6% of all delay minutes**. For a morning operations review, I would start with the longest delays in the 05:00 and 07:00 hours and check inbound arrival times and turnaround logs to see where time was lost.

![Delay counts and minutes by reason and duration](screenshots/02_Delay_Analysis.png)

## Gate activity

**B45** handled the most departures (31). **B41** had the most delay minutes (720 across 19 departures). The schedule tells us how many departures each gate handled. Measuring gate occupancy would also require arrival and release times.

![Gate departure volumes and total delay minutes](screenshots/03_Gate_Activity.png)

## How I checked the numbers

- Four flight numbers appeared twice. Pairing each number with its scheduled departure time gave 1,000 unique departures.
- I counted flights leaving less than 15 minutes after schedule as on time. The on-time rate was **69.3%**. Average delay was **15.66 minutes** across all departures, including those with zero delay.
- I kept 53 flights with passenger counts above capacity in the punctuality analysis and excluded them from seat load. The remaining 947 flights carried 203,911 passengers across 238,113 seats, giving a weighted seat load of **85.6%**.

## Open the project

Open [AOCC_Dashboard.pbix](AOCC_Dashboard.pbix) in Power BI Desktop. Select a month, airline or destination to explore a smaller group of flights.

To edit the source, download the full repository, extract it, open [AOCC.pbip](AOCC.pbip) and select **Home → Refresh**. Power Query loads a snapshot of [flights.csv](data/flights.csv). The four other CSVs are separate samples used for data quality checks.

Run [check_totals.dax](check_totals.dax) in DAX query view or run `python scripts/check_data.py` from the project folder with Python 3.10 or later to reproduce the totals. The [preparation script](scripts/prepare_data.py) documents how I cleaned the original exports.

This is a portfolio exercise with simulated data. The figures describe the sample only.
