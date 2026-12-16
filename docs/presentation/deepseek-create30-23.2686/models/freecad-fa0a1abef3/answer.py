import FreeCAD as App
import Part
import Sketcher
import math

doc = App.newDocument('answer')
body = doc.addObject('PartDesign::Body','Body')
doc.recompute()

base_sketch = body.newObject('Sketcher::SketchObject','BaseSketch')
base_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[3],'')]
base_sketch.MapMode = 'FlatFace'
pts = [App.Vector(-37.5,-22.5,0), App.Vector(37.5,-22.5,0), App.Vector(37.5,22.5,0), App.Vector(-37.5,22.5,0)]
for i in range(4):
    base_sketch.addGeometry(Part.LineSegment(pts[i], pts[(i+1)%4]), False)
for i in range(4):
    base_sketch.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i+1)%4, 1))
base_pad = body.newObject('PartDesign::Pad','ConnectorBody')
base_pad.Profile = base_sketch
base_pad.Length = 12.0
base_pad.Midplane = True
doc.recompute()

clevis_sketch = body.newObject('Sketcher::SketchObject','ClevisSketch')
clevis_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[3],'')]
clevis_sketch.MapMode = 'FlatFace'
clevis_sketch.AttachmentOffset = App.Placement(App.Vector(0,0,-14), App.Rotation())
clevis_sketch.addGeometry(Part.Circle(App.Vector(37.5,0,0), App.Vector(0,0,1), 22.5), False)
clevis_sketch.addGeometry(Part.Circle(App.Vector(37.5,0,0), App.Vector(0,0,1), 12.5), False)
clevis_pad = body.newObject('PartDesign::Pad','ClevisBody')
clevis_pad.Profile = clevis_sketch
clevis_pad.Length = 50.0
clevis_pad.Midplane = False
doc.recompute()

fork_sketch = body.newObject('Sketcher::SketchObject','ForkSketch')
fork_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[3],'')]
fork_sketch.MapMode = 'FlatFace'
fork_sketch.addGeometry(Part.Circle(App.Vector(-22.5,0,0), App.Vector(0,0,1), 17.5), False)
fork_pad = body.newObject('PartDesign::Pad','ForkBody')
fork_pad.Profile = fork_sketch
fork_pad.Length = 8.0
fork_pad.Midplane = False
doc.recompute()

arm_sketch = body.newObject('Sketcher::SketchObject','ArmSketch')
arm_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[4],'')]
arm_sketch.MapMode = 'FlatFace'
p1 = App.Vector(52.9513389, -11.0, 0)
p2 = App.Vector(99.6709775, -11.0, 0)
p3 = App.Vector(99.6709775, 29.0, 0)
p4 = App.Vector(52.9513389, 29.0, 0)
mid = App.Vector(119.6709775, 9.0, 0)
arm_sketch.addGeometry(Part.LineSegment(p1, p2), False)
arm_sketch.addGeometry(Part.Arc(p2, mid, p3), False)
arm_sketch.addGeometry(Part.LineSegment(p3, p4), False)
arm_sketch.addGeometry(Part.LineSegment(p4, p1), False)
arm_sketch.addConstraint(Sketcher.Constraint('Coincident', 0, 2, 1, 1))
arm_sketch.addConstraint(Sketcher.Constraint('Coincident', 1, 2, 2, 1))
arm_sketch.addConstraint(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
arm_sketch.addConstraint(Sketcher.Constraint('Coincident', 3, 2, 0, 1))
arm_pad = body.newObject('PartDesign::Pad','ArmBody')
arm_pad.Profile = arm_sketch
arm_pad.Length = 45.0
arm_pad.Midplane = True
doc.recompute()

gap_sketch = body.newObject('Sketcher::SketchObject','ClevisGapSketch')
gap_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[3],'')]
gap_sketch.MapMode = 'FlatFace'
gpts = [App.Vector(37.5,-2.5,0), App.Vector(60.0,-2.5,0), App.Vector(60.0,2.5,0), App.Vector(37.5,2.5,0)]
for i in range(4):
    gap_sketch.addGeometry(Part.LineSegment(gpts[i], gpts[(i+1)%4]), False)
for i in range(4):
    gap_sketch.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i+1)%4, 1))
gap_pocket = body.newObject('PartDesign::Pocket','ClevisGap')
gap_pocket.Profile = gap_sketch
gap_pocket.Length = 100.0
gap_pocket.Midplane = True
doc.recompute()

pin_sketch = body.newObject('Sketcher::SketchObject','ClevisPinSketch')
pin_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[3],'')]
pin_sketch.MapMode = 'FlatFace'
pin_sketch.AttachmentOffset = App.Placement(App.Vector(0,0,36), App.Rotation())
pin_sketch.addGeometry(Part.Circle(App.Vector(37.5,0,0), App.Vector(0,0,1), 12.5), False)
pin_pocket = body.newObject('PartDesign::Pocket','ClevisPinHole')
pin_pocket.Profile = pin_sketch
pin_pocket.Length = 34.5
pin_pocket.Reversed = True
pin_pocket.Midplane = False
doc.recompute()

fork_hole_sketch = body.newObject('Sketcher::SketchObject','ForkHoleSketch')
fork_hole_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[3],'')]
fork_hole_sketch.MapMode = 'FlatFace'
fork_hole_sketch.AttachmentOffset = App.Placement(App.Vector(0,0,8), App.Rotation())
fork_hole_sketch.addGeometry(Part.Circle(App.Vector(-22.5,0,0), App.Vector(0,0,1), 7.5), False)
fork_hole_pocket = body.newObject('PartDesign::Pocket','ForkHole')
fork_hole_pocket.Profile = fork_hole_sketch
fork_hole_pocket.Length = 34.5
fork_hole_pocket.Reversed = True
fork_hole_pocket.Midplane = False
doc.recompute()

fork_slot_sketch = body.newObject('Sketcher::SketchObject','ForkSlotSketch')
fork_slot_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[3],'')]
fork_slot_sketch.MapMode = 'FlatFace'
fpts = [App.Vector(-40.0,-7.5,0), App.Vector(-22.5,-7.5,0), App.Vector(-22.5,7.5,0), App.Vector(-40.0,7.5,0)]
for i in range(4):
    fork_slot_sketch.addGeometry(Part.LineSegment(fpts[i], fpts[(i+1)%4]), False)
for i in range(4):
    fork_slot_sketch.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i+1)%4, 1))
fork_slot_pocket = body.newObject('PartDesign::Pocket','ForkSlot')
fork_slot_pocket.Profile = fork_slot_sketch
fork_slot_pocket.Length = 100.0
fork_slot_pocket.Midplane = True
doc.recompute()

arm_pin_sketch = body.newObject('Sketcher::SketchObject','ArmPinSketch')
arm_pin_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[4],'')]
arm_pin_sketch.MapMode = 'FlatFace'
arm_pin_sketch.addGeometry(Part.Circle(App.Vector(99.6709775,9.0,0), App.Vector(0,0,1), 7.5), False)
arm_pin_pocket = body.newObject('PartDesign::Pocket','ArmPinHole')
arm_pin_pocket.Profile = arm_pin_sketch
arm_pin_pocket.Length = 50.0
arm_pin_pocket.Midplane = True
doc.recompute()

slot_sketch = body.newObject('Sketcher::SketchObject','ReliefSlotsSketch')
slot_sketch.AttachmentSupport = [(body.Origin.OriginFeatures[3],'')]
slot_sketch.MapMode = 'FlatFace'
rects = [(-2.71, 2.5), (16.3556146, 23.3156146), (-26.4156146, -16.3556146)]
xends = [127.8313389, 125.2013389, 126.7513389]
for i in range(3):
    y0 = rects[i][0]
    y1 = rects[i][1]
    x0 = 52.9513389
    x1 = xends[i]
    pts = [App.Vector(x0,y0,0), App.Vector(x1,y0,0), App.Vector(x1,y1,0), App.Vector(x0,y1,0)]
    base_idx = i * 4
    for j in range(4):
        slot_sketch.addGeometry(Part.LineSegment(pts[j], pts[(j+1)%4]), False)
    for j in range(4):
        slot_sketch.addConstraint(Sketcher.Constraint('Coincident', base_idx+j, 2, base_idx+(j+1)%4, 1))
slot_pocket = body.newObject('PartDesign::Pocket','ReliefSlots')
slot_pocket.Profile = slot_sketch
slot_pocket.Length = 73.6
slot_pocket.Midplane = True
doc.recompute()

doc.recompute()
doc.saveAs('/app/answer.FCStd')