"""Projected openings and experimental interfaces in model millimetres."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Profile:
    label: str
    side: int
    z: float
    y: float
    width: float
    height: float
    radius: float

    def enlarge(self, mm):
        return replace(self, width=self.width+2*mm, height=self.height+2*mm, radius=self.radius+mm)


PORT_FIT_HEIGHT = 1490
PORT_FIT_LABELS = ('PortFront', 'PortMiddle')


def doors(port_fit=False):
    for side, label in ((-1,'Port'), (1,'Stbd')):
        for key, z, width, height in [('Front',14900,762,1676), ('Middle',28100,762,1676),
                                      ('Exit',47100,610,1219)]:
            if side == 1:
                width, height = (762 if key=='Middle' else 610), 1219
            if port_fit and label+key in PORT_FIT_LABELS:
                height = PORT_FIT_HEIGHT
            yield Profile(label+key,side,z,height/2-105,width,height,112)


def windows():
    for sign, label, count in [(-1,'L',32),(1,'R',31)]:
        for start,number in [(16000,21),(29200,count)]:
            for i in range(number):
                yield Profile(label,sign,start+550*i,580,122,180,48)


def fittings(item):
    if item.label in ('L','R'):
        return item.enlarge(-.3), item.enlarge(-10), item.enlarge(-10.25)
    return item.enlarge(23), item, item.enlarge(-2)
