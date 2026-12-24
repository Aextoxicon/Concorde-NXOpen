"""V5 nose mock-up, millimetres. Image-based proportions, not aircraft stations."""
from math import cos, sin, radians, sqrt, exp, log1p, hypot

PIVOT = (6800., -1450.)
ANGLE = 5.
SEAM = 4.
REAR = 10600
MAIN_KINK_ALONG = .4366
MAIN_KINK_OFFSET = .0576
MAIN_PANEL_CHORD = 850.
FRONT_XY = ((48, 260), (868, 180), (612, 632), (48, 765))


def turn(pt):
    x,y,z=pt
    station,level=PIVOT
    c,s=cos(radians(ANGLE)),sin(radians(ANGLE))
    return [x,level+c*(y-level)+s*(z-station),station+c*(z-station)-s*(y-level)]


def roof(x,z,moving=False):
    return (96 if moving else 100)+(.095 if moving else .72)*(z-PIVOT[0])-.28*abs(x)


def front(side):
    points=[(x*side,PIVOT[0]+(y-roof(x,PIVOT[0]))/.72) for x,y in FRONT_XY]
    return points[::side]


def sections(rows,profile,moving):
    for row in rows:
        z=row[0]
        if moving and z<=7000:
            yield [[turn(p) for p in profile(row)[0]]]
        elif not moving and 6100<=z<=REAR:
            yield profile(row)


def curved_front(side):
    # XZ projected edges; the common mould determines Y.
    return [(side*x,z) for x,z in ((48,7040),(943,7450),(675,7830),(48,7750))][::side]


def point_in_polygon(x,z,points):
    inside=False
    for p,q in zip(points,points[1:]+points[:1]):
        x0,z0=p;x1,z1=q
        if (z0>z)!=(z1>z) and x<(x1-x0)*(z-z0)/(z1-z0)+x0:inside=not inside
    return inside


def polygon_distance(x,z,points):
    best=float('inf')
    for p,q in zip(points,points[1:]+points[:1]):
        x0,z0=p;x1,z1=q;dx,dz=x1-x0,z1-z0;den=dx*dx+dz*dz
        t=max(0.,min(1.,((x-x0)*dx+(z-z0)*dz)/den))
        best=min(best,hypot(x-(x0+t*dx),z-(z0+t*dz)))
    return best


def flatten_weight(x,z,points,blend_mm):
    if point_in_polygon(x,z,points):return 1.
    distance=polygon_distance(x,z,points)
    if distance>=blend_mm:return 0.
    t=distance/blend_mm
    return 1-t*t*(3-2*t)


def deck_sections(rows,profile,dy=0,smooth=True,front=6650,rear=REAR,flatten_regions=None,blend_mm=30.):
    """Blend the sloping brow into the original crown before trimming the seats."""
    stations=[front]+[z for z in (6800,7000,7200,7400,7600,7800,8000,8200,8450,8750,9300,9950) if front<z<rear]+[rear]
    for z in stations:
        a,b=next((a,b) for a,b in zip(rows,rows[1:]) if a[0]<=z<=b[0])
        row=[v+(w-v)*(z-a[0])/(b[0]-a[0]) for v,w in zip(a,b)]
        pts=profile(row)[0]
        for i,pt in enumerate(pts):
            x,y,_=pt
            if smooth and 0<i<16:
                crown=100+.72*(z-PIVOT[0])-.28*(sqrt(x*x+125**2)-125)-.000062*x*x
                y-=70*log1p(exp((y-crown)/70))
            if flatten_regions:
                for outline,(a,b,c) in flatten_regions:
                    weight=flatten_weight(x,z,outline,blend_mm)
                    if weight:y+=weight*(a*x+b*z+c-y)
            pt[1]=y+dy
        # Keep the periodic seam on the keel, away from both windscreens.
        yield [pts[24:]+pts[:24]]


def deck_top_y(x,z,rows,profile,smooth=True):
    a,b=next((a,b) for a,b in zip(rows,rows[1:]) if a[0]<=z<=b[0])
    row=[p+(q-p)*(z-a[0])/(b[0]-a[0]) for p,q in zip(a,b)]
    pts=profile(row)[0]
    if smooth:
        for i in range(1,16):
            px,py,_=pts[i]
            crown=100+.72*(z-PIVOT[0])-.28*(sqrt(px*px+125**2)-125)-.000062*px*px
            pts[i][1]-=70*log1p(exp((py-crown)/70))
    upper=sorted(pts[:17],key=lambda p:p[0])
    for p,q in zip(upper,upper[1:]):
        if p[0]-1e-8<=x<=q[0]+1e-8:
            t=(x-p[0])/(q[0]-p[0])
            return p[1]+t*(q[1]-p[1])
    raise ValueError((x,z))


def front5(side,rows,profile):
    e,c,b,a=curved_front(1)
    ye=deck_top_y(e[0],e[1],rows,profile)
    yc=deck_top_y(c[0],c[1],rows,profile)
    dx,dy=c[0]-e[0],yc-ye
    length=hypot(dx,dy)
    nx,ny=-dy/length,dx/length
    x=e[0]+MAIN_KINK_ALONG*dx-MAIN_KINK_OFFSET*MAIN_PANEL_CHORD*nx
    target=ye+MAIN_KINK_ALONG*dy-MAIN_KINK_OFFSET*MAIN_PANEL_CHORD*ny
    z0=e[1]+MAIN_KINK_ALONG*(c[1]-e[1])
    samples=[]
    for z in range(round(z0-500),round(z0+501),10):
        try:y=deck_top_y(x,float(z),rows,profile)
        except ValueError:continue
        samples.append((float(z),y-target))
    bracket=next(((p,q) for p,q in zip(samples,samples[1:]) if p[1]*q[1]<=0),None)
    if bracket is None:raise ValueError(('No skin intersection for fifth corner',x,target,z0))
    lo,hi=bracket[0][0],bracket[1][0]
    flo=bracket[0][1]
    for _ in range(45):
        mid=(lo+hi)/2;fm=deck_top_y(x,mid,rows,profile)-target
        if flo*fm<=0:hi=mid
        else:lo=mid;flo=fm
    outline=[e,(x,(lo+hi)/2),c,b,a]
    return outline if side>0 else [(-px,pz) for px,pz in reversed(outline)]


def window_plane(points,rows,profile,smooth=True):
    xyz=[(x,deck_top_y(x,z,rows,profile,smooth),z) for x,z in points]
    matrix=[[sum(v[i]*v[j] for v in [(p[0],p[2],1.) for p in xyz]) for j in range(3)] for i in range(3)]
    rhs=[sum(v[i]*p[1] for v,p in zip([(p[0],p[2],1.) for p in xyz],xyz)) for i in range(3)]
    for k in range(3):
        pivot=max(range(k,3),key=lambda i:abs(matrix[i][k]))
        matrix[k],matrix[pivot]=matrix[pivot],matrix[k]
        rhs[k],rhs[pivot]=rhs[pivot],rhs[k]
        scale=matrix[k][k]
        if abs(scale)<1e-10:raise ValueError('Degenerate windshield plane')
        matrix[k]=[v/scale for v in matrix[k]];rhs[k]/=scale
        for i in range(3):
            if i==k:continue
            factor=matrix[i][k]
            matrix[i]=[a-factor*b for a,b in zip(matrix[i],matrix[k])]
            rhs[i]-=factor*rhs[k]
    a,b,c=rhs
    residuals=[p[1]-(a*p[0]+b*p[2]+c) for p in xyz]
    return a,b,c,max(abs(v) for v in residuals)


def span_at_z(points,z):
    hits=[]
    for p,q in zip(points,points[1:]+points[:1]):
        x0,z0=p;x1,z1=q
        if abs(z1-z0)<1e-10:
            if abs(z-z0)<1e-8:hits.extend((x0,x1))
        elif min(z0,z1)-1e-8<=z<=max(z0,z1)+1e-8:
            t=(z-z0)/(z1-z0);hits.append(x0+t*(x1-x0))
    hits=sorted(hits);unique=[]
    for x in hits:
        if not unique or abs(x-unique[-1])>1e-7:unique.append(x)
    if len(unique)<2:return None
    return unique[0],unique[-1]
