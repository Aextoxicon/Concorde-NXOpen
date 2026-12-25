"""Offline checks for Mk 610 public topology and proposed local NX geometry."""
import json
from pathlib import Path
import unittest

import engine_visual_mk610 as engine

ROOT=Path(__file__).resolve().parents[2]


class Mk610VisualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spec=json.loads((ROOT/'parameters'/'engine_visual_mk610.json').read_text(encoding='utf8'))

    def test_public_topology_is_separate_from_proposed_stator_rows(self):
        self.assertTrue(engine.validate_spec(self.spec))
        self.assertEqual(engine.source_rotor_counts(self.spec),{'LP':7,'HP':7})
        stators={section:sum(row['section']==section for row in self.spec['compressor_stators'])
                 for section in ('LP','HP')}
        self.assertEqual(stators,{'LP':6,'HP':7})
        self.assertIsNone(self.spec['source_facts']['hp_compressor_stator_rows'])

    def test_annular_combustor_has_sixteen_double_outlet_nozzles(self):
        combustor=self.spec['combustor']
        self.assertEqual(combustor['nozzle_count'],16)
        self.assertEqual(combustor['outlets_per_nozzle'],2)
        self.assertEqual(combustor['nozzle_count']*combustor['outlets_per_nozzle'],32)

    def test_turbine_has_one_hp_and_one_lp_rotor_stage(self):
        self.assertEqual([row['section'] for row in self.spec['turbine_rotors']],['HP','LP'])
        self.assertEqual([row['teeth'] for row in self.spec['turbine_rotors']],
                         [self.spec['source_facts']['hp_turbine_rotor_blades'],
                          self.spec['source_facts']['lp_turbine_rotor_blades']])

    def test_yz_outline_is_axial_x_section(self):
        row=self.spec['compressor_rotors'][0]
        points=engine.gear_outline_yz(row['x'],0.,0.,row['root_radius'],row['tip_radius'],row['teeth'])
        self.assertEqual(len(points),row['teeth']*4)
        self.assertTrue(all(point[0]==row['x'] for point in points))
        radii=[(y*y+z*z)**.5 for _,y,z in points]
        self.assertLessEqual(max(radii),row['tip_radius']+1e-9)
        self.assertGreaterEqual(min(radii),row['root_radius']-1e-9)

    def test_station_proposals_fit_core_and_display_envelopes(self):
        core=self.spec['core']
        intervals=engine.solid_intervals(self.spec)
        self.assertTrue(all(0<=start<end<=core['display_length_mm']
                            for start,end,_ in intervals))
        self.assertEqual(core['flange_length_mm'],self.spec['source_facts']['core_flange_to_flange_mm'])
        self.assertEqual(engine.solid_count(self.spec),self.spec['expected_solids'])


if __name__=='__main__':unittest.main()
