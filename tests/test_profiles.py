import copy
import csv
import json
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
import profiles as geo


class FrozenGeometry(unittest.TestCase):
    def setUp(self):
        self.data = geo.load()

    def test_stations(self):
        rows = self.data['stations']
        self.assertEqual((len(rows), rows[0][0], rows[-1][0]), (57, 0, 61660))
        for row in rows:
            points, = geo.fuselage(row)
            self.assertEqual(len({tuple(p) for p in points}), 32)
            self.assertAlmostEqual(max(x for x, y, z in points), row[1])
            self.assertAlmostEqual(min(y for x, y, z in points), row[2])
            self.assertAlmostEqual(max(y for x, y, z in points), row[3])

    def test_wing_and_fin(self):
        self.assertEqual(self.data['wing'][-1][0]*2, 25600)
        for row in self.data['wing']:
            a, b = geo.wing(row, 1)
            self.assertEqual(geo.wing(row, -1), [[[-x,y,z] for x,y,z in curve] for curve in (a,b)])
            self.assertEqual((a[0], a[-1]), (b[-1], b[0]))
        for row in self.data['fin']:
            a, b = geo.fin(row)
            self.assertLess(math.dist(a[-1], b[0]), 1e-8)
            self.assertEqual(a[0], b[-1])

    def test_nozzle_boundaries(self):
        for sign in (-1, 1):
            for side in (-1, 1):
                a, b = geo.tailpipe(sign, side, 45100)
                self.assertEqual(a, geo.half(sign, side, self.data['pods'][-1]))
                self.assertEqual((a[0], a[-1]), (b[-1], b[0]))
                a, b = geo.tailpipe(sign, side, 47550)
                for x, y, z in a+b:
                    self.assertAlmostEqual(((x-sign*(5000+side*665))/554)**2 + ((y+1785)/550)**2, 1.)

    def test_bad_input(self):
        for value in (0, -1, math.nan):
            data = copy.deepcopy(self.data)
            data['stations'][1][0] = value
            with self.assertRaises(ValueError):
                geo.validate(data)

    def test_reference(self):
        baseline = json.loads((ROOT/'tests/baseline.json').read_text())
        self.assertEqual(len(baseline['parts']), 12)
        self.assertEqual(len(set(map(tuple, baseline['contacts']))), 19)
        with (ROOT/'tests/rings.csv').open() as f:
            heights = [round(float(r['z'])) for r in csv.DictReader(f)]
        self.assertEqual(len(heights), 2168)
        self.assertEqual(set(heights), {7800, 15400, 47900})
