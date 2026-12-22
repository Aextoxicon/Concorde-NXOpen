import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from layout import windows,doors,fittings


class CabinTests(unittest.TestCase):
    def test_groups(self):
        self.assertEqual(len(list(doors())),6)
        self.assertEqual(sum(w.side<0 for w in windows()),53)
        self.assertEqual(sum(w.side>0 for w in windows()),52)
        self.assertEqual(len({(w.side,w.z) for w in windows()}),105)

    def test_profile_gaps(self):
        for spec in [*windows(),*doors()]:
            outer,inner,panel=fittings(spec)
            for p in outer,inner,panel:
                self.assertTrue(0 < p.radius < min(p.width,p.height)/2)
            self.assertTrue(outer.width>inner.width>panel.width)
            self.assertTrue(outer.height>inner.height>panel.height)
            self.assertAlmostEqual(inner.width/2-inner.radius,panel.width/2-panel.radius)
            self.assertGreater((inner.width-panel.width)/2,.1)

    def test_separation(self):
        for side in (-1,1):
            profiles=[p for p in windows() if p.side==side]+[p.enlarge(24) for p in doors() if p.side==side]
            profiles.sort(key=lambda p:p.z)
            for a,b in zip(profiles,profiles[1:]):
                self.assertGreater(b.z-a.z-(a.width+b.width)/2,0)

    def test_port_fit_only_moves_heads(self):
        before,after = list(doors()),list(doors(True))
        self.assertEqual(len(after),6)
        self.assertEqual([a.label for a,b in zip(before,after) if a!=b],['PortFront','PortMiddle'])
        for a,b in zip(before,after):
            self.assertEqual((a.side,a.z,a.width,a.radius),(b.side,b.z,b.width,b.radius))
            for old,new in zip((a.enlarge(24),*fittings(a)),(b.enlarge(24),*fittings(b))):
                self.assertEqual(old.y-old.height/2,new.y-new.height/2)
                self.assertEqual(old.height-new.height,186 if a!=b else 0)
        self.assertEqual(after[0].y+after[0].height/2,1385)


if __name__=='__main__':unittest.main()
