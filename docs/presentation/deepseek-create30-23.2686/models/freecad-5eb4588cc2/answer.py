import FreeCAD
import Part
import Sketcher
import math

doc = FreeCAD.newDocument('PinDoc')
body = doc.addObject('PartDesign::Body', 'Body')

sketch = body.newObject('Sketcher::SketchObject', 'MainProfile')
pts = [
    (0.0, -20.5),
    (2.385, -20.5),
    (3.0, -19.89),
    (3.0, -7.5),
    (2.9, -7.5),
    (2.9, -5.5),
    (4.0, -4.4),
    (4.0, 112.3),
    (9.5, 112.3),
    (9.8, 112.6),
    (9.8, 118.5),
    (9.5, 118.8),
    (5.5, 118.8),
    (5.5, 122.3),
    (10.0, 122.3),
    (10.0, 123.3),
    (7.0, 123.3),
    (7.0, 125.7),
    (10.0, 125.7),
    (10.0, 127.3),
    (9.0, 127.3),
    (9.0, 128.0),
    (8.7, 128.3),
    (0.0, 128.3)
]
n = len(pts)
for i in range(n):
    p1 = pts[i]
    p2 = pts[(i+1) % n]
    sketch.addGeometry(Part.LineSegment(FreeCAD.Vector(p1[0], p1[1], 0.0), FreeCAD.Vector(p2[0], p2[1], 0.0)), False)
for i in range(n):
    j = (i+1) % n
    sketch.addConstraint(Sketcher.Constraint('Coincident', i, 2, j, 1))

rev = body.newObject('PartDesign::Revolution', 'Revolution')
rev.Profile = sketch
rev.ReferenceAxis = (sketch, ['V_Axis'])
rev.Angle = 360.0
rev.Midplane = False
rev.Reversed = False
body.Tip = rev
doc.recompute()

sketchX = body.newObject('Sketcher::SketchObject', 'FlatsX_Sketch')
polyX_pos = [(3.0, -5.5), (3.0, -2.5), (4.0, -1.5), (5.0, -1.5), (5.0, -6.5), (4.0, -6.5)]
polyX_neg = [(-3.0, -5.5), (-3.0, -2.5), (-4.0, -1.5), (-5.0, -1.5), (-5.0, -6.5), (-4.0, -6.5)]
polysX = [polyX_pos, polyX_neg]
idx = 0
for poly in polysX:
    m = len(poly)
    for i in range(m):
        p1 = poly[i]
        p2 = poly[(i+1) % m]
        sketchX.addGeometry(Part.LineSegment(FreeCAD.Vector(p1[0], p1[1], 0.0), FreeCAD.Vector(p2[0], p2[1], 0.0)), False)
    for i in range(m):
        j = (i+1) % m
        sketchX.addConstraint(Sketcher.Constraint('Coincident', idx+i, 2, idx+j, 1))
    idx += m

pocketX = body.newObject('PartDesign::Pocket', 'FlatsX_Pocket')
pocketX.Profile = sketchX
pocketX.Type = 0
pocketX.Length = 40.0
pocketX.Midplane = True
pocketX.Reversed = False
body.Tip = pocketX
doc.recompute()

sketchZ = body.newObject('Sketcher::SketchObject', 'FlatsZ_Sketch')
rotZ = FreeCAD.Rotation(FreeCAD.Vector(0,1,0), 90.0).multiply(FreeCAD.Rotation(FreeCAD.Vector(0,0,1), 90.0))
sketchZ.Placement = FreeCAD.Placement(FreeCAD.Vector(0,0,0), rotZ)
polyZ_pos = [(-5.5, 3.0), (-2.5, 3.0), (-1.5, 4.0), (-1.5, 5.0), (-6.5, 5.0), (-6.5, 4.0)]
polyZ_neg = [(-5.5, -3.0), (-2.5, -3.0), (-1.5, -4.0), (-1.5, -5.0), (-6.5, -5.0), (-6.5, -4.0)]
polysZ = [polyZ_pos, polyZ_neg]
idx = 0
for poly in polysZ:
    m = len(poly)
    for i in range(m):
        p1 = poly[i]
        p2 = poly[(i+1) % m]
        sketchZ.addGeometry(Part.LineSegment(FreeCAD.Vector(p1[0], p1[1], 0.0), FreeCAD.Vector(p2[0], p2[1], 0.0)), False)
    for i in range(m):
        j = (i+1) % m
        sketchZ.addConstraint(Sketcher.Constraint('Coincident', idx+i, 2, idx+j, 1))
    idx += m

pocketZ = body.newObject('PartDesign::Pocket', 'FlatsZ_Pocket')
pocketZ.Profile = sketchZ
pocketZ.Type = 0
pocketZ.Length = 40.0
pocketZ.Midplane = True
pocketZ.Reversed = False
body.Tip = pocketZ
doc.recompute()
doc.saveAs('/app/answer.FCStd')
