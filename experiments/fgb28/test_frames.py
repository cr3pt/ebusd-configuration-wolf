"""Offline regression using the FGB-28 replies captured on the bus."""
import csv
from pathlib import Path
import unittest

from decode import decode


class FgbFrames(unittest.TestCase):
    def test_readings(self):
        frames = {
            '4d7201': ('020000', 0), '117301': ('020000', 0),
            'f62702': ('020000', 0), 'cc2902': ('020000', 0),
            'cc0d00': ('020801', 26.4), 'cc0e00': ('02cc01', 46),
            'cc6f01': ('020000', 0), '316c01': ('020000', 0),
            '662802': ('0296b2', 45718), 'de2a02': ('02761a', 6774),
            'aa2602': ('020b9b', 39691), '280d00': ('020701', 26.3),
            'b80200': ('02ee02', 75),
        }
        values = {}
        with (Path(__file__).resolve().parents[2] / 'fgb28.csv').open() as f:
            for row in csv.reader(f):
                if not row or row[0].startswith('#'):
                    continue
                self.assertEqual(row[0], 'r')
                self.assertEqual(row[5:7], ['08', '5022'])
                self.assertEqual(row[10], 'UIN')
                frame, expected = frames.pop(row[7].lower())
                raw = int.from_bytes(bytes.fromhex(frame)[1:], 'little')
                self.assertEqual(raw / int(row[11] or 1), expected)
                if row[2] in ('tn551', 'tn553', 'hg91', 'hg9x'):
                    values[row[2]] = raw
        self.assertFalse(frames)
        self.assertEqual(decode(values), {'starty': 39691, 'godziny_zasilania': 45718})

    def test_unavailable_history(self):
        self.assertEqual(decode({f'tn{i}': 32768 for i in range(555, 575)}), {})
        self.assertEqual(decode({'hg91': 32768, 'tn551': 0}), {'starty': 32768})


if __name__ == '__main__':
    unittest.main()
