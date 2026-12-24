import unittest
import pane_geometry as s
import surface_candidates as render


class CandidateTests(unittest.TestCase):
    def test_photo_outline_five_edges(self):
        self.assertEqual(len(s.VERTICES),5)
        along=s.KINK_ALONG
        offset=s.KINK_OFFSET
        self.assertTrue(.42<=along[0]<=along[1]<=.44)
        self.assertTrue(.054<=offset[0]<=offset[1]<=.059)

    def test_candidate_families_keep_scale_labelled(self):
        data=render.report()
        self.assertEqual(len(data['candidates']),6)
        self.assertTrue(all(c['status']=='CAD_PROPOSAL' for c in data['candidates']))
        self.assertTrue(all('unresolved' in c['scale_assumption'] for c in data['candidates']))
        self.assertGreater(data['candidates'][2]['radius_x_mm'],0)
        self.assertIsNone(data['candidates'][0]['radius_x_mm'])

    def test_sag_changes_surface_without_changing_outline(self):
        self.assertEqual(s.surface(.5,.2,0,0),0)
        self.assertGreater(s.surface(.5,.2,5,0),0)
        self.assertGreater(s.surface(.5,-.4,5,5),s.surface(.5,-.4,5,0))

    def test_nx_profiles_share_projection_and_have_thickness(self):
        flat=s.sections(0,0)
        self.assertGreaterEqual(len(flat),20)
        for name,sx,sz in s.CANDIDATES:
            rows=s.sections(sx,sz)
            self.assertEqual(len(rows),len(flat),name)
            for base,row in zip(flat,rows):
                self.assertEqual(len(row[0]),36)
                self.assertEqual([p[0] for p in row[0]],[p[0] for p in base[0]])
                self.assertEqual([p[2] for p in row[0]],[p[2] for p in base[0]])
                self.assertAlmostEqual(row[0][0][1]-row[0][34][1],10.)
                self.assertAlmostEqual(row[0][16][1]-row[0][18][1],10.)


if __name__=='__main__':unittest.main()
