"""Offline checks for Mk 610 public topology and proposed local NX geometry."""
import json
import math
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

    def test_swept_blade_outline_keeps_proposed_radial_limits(self):
        row=self.spec['compressor_rotors'][0]
        points=engine.swept_blade_sector_outline_yz(row['x'],0.,0.,70.,
                                                     row['root_radius'],row['tip_radius'],
                                                     row['teeth'],230.,490.,sweep_degrees=5.)
        self.assertTrue(all(point[0]==row['x'] for point in points))
        radii=[(y*y+z*z)**.5 for _,y,z in points]
        self.assertLessEqual(max(radii),row['tip_radius']+1e-9)
        self.assertGreaterEqual(min(radii),70.-1e-9)

    def test_rotor_sector_shares_case_opening_and_keeps_spool_hub(self):
        row=self.spec['compressor_rotors'][0]
        spool=next(item for item in self.spec['spools'] if item['section']==row['section'])
        start,end=self.spec['core']['case_open_arc_degrees']
        points=engine.gear_sector_outline_yz(row['x'],0.,0.,spool['outer_radius'],
                                             row['root_radius'],row['tip_radius'],row['teeth'],start,end)
        self.assertGreater(len(points),row['teeth'])
        self.assertTrue(all(point[0]==row['x'] for point in points))
        radii=[(y*y+z*z)**.5 for _,y,z in points]
        self.assertAlmostEqual(min(radii),spool['outer_radius'],places=8)
        self.assertLessEqual(max(radii),row['tip_radius']+1e-9)
        for _,y,z in points:
            angle=math.degrees(math.atan2(z,y))%360
            if angle<start%360:angle+=360
            self.assertGreaterEqual(angle,start-1e-8)
            self.assertLessEqual(angle,end+1e-8)

    def test_lp_hp_spools_are_nested_and_match_rotor_hubs(self):
        spools={row['section']:row for row in self.spec['spools']}
        self.assertLess(spools['HP']['outer_radius'],spools['LP']['inner_radius'])
        self.assertEqual(len(spools),2)
        self.assertTrue(engine.validate_spec(self.spec))

    def test_support_and_bearing_counts_follow_documented_topology(self):
        facts=self.spec['source_facts'];support=self.spec['support_structures']
        self.assertEqual(support['inlet']['strut_count'],facts['inlet_hollow_struts'])
        self.assertEqual(support['intercase']['strut_count'],facts['intercase_support_struts'])
        self.assertEqual(len(support['bearings']),facts['bearing_count'])
        self.assertEqual(len(support['gearboxes']),2)

    def test_double_liner_and_diffuser_topology_are_present(self):
        combustor=self.spec['combustor'];diffuser=self.spec['diffuser']
        self.assertLess(combustor['inner_liner']['outer_radius'],combustor['outer_liner']['inner_radius'])
        self.assertEqual(diffuser['vane_count'],self.spec['source_facts']['diffuser_hollow_vanes'])
        self.assertEqual(diffuser['inner_cone']['segments'],4)

    def test_turbine_cooling_pattern_counts_match_public_counts(self):
        cooling=self.spec['cooling_detail'];facts=self.spec['source_facts']
        self.assertEqual(cooling['hp_holes_per_representative_blade'],18)
        self.assertEqual(cooling['lp_holes_per_representative_blade'],8)
        self.assertEqual(cooling['hp_stator_segments'],facts['hp_turbine_stator_segments'])
        self.assertEqual(cooling['hp_blades_per_segment'],2)
        self.assertEqual(cooling['hp_cooling_slots_per_representative_blade'],21)
        self.assertEqual(len(engine.radial_slot_outline_yz(0.,0.,0.,200.,310.,7.,2.)),4)

    def test_type28_public_envelope_and_states_are_separated_from_proposals(self):
        nozzle=self.spec['type28_nozzle'];published=nozzle['published'];proposal=nozzle['proposal']
        self.assertEqual(published['ground_bucket_angle_deg'],21)
        self.assertEqual(published['supersonic_bucket_angle_deg'],0)
        self.assertEqual(published['reverse_state'],'buckets closed and exhaust turned forward')
        self.assertEqual(proposal['engine_center_spacing_mm']+2*proposal['exit_support_outer_radius_mm'],
                         published['dual_secondary_width_mm'])
        self.assertEqual(proposal['engine_center_spacing_mm'],1330)
        self.assertEqual(2*proposal['bucket_outer_radius_mm'],published['dual_secondary_height_mm'])
        points=(engine.annular_sector_xz(-775.,1400.,0.,420.,775.,-90.,90.)+
                engine.annular_sector_xz(625.,1400.,0.,420.,775.,90.,270.))
        self.assertEqual(points[0][1],-775.)
        self.assertEqual(min(point[0] for point in points),625.)
        self.assertEqual(max(point[0] for point in points),2175.)

    def test_radial_hollow_vane_profile_is_oriented_about_engine_axis(self):
        points=engine.radial_vane_profile_yz(20.,0.,0.,95.,72.,50.,22.,3.)
        self.assertEqual(len(points),8)
        angle=math.radians(72.)
        radii=[y*math.cos(angle)+z*math.sin(angle) for _,y,z in points]
        self.assertTrue(all(abs(radius-95.)<1e-8 for radius in radii))
        self.assertTrue(all(point[0]>=20. and point[0]<=70. for point in points))

    def test_station_proposals_fit_core_and_display_envelopes(self):
        core=self.spec['core']
        intervals=engine.solid_intervals(self.spec)
        self.assertTrue(all(0<=start<end<=core['display_length_mm']
                            for start,end,_ in intervals))
        self.assertEqual(core['flange_length_mm'],self.spec['source_facts']['core_flange_to_flange_mm'])
        self.assertEqual(engine.solid_count(self.spec),self.spec['expected_solids'])
        self.assertEqual(self.spec['expected_solids'],133)


if __name__=='__main__':unittest.main()
