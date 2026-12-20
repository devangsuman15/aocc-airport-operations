"""Prepare the five public CSVs from the paired October–December extracts."""
import csv
from collections import Counter
from datetime import datetime
from pathlib import Path
import sys

DATA = Path(__file__).resolve().parents[1] / 'data'
REASONS = {'ATC': 'Air traffic control', 'WX': 'Weather', 'CREW': 'Crew',
           'TURNAROUND': 'Turnaround', 'TECH': 'Technical'}


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def save(name, rows):
    DATA.mkdir(exist_ok=True)
    with (DATA / f'{name}.csv').open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def prepare_flights(folder):
    # The numbered export preserves seconds. The named export rounds to minutes.
    original = read(folder / 'flights(4).csv')
    named = read(folder / 'flights(5).csv')
    flights, seen = [], set()
    for row, labels in zip(original, named, strict=True):
        scheduled = datetime.fromisoformat(row['5'])
        actual = datetime.fromisoformat(row['6'])
        key = row['0'] + ' ' + scheduled.isoformat(timespec='seconds')
        if key in seen:
            raise ValueError(f'Duplicate departure {key}')
        seen.add(key)
        if (labels['Flight_Number'] != row['0']
                or labels['Scheduled_Departure'] != scheduled.strftime('%d-%m-%Y %H:%M')
                or labels['Actual_Departure'] != actual.strftime('%d-%m-%Y %H:%M')
                or labels['Passenger_Count'] != row['12']
                or labels['Gate'] != row['17']):
            raise ValueError(f'Flight exports disagree for {key}')
        delay = int(row['14'])
        if (actual - scheduled).total_seconds() != delay * 60:
            raise ValueError(f'Delay disagrees with timestamps for {key}')
        seats, pax = int(row['11']), int(row['12'])
        flights.append(dict(
            Flight_id=key, Flight_Number=row['0'], Airline=row['1'], Origin=row['3'],
            Destination=row['4'], Terminal=row['16'], Gate=row['17'],
            Scheduled_Departure=scheduled.isoformat(sep=' '),
            Actual_Departure=actual.isoformat(sep=' '), Month=scheduled.strftime('%Y-%m'),
            Departure_Hour=scheduled.hour, Route_Type='International' if row['18'].lower()=='true' else 'Domestic',
            Capacity=seats, Passenger_Count=pax,
            Capacity_Check='Valid' if 0 <= pax <= seats and seats > 0 else 'Review',
            Departure_Delay=delay, Punctuality='On time' if delay < 15 else 'Delayed',
            Delay_Reason=REASONS[row['15']] if delay >= 15 else '',
        ))
    return sorted(flights, key=lambda d: d['Scheduled_Departure'])


def prepare_samples(folder, flights):
    # These independent samples lack a dated flight key. Keep them out of flight totals.
    pax = read(folder / 'passengers(5).csv')
    bags = read(folder / 'baggage(4).csv')
    scans = read(folder / 'security_screening(5).csv')
    gates = read(folder / 'gate_events(5).csv')
    numbers = Counter(f['Flight_Number'] for f in flights)
    passengers = {p['Passenger_ID'] for p in pax}

    def match(number):
        return {0: 'Missing', 1: 'Single'}.get(numbers[number], 'Repeated')

    def bag_time(value):
        return datetime.strptime(value, '%d-%m-%Y %H:%M')

    # There is no separate tag in these rows. Position 2 holds a flight number.
    if any(b['2'] not in numbers or b['5'] != '55x40x23' for b in bags):
        raise ValueError('Check the baggage column positions before exporting')
    save('baggage', [dict(Flight_Number=b['2'], Weight=round(float(b['4']), 2),
                          Belt=b['7'], Status=b['11'], Number_Match=match(b['2']),
                          Reversed_Times=int(bag_time(b['9']) < bag_time(b['8']))) for b in bags])
    save('gate_events', [dict(Flight_Number=g['Flight_Number'], Gate=g['Gate'],
                              Event_Type=g['Event_Type'], Number_Match=match(g['Flight_Number'])) for g in gates])
    save('passengers', [dict(Flight_Number=p['Flight_Number'], Travel_Class=p['Travel_Class'],
                            Number_Match=match(p['Flight_Number'])) for p in pax])
    save('security_screening', [dict(Lane_Number=s['Lane_Number'], Result=s['Result'],
                                     Reversed_Times=int(datetime.fromisoformat(s['Scan_End_Time']) <
                                                        datetime.fromisoformat(s['Scan_Start_Time']))) for s in scans])
    print('Baggage passenger IDs in passenger sample:', sum(b['1'] in passengers for b in bags))
    print('Screening passenger IDs in passenger sample:', sum(s['Passenger_ID'] in passengers for s in scans))


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('Usage: python scripts/prepare_data.py PATH_TO_PRIVATE_EXPORTS')
    source = Path(sys.argv[1])
    rows = prepare_flights(source)
    save('flights', rows)
    prepare_samples(source, rows)
    print(f'Wrote {len(rows):,} departures and four separate sample files.')
