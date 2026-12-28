import unittest
import yaml
from cykle import report
from scal import merge
from test_cykle import event


class Postoj(unittest.TestCase):
    def test_limit_and_gap(self):
        log = event('00:00', 'flame', 0)
        for minute in ('00', '01', '05'):
            log += event(minute + ':01', 'status', '"heating"')
            log += event(minute + ':10', 'flame', 1)
            log += event(minute + ':20', 'flame', 0)
        rows = list(report(log.splitlines(True), 45))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][-2:], [50, 5])

    def test_cwu(self):
        log = event('00:00', 'flame', 0)
        for minute, status in [('00', '"heating"'), ('01', '"hotwater"')]:
            log += event(minute + ':01', 'status', status)
            log += event(minute + ':10', 'flame', 1)
            log += event(minute + ':20', 'flame', 0)
        self.assertEqual(list(report(log.splitlines(True), 1200))[1][-2:], [50, None])

    def test_merge(self):
        original = '# Satuy\nsensors:\n  - name: a\n    mqtt_topic: t\nother: 3\n'
        profile = {'sensors': [dict(name=n, mqtt_topic=t) for n, t in
                               [('a', 'other'), ('b', 't'), ('c', 'new')]]}
        result, skipped = merge(original, profile)
        self.assertEqual(skipped, ['a', 'b'])
        self.assertTrue(result.startswith('# Satuy'))
        self.assertEqual(len(yaml.safe_load(result)['sensors']), 2)
        self.assertEqual(merge(result, profile)[0], result)
