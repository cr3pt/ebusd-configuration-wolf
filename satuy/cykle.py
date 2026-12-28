"""Analiza offline mqtt.log z tools/ebusd_collect.sh w Satuy."""
import csv
from datetime import datetime
import json
import re
import sys
from zoneinfo import ZoneInfo


def messages(lines):
    block = []
    for line in lines:
        if re.match(r'^\d{4}-\d\d-\d\dT', line):
            if block:
                yield ''.join(block)
            block = []
        block.append(line)
    if block:
        yield ''.join(block)


def cycles(lines):
    flame = start = demand = last = None
    modes = set()
    for block in messages(lines):
        try:
            stamp, topic, text = block.split(None, 2)
            if topic not in ('ebusd/fha/FHA_status_a', 'ebusd/kaskada/Demand_f1_10'):
                continue
            t = datetime.strptime(stamp, '%Y-%m-%dT%H:%M:%S%z')
            data = json.loads(text)
            if topic.endswith('Demand_f1_10'):
                demand = (t, data['status']['value'])
                continue
            value = data['flame']['value']
        except (ValueError, KeyError, TypeError):
            continue
        if value not in (0, 1):
            continue
        if last and not 0 <= (t - last).total_seconds() <= 90:
            flame = start = None
        last = t
        if value and flame == 0:
            start = t
            modes.clear()
        if value and start and demand and 0 <= (t - demand[0]).total_seconds() <= 100:
            if demand[1] in ('heating', 'hotwater'):
                modes.add(demand[1])
        if not value and start:
            mode = 'CO' if modes == {'heating'} else 'CWU' if modes == {'hotwater'} else 'Niepewny'
            yield start, t, mode
            start = None
        flame = value


if __name__ == '__main__':
    zone = ZoneInfo('Europe/Warsaw')
    out = csv.writer(sys.stdout, delimiter=';')
    out.writerow(['Start PL', 'Koniec PL', 'Czas płomienia (s)', 'Tryb'])
    with open(sys.argv[1], encoding='utf-8', errors='replace') as source:
        for a, b, mode in cycles(source):
            out.writerow([a.astimezone(zone), b.astimezone(zone), int((b-a).total_seconds()), mode])
