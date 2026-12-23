import sys
from pathlib import Path
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parent))
from layout import windows,doors,fittings,configuration
import cockpit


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

    def test_default_copies_right_profiles_to_left(self):
        specs=list(doors())
        self.assertEqual(len(specs),6)
        for key in ('Front','Middle','Exit'):
            port=next(s for s in specs if s.label=='Port'+key)
            stbd=next(s for s in specs if s.label=='Stbd'+key)
            self.assertEqual((port.z,port.y,port.width,port.height,port.radius),
                             (stbd.z,stbd.y,stbd.width,stbd.height,stbd.radius))
            self.assertEqual(port.side,-stbd.side)

    def test_original_and_portfit_modes_remain_available(self):
        original={s.label:s for s in doors('original')}
        portfit={s.label:s for s in doors('port-fit')}
        default={s.label:s for s in doors()}
        self.assertEqual((original['PortFront'].width,original['PortFront'].height),(762,1676))
        self.assertEqual((original['PortMiddle'].width,original['PortMiddle'].height),(762,1676))
        self.assertEqual((portfit['PortFront'].width,portfit['PortFront'].height),(762,1490))
        self.assertEqual((portfit['PortMiddle'].width,portfit['PortMiddle'].height),(762,1490))
        for key in ('Front','Middle','Exit'):
            self.assertEqual(original['Stbd'+key],default['Stbd'+key])
            self.assertEqual(portfit['Stbd'+key],default['Stbd'+key])

    def test_glazing_is_opt_in(self):
        self.assertEqual(configuration([]),('copy-right','Concorde_MirroredDoors.prt','CM_'))
        self.assertEqual(configuration(['glazed']),('copy-right','Concorde_Cockpit.prt','CG_'))
        with self.assertRaises(ValueError):configuration(['original','glazed'])

    def test_glazing_profiles(self):
        from itertools import combinations
        panes=dict(cockpit.profiles())
        self.assertEqual(len(panes),10)
        self.assertEqual(len(set(cockpit.names())),20)
        for key in cockpit.PANES:
            self.assertEqual(panes['Port'+key],[(-x,z) for x,z in reversed(panes['Stbd'+key])])
        def margins(p,q):
            for (x,z),(u,v) in zip(p,p[1:]+p[:1]):
                yield [(u-x)*(b-z)-(v-z)*(a-x) for a,b in q]
        for loop in panes.values():
            self.assertTrue(all(min(m)>=0 for m in margins(loop,loop)))
            for d,e in ((0,.6),(.6,12),(12,13)):
                self.assertTrue(all(min(m)>0 for m in margins(cockpit.inset(loop,d),cockpit.inset(loop,e))))
        for a,b in combinations(panes.values(),2):
            self.assertTrue(any(max(m)<0 for m in [*margins(a,b),*margins(b,a)]))


if __name__=='__main__':unittest.main()
