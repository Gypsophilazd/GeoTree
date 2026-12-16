import FreeCAD, Part, Sketcher, math
doc = FreeCAD.newDocument('answer')
body = doc.addObject('PartDesign::Body','Body')
doc.recompute()
profile_pts = [(-140.0, 0.0), (0.0, 0.0), (0.0, 45.0), (-20.0, 45.0), (-20.0, 220.0), (10.0, 220.0), (10.0, 252.0), (-150.0, 252.0), (-150.0, 220.0), (-120.0, 220.0), (-120.0, 45.0), (-140.0, 45.0)]
base_sketch = body.newObject('Sketcher::SketchObject','BaseProfile')
base_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[3], '')]
base_sketch.MapMode = 'FlatFace'
n = len(profile_pts)
for i in range(n):
    p1 = profile_pts[i]
    p2 = profile_pts[(i+1)%n]
    base_sketch.addGeometry(Part.LineSegment(FreeCAD.Vector(p1[0], p1[1], 0.0), FreeCAD.Vector(p2[0], p2[1], 0.0)), False)
for i in range(n):
    base_sketch.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i+1)%n, 1))
base_sketch.addGeometry(Part.LineSegment(FreeCAD.Vector(0.0, 0.0, 0.0), FreeCAD.Vector(100.0, 0.0, 0.0)), True)
rev = body.newObject('PartDesign::Revolution','Revolution')
rev.Profile = base_sketch
rev.ReferenceAxis = (base_sketch, ['Edge13'])
rev.Angle = 360.0
rev.Midplane = False
rev.Reversed = False
body.Tip = rev
doc.recompute()
bore_sketch = body.newObject('Sketcher::SketchObject','BoreSketch')
bore_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[5], '')]
bore_sketch.MapMode = 'FlatFace'
bore_sketch.addGeometry(Part.Circle(FreeCAD.Vector(0.0, 0.0, 0.0), FreeCAD.Vector(0.0, 0.0, 1.0), 25.0), False)
bore_pocket = body.newObject('PartDesign::Pocket','Bore')
bore_pocket.Profile = bore_sketch
bore_pocket.Length = 500.0
bore_pocket.Midplane = True
bore_pocket.Reversed = False
body.Tip = bore_pocket
doc.recompute()
open_sketch = body.newObject('Sketcher::SketchObject','OpeningsSketch')
open_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[5], '')]
open_sketch.MapMode = 'FlatFace'
r1 = 70.0
r2 = 210.0
half_angle = math.radians(15.0)
for i in range(8):
    center = i * (2.0 * math.pi / 8.0)
    a0 = center - half_angle
    a1 = center + half_angle
    pts = [(r1*math.cos(a0), r1*math.sin(a0)), (r2*math.cos(a0), r2*math.sin(a0)), (r2*math.cos(a1), r2*math.sin(a1)), (r1*math.cos(a1), r1*math.sin(a1))]
    base_idx = i*4
    for j in range(4):
        p1 = pts[j]
        p2 = pts[(j+1)%4]
        open_sketch.addGeometry(Part.LineSegment(FreeCAD.Vector(p1[0], p1[1], 0.0), FreeCAD.Vector(p2[0], p2[1], 0.0)), False)
    for j in range(4):
        open_sketch.addConstraint(Sketcher.Constraint('Coincident', base_idx+j, 2, base_idx+((j+1)%4), 1))
open_pocket = body.newObject('PartDesign::Pocket','SpokeOpenings')
open_pocket.Profile = open_sketch
open_pocket.Length = 500.0
open_pocket.Midplane = True
open_pocket.Reversed = False
body.Tip = open_pocket
doc.recompute()
mount_sketch = body.newObject('Sketcher::SketchObject','MountingHolesSketch')
mount_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[5], '')]
mount_sketch.MapMode = 'FlatFace'
bolt_r = 105.0 / 2.0
hole_r = 10.2 / 2.0
for i in range(6):
    angle = i * (2.0 * math.pi / 6.0)
    cx = bolt_r * math.cos(angle)
    cy = bolt_r * math.sin(angle)
    mount_sketch.addGeometry(Part.Circle(FreeCAD.Vector(cx, cy, 0.0), FreeCAD.Vector(0.0, 0.0, 1.0), hole_r), False)
mount_pocket = body.newObject('PartDesign::Pocket','MountingHoles')
mount_pocket.Profile = mount_sketch
mount_pocket.Length = 500.0
mount_pocket.Midplane = True
mount_pocket.Reversed = False
body.Tip = mount_pocket
doc.recompute()
cb_sketch = body.newObject('Sketcher::SketchObject','CounterboreSketch')
cb_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[5], '')]
cb_sketch.MapMode = 'FlatFace'
cb_sketch.AttachmentOffset = FreeCAD.Placement(FreeCAD.Vector(-120.0, 0.0, 0.0), FreeCAD.Rotation())
cb_r = 13.5 / 2.0
for i in range(6):
    angle = i * (2.0 * math.pi / 6.0)
    cx = bolt_r * math.cos(angle)
    cy = bolt_r * math.sin(angle)
    cb_sketch.addGeometry(Part.Circle(FreeCAD.Vector(cx, cy, 0.0), FreeCAD.Vector(0.0, 0.0, 1.0), cb_r), False)
cb_pocket = body.newObject('PartDesign::Pocket','Counterbores')
cb_pocket.Profile = cb_sketch
cb_pocket.Length = 5.0
cb_pocket.Midplane = False
cb_pocket.Reversed = False
body.Tip = cb_pocket
doc.recompute()
doc.saveAs('/app/answer.FCStd')