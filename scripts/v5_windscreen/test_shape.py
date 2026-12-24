import unittest
from math import atan2, degrees, dist, hypot
import shape
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'src'))
import profiles


class NoseTests(unittest.TestCase):
    def test_curved_mould(self):
        rows=profiles.load()['stations']
        skins=list(shape.deck_sections(rows,profiles.fuselage))
        inner=list(shape.deck_sections(rows,profiles.fuselage,-10))
        self.assertEqual(len(skins),14)
        for (outer,),(core,) in zip(skins,inner):
            self.assertAlmostEqual(outer[0][0],0)
            self.assertEqual(outer[0][1],min(p[1] for p in outer))
            for i,(x,y,z) in enumerate(outer):
                self.assertAlmostEqual(x,-outer[-i][0])
                self.assertAlmostEqual(y,outer[-i][1])
                self.assertAlmostEqual(y-core[i][1],10)
        right=shape.curved_front(1)
        self.assertEqual(shape.curved_front(-1),[(-x,z) for x,z in reversed(right)])
        self.assertTrue(all(x>35 and 6800<z<7900 for x,z in right))
        for x in (-450,0,450):
            self.assertAlmostEqual(shape.deck_top_y(x,7800,rows,profiles.fuselage),
                                   shape.deck_top_y(-x,7800,rows,profiles.fuselage))

    def test_droop(self):
        z,y=shape.PIVOT
        pivot=[0,y,z]
        self.assertEqual(shape.turn(pivot),pivot)
        probe=[0,y,z-1000]
        _,h,s=shape.turn(probe)
        self.assertAlmostEqual(degrees(atan2(y-h,z-s)),5)
        self.assertAlmostEqual(dist(pivot,shape.turn(probe)),1000)

    def test_fixed_windscreens(self):
        right=shape.front(1)
        self.assertEqual(shape.front(-1),[(-x,z) for x,z in reversed(right)])
        for (x,z),(u,y) in zip(right,shape.FRONT_XY):
            self.assertEqual(x,u)
            self.assertAlmostEqual(shape.roof(x,z),y)
            self.assertTrue(6800<z<7880 and x>35)

    def test_five_edge_outline_uses_deck_and_photo_ratios(self):
        rows=profiles.load()['stations']
        right=shape.front5(1,rows,profiles.fuselage)
        left=shape.front5(-1,rows,profiles.fuselage)
        self.assertEqual(len(right),5)
        self.assertEqual(left,[(-x,z) for x,z in reversed(right)])
        e,d,c,_,_=right
        def front(p):return (p[0],shape.deck_top_y(p[0],p[1],rows,profiles.fuselage))
        E,D,C=map(front,(e,d,c));vx,vy=C[0]-E[0],C[1]-E[1];wx,wy=D[0]-E[0],D[1]-E[1]
        self.assertAlmostEqual((wx*vx+wy*vy)/(vx*vx+vy*vy),shape.MAIN_KINK_ALONG,places=4)
        signed=(vx*wy-vy*wx)/hypot(vx,vy)
        self.assertAlmostEqual(signed,-shape.MAIN_KINK_OFFSET*shape.MAIN_PANEL_CHORD,delta=.5)


if __name__=='__main__':unittest.main()
