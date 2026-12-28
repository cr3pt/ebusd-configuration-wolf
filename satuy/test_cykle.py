import unittest
from cykle import cycles


def event(stamp, field, value):
    topic = 'fha/FHA_status_a' if field == 'flame' else 'kaskada/Demand_f1_10'
    return f'2026-12-28T01:{stamp}+0000 ebusd/{topic} {{\n"{field}": {{"value": {value}}}}}\n'


class Cycles(unittest.TestCase):
    def test_delayed_demand(self):
        for status, expected in [('heating', 'CO'), ('hotwater', 'CWU')]:
            log = event('00:00', 'flame', 0) + event('00:10', 'flame', 1)
            log += event('00:12', 'status', f'"{status}"') + event('00:20', 'flame', 1)
            log += event('00:30', 'flame', 0)
            a, b, mode = next(cycles(log.splitlines(True)))
            self.assertEqual(((b-a).seconds, mode), (20, expected))

    def test_gap(self):
        log = event('00:00', 'flame', 0) + event('00:10', 'flame', 1)
        self.assertFalse(list(cycles((log + event('02:00', 'flame', 0)).splitlines(True))))


if __name__ == '__main__':
    unittest.main()
