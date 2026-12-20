"""Frozen V4.3 cross-sections. Pure Python, coordinates in millimetres."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load():
    data = json.loads((ROOT / 'parameters' / 'aircraft.json').read_text(encoding='utf-8'))
    validate(data)
    return data


def validate(data):
    for key, width in [('stations', 5), ('wing', 7), ('fin', 4), ('pods', 5), ('ducts', 6), ('bores', 5)]:
        rows = data[key]
        if len(rows) < 2 or any(len(r) != width or not all(math.isfinite(v) for v in r) for r in rows):
            raise ValueError(f'Invalid profile: {key}')
        if any(a[0] >= b[0] for a, b in zip(rows, rows[1:])):
            raise ValueError(f'Non-increasing stations: {key}')
        for row in rows:
            if key in ('wing', 'fin'):
                valid = row[2] > row[1] and row[4 if key == 'wing' else 3] > 0
            else:
                valid = row[-4] > 0 and row[-2] > row[-3]
                if key != 'stations':
                    valid = valid and row[-1] > 1
            if not valid:
                raise ValueError(f'Invalid dimensions: {key} at {row[0]}')
    if not 0 < data['shell_mm'] < min(r[1] for r in data['stations']):
        raise ValueError('Invalid shell thickness')


def fuselage(row):
    z, width, bottom, top, lobe = row
    points = []
    for i in range(32):
        t = i * math.pi / 16
        v = math.sin(t)
        x = math.cos(t) * (1 + lobe * (0.125 * v - 0.17 * math.exp(-((v + .60) / .25)**2)))
        points.append([x, (top + bottom) / 2 + (top - bottom) / 2 * v, z])
    scale = width / max(p[0] for p in points)
    for p in points:
        p[0] *= scale
    return [points]


def wing(row, sign):
    x, lead, trail, height, thickness, camber, angle = row

    def point(i, face):
        f = (1 - math.cos(math.pi * i / 24)) / 2
        y = (height + (f - .5) * (trail - lead) * math.tan(math.radians(angle))
             + 4 * f * (1 - f) * (camber + face * thickness * .5 * (1.12 - .24 * f)))
        return [sign * x, y, lead + (trail - lead) * f]

    return [[point(i, 1) for i in range(25)], [point(i, -1) for i in range(24, -1, -1)]]


def fin(row):
    y, lead, trail, thickness = row

    def point(i, side):
        q = (1 - math.cos(i * math.pi / 30)) / 2
        x = thickness * 5 * (.2969 * math.sqrt(q) - .126*q - .3516*q**2 + .2843*q**3 - .1036*q**4)
        return [side * x, y, lead + q * (trail - lead)]

    return [[point(i, 1) for i in range(31)], [point(i, -1) for i in range(30, -1, -1)]]


def quadrant(t, exponent):
    a, b = math.sin(t), math.cos(t)
    scale = (abs(a)**exponent + abs(b)**exponent)**(-1 / exponent)
    return a * scale, b * scale


def ring(x, row):
    z, width, bottom, top, exponent = row
    unit = (quadrant(i * math.pi / 32, exponent) for i in range(64))
    return [[[x + width*a, (bottom + top + (top - bottom)*b)*.5, z] for a, b in unit]]


def half(sign, side, row):
    z, width, bottom, top, exponent = row
    unit = (quadrant(i * math.pi / 48, exponent) for i in range(49))
    return [[sign * (5000 + side * width * a), (bottom + top + (top - bottom)*b)/2, z] for a, b in unit]


def tailpipe(sign, side, z):
    d = z - 45100
    t = d / 2450
    weight = t * (.009 + t * (2.982 - 1.991*t))
    neutral = half(sign, side, [z, 1345-.005*d, -2570+.0075*d, -925+.0175*d, 5.5-.000075*d])

    def fade(p, theta):
        q = [sign*(5000 + side*(665 + (635-81*t)*math.sin(theta))),
             -1810 + 25*t + (630-80*t)*math.cos(theta), z]
        return [x + (y-x)*weight for x, y in zip(p, q)]

    phi = math.radians(122)
    outside = [fade(p, phi*i/24) for i, p in enumerate(neutral)]
    inside = []
    for j in range(25):
        q = [a + (b-a)*j/24 for a, b in zip(neutral[-1], neutral[0])]
        inside.append(fade(q, 2*phi + (2*math.pi-2*phi)*j/24))
    inside[0], inside[-1] = outside[-1], outside[0]
    return [outside, inside]
