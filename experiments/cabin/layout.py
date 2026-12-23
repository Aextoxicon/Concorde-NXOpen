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


RIGHT_DOORS = (
    ('Front',14900,610,1219),
    ('Middle',28100,762,1219),
    ('Exit',47100,610,1219),
)
ORIGINAL_PORT_DOORS = {
    'Front': (762,1676),
    'Middle': (762,1676),
    'Exit': (610,1219),
}
PORT_FIT_HEIGHT = 1490
PORT_FIT_LABELS = ('PortFront', 'PortMiddle')


def configuration(args):
    variants = {'copy-right': ('Concorde_MirroredDoors.prt','CM_'),
                'port-fit': ('Concorde_PortFit.prt','CP_'),
                'original': ('Concorde_Cabin.prt','CC_')}
    modes = [a for a in args if a in variants]
    if len(modes)>1: raise ValueError(modes)
    mode = modes[0] if modes else 'copy-right'
    if 'glazed' in args:
        if mode!='copy-right': raise ValueError('Glazing requires mirrored doors')
        return mode,'Concorde_Cockpit.prt','CG_'
    return mode,*variants[mode]


def doors(mode='copy-right'):
    if mode not in ('copy-right','port-fit','original'):
        raise ValueError(mode)
    for side, label in ((-1,'Port'), (1,'Stbd')):
        for key,z,right_width,right_height in RIGHT_DOORS:
            width,height=right_width,right_height
            if side < 0 and mode=='original':
                width,height=ORIGINAL_PORT_DOORS[key]
            elif side < 0 and mode=='port-fit' and key in ('Front','Middle'):
                width,height=ORIGINAL_PORT_DOORS[key][0],PORT_FIT_HEIGHT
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
