"""Offline invariants for the single-engine Mk 610 chain."""
import json
from pathlib import Path
import unittest

import engine_visual_mk610 as visual

ROOT=Path(__file__).resolve().parents[2]


class SingleEngineMk610Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec=json.loads((ROOT/'parameters'/'engine_visual_mk610.json').read_text(encoding='utf8'))

    def test_single_nozzle_has_one_engine_not_dual_engine_body_count(self):
        self.assertEqual(visual.single_type28_solid_count(False),47)
        self.assertEqual(visual.single_type28_solid_count(True),48)
        self.assertEqual(self.spec['type28_nozzle']['proposal']['engine_center_spacing_mm'],1330)

    def test_complete_chain_has_forward_axial_stations(self):
        proposal=self.spec['type28_nozzle']['proposal']
        self.assertEqual(proposal['legacy_axial_start_mm'],45100)
        self.assertEqual(proposal['module_length_mm']-proposal['bucket_hinge_x'],1050)
        self.assertEqual(proposal['bucket_arc_span_degrees'],135)
        self.assertLess(2*proposal['bucket_arc_span_degrees'],360)
        self.assertEqual(self.spec['core']['display_length_mm'],5900)
        self.assertEqual(self.spec['expected_solids'],133)


if __name__=='__main__':unittest.main()
