import FreeCAD as App
import Part
import Sketcher
import math

doc = App.newDocument('Answer')
body = doc.addObject('PartDesign::Body', 'Body')

base_sketch = body.newObject('Sketcher::SketchObject', 'BaseSketch')
half = 15.0
base_sketch.addGeometry(Part.LineSegment(App.Vector(-half, -half, 0), App.Vector(half, -half, 0)), False)
base_sketch.addGeometry(Part.LineSegment(App.Vector(half, -half, 0), App.Vector(half, half, 0)), False)
base_sketch.addGeometry(Part.LineSegment(App.Vector(half, half, 0), App.Vector(-half, half, 0)), False)
base_sketch.addGeometry(Part.LineSegment(App.Vector(-half, half, 0), App.Vector(-half, -half, 0)), False)
base_sketch.addConstraint(Sketcher.Constraint('Coincident', 0, 2, 1, 1))
base_sketch.addConstraint(Sketcher.Constraint('Coincident', 1, 2, 2, 1))
base_sketch.addConstraint(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
base_sketch.addConstraint(Sketcher.Constraint('Coincident', 3, 2, 0, 1))

base_pad = body.newObject('PartDesign::Pad', 'BasePad')
base_pad.Profile = base_sketch
base_pad.Length = 175.0
base_pad.Midplane = True
base_pad.Reversed = False
doc.recompute()

vert_edges = []
for i in range(len(base_pad.Shape.Edges)):
    edge = base_pad.Shape.Edges[i]
    v0 = edge.Vertexes[0]
    v1 = edge.Vertexes[1]
    if abs(v0.X - v1.X) < 1e-6 and abs(v0.Y - v1.Y) < 1e-6 and abs(v0.Z - v1.Z) > 1e-6:
        vert_edges.append('Edge' + str(i + 1))

fillet = body.newObject('PartDesign::Fillet', 'OuterFillet')
fillet.Base = (base_pad, vert_edges)
fillet.Radius = 1.5
doc.recompute()

holes_sketch = body.newObject('Sketcher::SketchObject', 'HolesSketch')
holes_sketch.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 6.5 * 0.5), False)
sq_size = 3.5
offset = 13.5
centers = [
    (offset - sq_size * 0.5, offset - sq_size * 0.5),
    (-offset + sq_size * 0.5, offset - sq_size * 0.5),
    (-offset + sq_size * 0.5, -offset + sq_size * 0.5),
    (offset - sq_size * 0.5, -offset + sq_size * 0.5)
]
line_idx = 1
for cx, cy in centers:
    half_sq = sq_size * 0.5
    x0 = cx - half_sq
    x1 = cx + half_sq
    y0 = cy - half_sq
    y1 = cy + half_sq
    holes_sketch.addGeometry(Part.LineSegment(App.Vector(x0, y0, 0), App.Vector(x1, y0, 0)), False)
    holes_sketch.addGeometry(Part.LineSegment(App.Vector(x1, y0, 0), App.Vector(x1, y1, 0)), False)
    holes_sketch.addGeometry(Part.LineSegment(App.Vector(x1, y1, 0), App.Vector(x0, y1, 0)), False)
    holes_sketch.addGeometry(Part.LineSegment(App.Vector(x0, y1, 0), App.Vector(x0, y0, 0)), False)
    holes_sketch.addConstraint(Sketcher.Constraint('Coincident', line_idx, 2, line_idx + 1, 1))
    holes_sketch.addConstraint(Sketcher.Constraint('Coincident', line_idx + 1, 2, line_idx + 2, 1))
    holes_sketch.addConstraint(Sketcher.Constraint('Coincident', line_idx + 2, 2, line_idx + 3, 1))
    holes_sketch.addConstraint(Sketcher.Constraint('Coincident', line_idx + 3, 2, line_idx, 1))
    line_idx += 4

holes_pocket = body.newObject('PartDesign::Pocket', 'HolesPocket')
holes_pocket.Profile = holes_sketch
holes_pocket.Type = 0
holes_pocket.Length = 200.0
holes_pocket.Midplane = True
holes_pocket.Reversed = False
doc.recompute()

slot_sketch = body.newObject('Sketcher::SketchObject', 'SlotsSketch')
inner_half = 4.0
slot_pts_base = [
    (-4.0, 16.0), (-4.0, 13.0), (-8.0, 9.41), (-inner_half, 4.59),
    (inner_half, 4.59), (8.0, 9.41), (4.0, 13.0), (4.0, 16.0)
]
slot_line_idx = 0
for i in range(4):
    angle = i * math.pi * 0.5
    ca = math.cos(angle)
    sa = math.sin(angle)
    pts = []
    for px, py in slot_pts_base:
        rx = px * ca - py * sa
        ry = px * sa + py * ca
        pts.append((rx, ry))
    for k in range(8):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % 8]
        slot_sketch.addGeometry(Part.LineSegment(App.Vector(x0, y0, 0), App.Vector(x1, y1, 0)), False)
    for k in range(8):
        slot_sketch.addConstraint(Sketcher.Constraint('Coincident', slot_line_idx + k, 2, slot_line_idx + ((k + 1) % 8), 1))
    slot_line_idx += 8

slots_pocket = body.newObject('PartDesign::Pocket', 'SlotsPocket')
slots_pocket.Profile = slot_sketch
slots_pocket.Type = 0
slots_pocket.Length = 200.0
slots_pocket.Midplane = True
slots_pocket.Reversed = False
doc.recompute()

doc.saveAs('/app/answer.FCStd')
