# Data dictionary

## Departure records

[flights.csv](../data/flights.csv) has one row per scheduled departure. All flights depart from DEL, Terminal 3. Times are recorded as supplied, without a time-zone conversion. The schedule covers 91 dates, with 12 airlines, 14 destinations and 50 gates.

| Column | Meaning |
| --- | --- |
| Flight_id | Flight number plus scheduled date and time, including seconds. Unique across the sample. |
| Flight_Number | Airline code and flight number. There are 996 distinct numbers. |
| Airline | Carrier name from the schedule. |
| Origin, Destination | Three-letter airport codes. |
| Terminal, Gate | Terminal and assigned departure gate. |
| Scheduled_Departure, Actual_Departure | Date and time in YYYY-MM-DD HH:MM:SS format. |
| Month, Departure_Hour | Schedule month in YYYY-MM format and hour from 0 to 23. |
| Route_Type | Domestic or international, based on the international flag. |
| Capacity, Passenger_Count | Seats and reported passenger count for the flight. |
| Capacity_Check | Valid when seats are positive and passenger count falls between zero and capacity. Review otherwise. |
| Departure_Delay | Minutes from scheduled to actual departure. Checked against both timestamps. |
| Punctuality | On time below 15 minutes. Delayed at 15 minutes or more. |
| Delay_Reason | Air traffic control, technical, turnaround, crew or weather. Empty on on-time flights. |

The raw schedule assigned reason codes to on-time departures as well. Counting those codes would have attributed 693 extra flights to delay causes. Only delays of 0, 30, 60 and 150 minutes occur in the sample.

## Report calculations

| Metric | Calculation | Full sample |
| --- | --- | ---: |
| On-time rate | On-time departures divided by departures | 693 / 1,000 = 69.3% |
| Delay per departure | All delay minutes divided by all departures | 15.66 min |
| Minutes per delay | Delay minutes on delayed flights divided by delayed flights | 51.01 min |
| Long-delay share | Delay minutes on flights at least 60 minutes late divided by all delay minutes | 10,110 / 15,660 = 64.6% |
| Seat load | Passenger total divided by seat total on the same 947 valid rows | 85.6% |
| Departures per active gate | Departures divided by distinct gates in the selection | 20.0 |

Hourly volume sums the same scheduled hour across the selected dates. The 17:00 total of 50 covers the entire period. Gate activity counts scheduled departures. Gate occupancy would require time intervals for each stand or gate.

## Separate samples

I kept these extracts separate because they cannot reliably identify a dated departure or a common passenger. Repeated rows can occur after removing identifiers. Each row still represents one original observation.

| File | Rows | Public fields and limitations |
| --- | ---: | --- |
| [passengers.csv](../data/passengers.csv) | 2,500 | Flight number, travel class and number match. This sample is incomplete for passenger totals. |
| [baggage.csv](../data/baggage.csv) | 2,800 | Flight number, weight as supplied, belt, status, number match and reversed-time flag. The third raw field holds the flight number and the fifth holds weight. In 1,380 rows, loading precedes check-in. |
| [gate_events.csv](../data/gate_events.csv) | 1,200 | Flight number, gate, event type and number match. Every event is a boarding start at B12, so the schedule provides the gate breakdown. |
| [security_screening.csv](../data/security_screening.csv) | 2,500 | Lane, result and reversed-time flag. In 1,245 rows, scan end precedes scan start. |

`Number_Match` compares a flight number with the schedule. Single means one candidate departure and Repeated means multiple candidates. Missing means no candidate. Even a single candidate lacks independent date confirmation. The `Reversed_Times` flag equals 1 when the second timestamp precedes the first.

The screening and baggage passenger IDs had no matches in the passenger sample. Personal identifiers, contact details and staff identifiers were removed before export. No journey times, clearance times or first-bag and last-bag metrics are inferred.

## Reproduction

Run `python scripts/check_data.py` to check the published files. If the original paired extracts are available locally, `python scripts/prepare_data.py PATH_TO_PRIVATE_EXPORTS` rebuilds the public CSVs. The script reads the two flight exports, the numbered baggage file and the named passenger, gate and screening files.

The Power BI model includes a snapshot of the cleaned flight data in Power Query. Refresh loads that snapshot. Editing the separate CSV has no effect on this import.
