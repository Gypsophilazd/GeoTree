import FreeCAD
import Part
import Sketcher
import math

L = 584.20
t = 6.35
U = 635.0
h1 = 25.4
h2 = 101.6
h3 = 190.5
apex_y = 45.99
slot_r = 0.0
clip_length = 76.2

half_L = L * 0.5
half_U = U * 0.5
top_y = h1 + h2 + h3

verts = []
verts.append((half_L, 0.0))
verts.append((half_L, h1))
verts.append((half_U, h1 + h2))
verts.append((half_U, top_y))
verts.append((0.0, apex_y))
verts.append((-half_U, top_y))
verts.append((-half_U, h1 + h2))
verts.append((-half_L, h1))
verts.append((-half_L, 0.0))
n = len(verts)

lines = []
for i in range(n):
    p = verts[i]
    q = verts[(i + 1) % n]
    dx = q[0] - p[0]
    dy = q[1] - p[1]
    length = math.sqrt(dx*dx + dy*dy)
    nx = -dy / length
    ny = dx / length
    A = nx
    B = ny
    C = -(nx * p[0] + ny * p[1]) - t
    lines.append((A, B, C))

inner_verts = []
for i in range(n):
    A1, B1, C1 = lines[(i - 1) % n]
    A2, B2, C2 = lines[i]
    det = A1 * B2 - A2 * B1
    x = (-C1 * B2 + B1 * C2) / det
    y = (-A1 * C2 + C1 * A2) / det
    inner_verts.append((x, y))

doc = FreeCAD.newDocument('Answer')
body = doc.addObject('PartDesign::Body', 'Body')
doc.recompute()

sketch = body.newObject('Sketcher::SketchObject', 'BaseSketch')
doc.recompute()

for i in range(n):
    p1 = FreeCAD.Vector(verts[i][0], verts[i][1], 0.0)
    p2 = FreeCAD.Vector(verts[(i + 1) % n][0], verts[(i + 1) % n][1], 0.0)
    sketch.addGeometry(Part.LineSegment(p1, p2), False)
for i in range(n):
    sketch.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % n, 1))

offset = n
for i in range(n):
    p1 = FreeCAD.Vector(inner_verts[i][0], inner_verts[i][1], 0.0)
    p2 = FreeCAD.Vector(inner_verts[(i + 1) % n][0], inner_verts[(i + 1) % n][1], 0.0)
    sketch.addGeometry(Part.LineSegment(p1, p2), False)
for i in range(n):
    sketch.addConstraint(Sketcher.Constraint('Coincident', offset + i, 2, offset + ((i + 1) % n), 1))

doc.recompute()

pad = body.newObject('PartDesign::Pad', 'Pad')
pad.Profile = sketch
pad.Type = 0
pad.Length = clip_length
pad.Midplane = True
doc.recompute()
body.Tip = pad
doc.recompute()

slot_sketch = body.newObject('Sketcher::SketchObject', 'SlotSketch')
doc.recompute()
body.Tip = pad
doc.recompute()

slot_verts = [
    (-half_L, 0.0),
    (half_L, 0.0),
    (half_L, t),
    (-half_L, t)
]
m = len(slot_verts)
for i in range(m):
    p1 = FreeCAD.Vector(slot_verts[i][0], slot_verts[i][1], 0.0)
    p2 = FreeCAD.Vector(slot_verts[(i + 1) % m][0], slot_verts[(i + 1) % m][1], 0.0)
    slot_sketch.addGeometry(Part.LineSegment(p1, p2), False)
for i in range(m):
    slot_sketch.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % m, 1))

doc.recompute()

pocket = body.newObject('PartDesign::Pocket', 'SlotPocket')
pocket.Profile = slot_sketch
pocket.Type = 0
pocket.Length = clip_length + 10.0
pocket.Midplane = True
pocket.BaseFeature = pad
doc.recompute()
body.Tip = pocket
doc.recompute()

doc.saveAs('/app/answer.FCStd')
