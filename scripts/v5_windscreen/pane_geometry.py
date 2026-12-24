"""Conditional local-coordinate geometry for the detached main-pane study."""
import math

WIDTH_MM=1240.
KINK_ALONG=(.422,.439)
KINK_OFFSET=(.0545,.0585)
VERTICES=((-0.1375,-0.6822),(0.6504,-0.8765),(1.0,0.0),(.4366,.0576),(0.0,0.0))
CANDIDATES=(('planar',0.,0.),('single_x_2mm',2.,0.),('single_x_5mm',5.,0.),
            ('single_x_10mm',10.,0.),('biaxial_5x2mm',5.,2.),('biaxial_5x5mm',5.,5.))


def radius(span,sag):
    if not sag:return None
    return span*span/(8*sag)+sag/2


def surface(u,v,sag_x,sag_z):
    v0=min(p[1] for p in VERTICES);v1=max(p[1] for p in VERTICES)
    t=(v-v0)/(v1-v0)
    return 4*sag_x*u*(1-u)+4*sag_z*t*(1-t)


def candidate(name,sag_x,sag_z):
    height=(max(p[1] for p in VERTICES)-min(p[1] for p in VERTICES))*WIDTH_MM
    return dict(name=name,sag_x_mm=sag_x,sag_z_mm=sag_z,
                radius_x_mm=radius(WIDTH_MM,sag_x),radius_z_mm=radius(height,sag_z),
                status='CAD_PROPOSAL',scale_assumption='124cm E-C mapping is conditional; datum and perspective unresolved')


def span_at_x(x):
    hits=[]
    for p,q in zip(VERTICES,VERTICES[1:]+VERTICES[:1]):
        x0,v0=p;x1,v1=q
        if abs(x1-x0)<1e-10:
            if abs(x-x0)<1e-8:hits.extend((v0,v1))
        elif min(x0,x1)-1e-8<=x<=max(x0,x1)+1e-8:
            t=(x-x0)/(x1-x0)
            hits.append(v0+t*(v1-v0))
    hits=sorted(hits)
    unique=[]
    for value in hits:
        if not unique or abs(value-unique[-1])>1e-7:unique.append(value)
    if len(unique)<2:return None
    return unique[0],unique[-1]


def span_at_v(v):
    hits=[]
    for p,q in zip(VERTICES,VERTICES[1:]+VERTICES[:1]):
        x0,v0=p;x1,v1=q
        if abs(v1-v0)<1e-10:
            if abs(v-v0)<1e-8:hits.extend((x0,x1))
        elif min(v0,v1)-1e-8<=v<=max(v0,v1)+1e-8:
            t=(v-v0)/(v1-v0)
            hits.append(x0+t*(x1-x0))
    hits=sorted(hits);unique=[]
    for value in hits:
        if not unique or abs(value-unique[-1])>1e-7:unique.append(value)
    if len(unique)<2:return None
    return unique[0],unique[-1]


def surface_sections(sag_x,sag_z,station_count=17,points_per_section=17):
    v0=min(p[1] for p in VERTICES);v1=max(p[1] for p in VERTICES)
    margin=(v1-v0)*.01
    levels=[v0+margin+(v1-v0-2*margin)*i/(station_count-1) for i in range(station_count)]
    levels.extend(v for _,v in VERTICES if v0+margin<v<v1-margin)
    rows=[]
    for v in sorted(set(levels)):
        span=span_at_v(v)
        if not span:continue
        x0,x1=span
        row=[]
        for i in range(points_per_section):
            x=x0+(x1-x0)*i/(points_per_section-1)
            row.append((x*WIDTH_MM,surface(x,v,sag_x,sag_z),-v*WIDTH_MM))
        rows.append(row)
    return rows


def section_stations(sag_x=0.,sag_z=0.,count=17,thickness=10.):
    xs=[min(p[0] for p in VERTICES)+1e-4+(max(p[0] for p in VERTICES)-min(p[0] for p in VERTICES)-2e-4)*i/(count-1) for i in range(count)]
    xs.extend(x for x,_ in VERTICES if min(xs)<x<max(xs))
    rows=[]
    for x in sorted(set(xs)):
        span=span_at_x(x)
        if not span:continue
        vtop,vbot=span
        ztop,zbot=-vtop*WIDTH_MM,-vbot*WIDTH_MM
        outer_top=surface(x,vtop,sag_x,sag_z)
        outer_bot=surface(x,vbot,sag_x,sag_z)
        corners=[(x*WIDTH_MM,outer_top,ztop),(x*WIDTH_MM,outer_bot,zbot),
                 (x*WIDTH_MM,outer_bot-thickness,zbot),(x*WIDTH_MM,outer_top-thickness,ztop)]
        loop=[]
        for a,b,n in ((corners[0],corners[1],16),(corners[1],corners[2],2),
                      (corners[2],corners[3],16),(corners[3],corners[0],2)):
            for i in range(n):
                t=i/n;loop.append(tuple(p+(q-p)*t for p,q in zip(a,b)))
        rows.append([loop])
    return rows


def sections(sag_x,sag_z,count=17,thickness=10.):
    return section_stations(sag_x,sag_z,count,thickness)
