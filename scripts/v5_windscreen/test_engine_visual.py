"""Offline checks for proposed engine-cutaway geometry."""
import json
from pathlib import Path
import unittest

import engine_visual as engine


ROOT=Path(__file__).resolve().parents[2]


class EngineVisualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.visual=json.loads((ROOT/'parameters'/'engine_visual.json').read_text(encoding='utf8'))
        cls.aircraft=json.loads((ROOT/'parameters'/'aircraft.json').read_text(encoding='utf8'))

    def test_engine_center_uses_nx_wcs_and_bore_centerline(self):
        x,y=engine.center_from_aircraft(self.aircraft,self.visual)
        self.assertEqual(x,-5665)
        self.assertEqual(y,-1860)

    def test_cutout_contains_core_envelope(self):
        self.assertTrue(engine.cutout_contains_core(self.visual))

    def test_cutout_reaches_outer_nacelle_skin(self):
        mount=self.visual['mount']
        pod=next(row for row in self.aircraft['pods'] if row[0]==42000)
        distance_to_outer_skin=pod[1]-mount['engine_offset_x']
        self.assertGreaterEqual(mount['cutaway_half_width'],distance_to_outer_skin)

    def test_stage_outlines_are_closed_and_bounded(self):
        row=self.visual['compressor_rotors'][0]
        points=engine.gear_outline(0,0,row['root_radius'],row['tip_radius'],row['teeth'],row['z'])
        self.assertEqual(len(points),row['teeth']*4)
        self.assertLessEqual(max((x*x+y*y)**.5 for x,y,_ in points),row['tip_radius']+1e-9)
        self.assertGreaterEqual(min((x*x+y*y)**.5 for x,y,_ in points),row['root_radius']-1e-9)

    def test_stages_fit_inside_core_length(self):
        length=self.visual['core']['length']
        intervals=engine.solid_intervals(self.visual)
        self.assertTrue(all(0<=a<b<=length for a,b,_ in intervals))


if __name__=='__main__':unittest.main()
