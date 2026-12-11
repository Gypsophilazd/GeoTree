import FreeCAD as App
import Part
import Sketcher
import math
doc = App.newDocument('Answer')
body = doc.addObject('PartDesign::Body','Body')
sketch = body.newObject('Sketcher::SketchObject','OuterProfileSketch')
sketch.Placement = App.Placement(App.Vector(0,0,0), App.Rotation(App.Vector(1,0,0), -90))
outer_pts = [(100.0,-274.5),(140.0,-257.5),(140.0,-198.64),(123.0,-173.36),(123.0,-125.64),(140.0,-100.36),(140.0,-48.64),(123.0,-23.36),(123.0,74.36),(140.0,99.64),(140.0,155.5),(123.0,172.5),(72.0,172.5),(72.0,236.5),(26.0,236.5),(26.0,274.5),(-26.0,274.5),(-26.0,236.5),(-72.0,236.5),(-72.0,172.5),(-123.0,172.5),(-140.0,155.5),(-140.0,99.64),(-123.0,74.36),(-123.0,-23.36),(-140.0,-48.64),(-140.0,-100.36),(-123.0,-125.64),(-123.0,-173.36),(-140.0,-198.64),(-140.0,-257.5),(-100.0,-274.5)]
for i in range(len(outer_pts)):
    p1 = outer_pts[i]
    p2 = outer_pts[(i+1)%len(outer_pts)]
    sketch.addGeometry(Part.LineSegment(App.Vector(p1[0],p1[1],0), App.Vector(p2[0],p2[1],0)), False)
for i in range(len(outer_pts)):
    sketch.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i+1)%len(outer_pts), 1))
pad = body.newObject('PartDesign::Pad','OuterPad')
pad.Profile = sketch
pad.Length = 8.0
pad.Midplane = False
doc.recompute()
cut_sketch = body.newObject('Sketcher::SketchObject','CutoutSketch')
cut_sketch.Placement = sketch.Placement
polys = []
polys.append([(-92.15,155.5),(92.15,155.5),(92.15,106.31),(54.305,37.5),(-54.305,37.5),(-92.15,106.31)])
b=141.90
ang=27.3777028
h=(b/2.0)*math.tan(math.radians(ang))
cx=86.75
cy=-170.50
xb=cx+h/3.0
xa=xb-h
poly=[(xb,cy-b/2.0),(xb,cy+b/2.0),(xa,cy)]
polys.append(poly)
polys.append([(-x,y) for (x,y) in poly])
b=141.90
ang=27.3777028
h=(b/2.0)*math.tan(math.radians(ang))
cx=24.25
cy=-170.50
xb=cx-h/3.0
xa=xb+h
poly=[(xb,cy-b/2.0),(xb,cy+b/2.0),(xa,cy)]
polys.append(poly)
polys.append([(-x,y) for (x,y) in poly])
b=133.12
ang=28.8386275
h=(b/2.0)*math.tan(math.radians(ang))
cx=86.78
cy=16.50
xb=cx+h/3.0
xa=xb-h
poly=[(xb,cy-b/2.0),(xb,cy+b/2.0),(xa,cy)]
polys.append(poly)
polys.append([(-x,y) for (x,y) in poly])
b=73.49
ang=62.6222972
h=(b/2.0)*math.tan(math.radians(ang))
cx=55.50
cy=-230.85
yb=cy-h/3.0
ya=yb+h
poly=[(cx-b/2.0,yb),(cx+b/2.0,yb),(cx,ya)]
polys.append(poly)
polys.append([(-x,y) for (x,y) in poly])
cx=55.50
cy=-110.15
yb=cy+h/3.0
ya=yb-h
poly=[(cx-b/2.0,yb),(cx+b/2.0,yb),(cx,ya)]
polys.append(poly)
polys.append([(-x,y) for (x,y) in poly])
cx=30.11
cy=-7.95
w=36.23
hh=66.89
xl=cx-w/2.0
xr=cx+w/2.0
yb=cy-hh/2.0
yt=cy+hh/2.0
xt=xl+0.6*w
ya=cy
poly=[(xl,yb),(xl,yt),(xt,yt),(xr,ya)]
polys.append(poly)
polys.append([(-x,y) for (x,y) in poly])
b=73.30
ang=61.1613725
h=b*math.tan(math.radians(90.0-ang))
cx=55.50
cy=-40.31
x0=cx-b/3.0
x1=x0+b
yb=cy-h/3.0
ya=yb+h
poly=[(x0,yb),(x1,yb),(x0,ya)]
polys.append(poly)
polys.append([(-x,y) for (x,y) in poly])
b=86.69
ang=43.8766972
h=(b/2.0)*math.tan(math.radians(ang))
cx=0.0
cy=186.39
yb=cy-h/3.0
ya=yb+h
poly=[(cx-b/2.0,yb),(cx+b/2.0,yb),(cx,ya)]
polys.append(poly)
cx=32.55
cy=203.69
w=38.90
hh=37.63
xl=cx-w/2.0
xr=cx+w/2.0
yb=cy-hh/2.0
yt=cy+hh/2.0
poly=[(xl+15.0,yt),(xr,yt),(xr,yb+12.0)]
polys.append(poly)
polys.append([(-x,y) for (x,y) in poly])
for poly in polys:
    n = len(poly)
    start_idx = len(cut_sketch.Geometry)
    for i in range(n):
        p1 = poly[i]
        p2 = poly[(i+1)%n]
        cut_sketch.addGeometry(Part.LineSegment(App.Vector(p1[0],p1[1],0), App.Vector(p2[0],p2[1],0)), False)
    for i in range(n):
        cut_sketch.addConstraint(Sketcher.Constraint('Coincident', start_idx + i, 2, start_idx + ((i+1)%n), 1))
holes = [(0,264.5,3.5),(18,264.5,2.15),(-18,264.5,2.15),(62,226.5,2.15),(-62,226.5,2.15),(61.76,165.5,2.15),(-61.76,165.5,2.15)]
ys = [137.5,113.5,-62.5,-86.5,-216.32,-240.32]
for y in ys:
    holes.append((136,y,2.15))
    holes.append((-136,y,2.15))
for (x,y,r) in holes:
    cut_sketch.addGeometry(Part.Circle(App.Vector(x,y,0), App.Vector(0,0,1), r), False)
pocket = body.newObject('PartDesign::Pocket','CutoutPocket')
pocket.Profile = cut_sketch
pocket.Type = 1
pocket.Length = 10.0
pocket.Midplane = True
doc.recompute()
doc.saveAs('/app/answer.FCStd')