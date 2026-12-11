import FreeCAD, Part, Sketcher, math

doc = FreeCAD.newDocument('Answer')
body = doc.addObject('PartDesign::Body', 'Body')
doc.recompute()

pts = [
(-835.0, -450.0),
(-765.0, -450.0),
(-765.0, 380.0),
(765.0, 380.0),
(765.0, -450.0),
(835.0, -450.0),
(835.0, 380.0),
(1500.0, 380.0),
(1500.0, 450.0),
(-1500.0, 450.0),
(-1500.0, 380.0),
(-835.0, 380.0)
]
baseSketch = body.newObject('Sketcher::SketchObject', 'BaseProfileSketch')
for i in range(len(pts)):
    p1 = FreeCAD.Vector(pts[i][0], pts[i][1], 0.0)
    p2 = FreeCAD.Vector(pts[(i+1)%len(pts)][0], pts[(i+1)%len(pts)][1], 0.0)
    baseSketch.addGeometry(Part.LineSegment(p1, p2), False)
for i in range(len(pts)):
    j = (i+1)%len(pts)
    baseSketch.addConstraint(Sketcher.Constraint('Coincident', i, 2, j, 1))
doc.recompute()

basePad = body.newObject('PartDesign::Pad', 'BasePad')
basePad.Profile = baseSketch
basePad.Length = 80.0
basePad.Reversed = False
body.Tip = basePad
doc.recompute()

mountSketch = body.newObject('Sketcher::SketchObject', 'MountingHoleSketch')
mountSketch.Placement = FreeCAD.Placement(FreeCAD.Vector(0.0, 375.0, 0.0), FreeCAD.Rotation(FreeCAD.Vector(1.0, 0.0, 0.0), -90.0))
mountXs = [-815.0, -785.0, 785.0, 815.0]
for x in mountXs:
    mountSketch.addGeometry(Part.Circle(FreeCAD.Vector(x, -40.0, 0.0), FreeCAD.Vector(0.0, 0.0, 1.0), 5.0), False)
body.Tip = basePad
doc.recompute()
mountPocket = body.newObject('PartDesign::Pocket', 'MountingHolePocket')
mountPocket.Profile = mountSketch
mountPocket.Length = 20.0
mountPocket.Reversed = False
body.Tip = mountPocket
doc.recompute()

deepSketch = body.newObject('Sketcher::SketchObject', 'DeepHoleSketch')
deepSketch.Placement = FreeCAD.Placement(FreeCAD.Vector(835.0, 0.0, 0.0), FreeCAD.Rotation(FreeCAD.Vector(0.0, 1.0, 0.0), -90.0))
deepYs = [-160.0, -190.0]
for y in deepYs:
    deepSketch.addGeometry(Part.Circle(FreeCAD.Vector(25.0, y, 0.0), FreeCAD.Vector(0.0, 0.0, 1.0), 5.0), False)
body.Tip = mountPocket
doc.recompute()
deepPocket = body.newObject('PartDesign::Pocket', 'DeepHolePocket')
deepPocket.Profile = deepSketch
deepPocket.Length = 2333.0
deepPocket.Reversed = False
body.Tip = deepPocket
doc.recompute()

bossSketch = body.newObject('Sketcher::SketchObject', 'SupportBossSketch')
for i in range(12):
    x = 1445.0 + i * (-1.0) * 263.0
    bossSketch.addGeometry(Part.Circle(FreeCAD.Vector(x, 415.0, 0.0), FreeCAD.Vector(0.0, 0.0, 1.0), 10.0), False)
body.Tip = deepPocket
doc.recompute()
bossPad = body.newObject('PartDesign::Pad', 'SupportBossPad')
bossPad.Profile = bossSketch
bossPad.Length = 50.0
bossPad.Reversed = True
body.Tip = bossPad
doc.recompute()

endSketch = body.newObject('Sketcher::SketchObject', 'EndBossSketch')
endSketch.Placement = FreeCAD.Placement(FreeCAD.Vector(0.0, -450.0, 0.0), FreeCAD.Rotation(FreeCAD.Vector(1.0, 0.0, 0.0), 90.0))
endXs = [-799.2678421, 799.2678421]
for x in endXs:
    endSketch.addGeometry(Part.Circle(FreeCAD.Vector(x, 34.2678421, 0.0), FreeCAD.Vector(0.0, 0.0, 1.0), 10.0), False)
body.Tip = bossPad
doc.recompute()
endPad = body.newObject('PartDesign::Pad', 'EndBossPad')
endPad.Profile = endSketch
endPad.Length = 10.0
endPad.Reversed = False
body.Tip = endPad
doc.recompute()

doc.saveAs('/app/answer.FCStd')
