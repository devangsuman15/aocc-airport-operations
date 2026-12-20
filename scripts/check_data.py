"""Check row counts and reproduce the dashboard totals with Python 3.10+."""
import csv
from collections import Counter
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'


def read(name):
    with (DATA / f'{name}.csv').open(encoding='utf-8', newline='') as file:
        return list(csv.DictReader(file))


def main():
    flights = read('flights')
    assert len(flights) == len({f['Flight_id'] for f in flights}) == 1000
    assert len({f['Flight_Number'] for f in flights}) == 996
    assert len({f['Gate'] for f in flights}) == 50

    hours, minutes_by_hour, reasons, counts = Counter(), Counter(), Counter(), Counter()
    totals = Counter()
    for f in flights:
        scheduled = datetime.fromisoformat(f['Scheduled_Departure'])
        actual = datetime.fromisoformat(f['Actual_Departure'])
        delay = int(f['Departure_Delay'])
        assert (actual - scheduled).total_seconds() == delay * 60
        assert scheduled.hour == int(f['Departure_Hour'])
        assert scheduled.strftime('%Y-%m') == f['Month']
        assert (delay >= 15) == (f['Punctuality'] == 'Delayed') == bool(f['Delay_Reason'])
        hours[scheduled.hour] += 1
        minutes_by_hour[scheduled.hour] += delay
        totals['minutes'] += delay
        if delay >= 15:
            counts[f['Delay_Reason']] += 1
            reasons[f['Delay_Reason']] += delay
        if delay >= 60:
            totals['long'] += 1
            totals['long_minutes'] += delay
        passengers, seats = int(f['Passenger_Count']), int(f['Capacity'])
        valid = 0 <= passengers <= seats and seats > 0
        assert valid == (f['Capacity_Check'] == 'Valid')
        if valid:
            totals.update(valid=1, passengers=passengers, seats=seats)

    assert totals == dict(minutes=15660, long=122, long_minutes=10110,
                          valid=947, passengers=203911, seats=238113)
    assert hours.most_common(1) == [(17, 50)]
    assert sorted(minutes_by_hour.most_common(2)) == [(5, 1140), (7, 1140)]
    assert counts.total() == 307 and reasons.total() == totals['minutes']
    assert counts.most_common(1) == [('Air traffic control', 70)]
    assert reasons.most_common(1) == [('Technical', 3510)]
    assert len(read('passengers')) == 2500 and len(read('gate_events')) == 1200
    for name, size, reversed_times in [('baggage', 2800, 1380), ('security_screening', 2500, 1245)]:
        sample = read(name)
        assert len(sample) == size
        assert sum(int(row['Reversed_Times']) for row in sample) == reversed_times

    print(f"Departures       {len(flights):,}")
    print(f"On time          {1 - counts.total() / len(flights):.1%}")
    print(f"Average delay    {totals['minutes'] / len(flights):.2f} min")
    print(f"Seat load        {totals['passengers'] / totals['seats']:.1%}")
    print(f"60+ min share    {totals['long_minutes'] / totals['minutes']:.1%}")


if __name__ == '__main__':
    main()
