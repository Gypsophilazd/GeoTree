import FreeCAD, Part, Sketcher, math

doc = FreeCAD.newDocument('Answer')
body = doc.addObject('PartDesign::Body','Body')
doc.recompute()

sketch_profile = body.newObject('Sketcher::SketchObject','Sketch_Profile')
sketch_profile.Placement = FreeCAD.Placement(FreeCAD.Vector(0,0,0), FreeCAD.Rotation())
L = 34.5
H = 34.0
D = 29.0
f = 5.0
Sv = 5.0
Sh = 5.0
points = [(0.0,0.0),(L,0.0),(L,f),(L-Sh,f),(f,H-Sv),(f,H),(0.0,H)]
for i in range(len(points)):
    x1,y1 = points[i]
    x2,y2 = points[(i+1)%len(points)]
    sketch_profile.addGeometry(Part.LineSegment(FreeCAD.Vector(x1,y1,0), FreeCAD.Vector(x2,y2,0)), False)
for i in range(len(points)):
    sketch_profile.addConstraint(Sketcher.Constraint('Coincident', i, 1, (i+1)%len(points), 0))
doc.recompute()

pad = body.newObject('PartDesign::Pad','Pad_Main')
pad.Profile = sketch_profile
pad.Length = D
pad.Type = 0
pad.Reversed = False
pad.Midplane = False
doc.recompute()

sketch_left = body.newObject('Sketcher::SketchObject','Sketch_LeftSlot')
sketch_left.Placement = FreeCAD.Placement(FreeCAD.Vector(0,0,0), FreeCAD.Rotation(FreeCAD.Vector(1,1,1), 120))
cx = 17.0
cy = 14.5
Lslot = 16.0
r = 3.5
a = Lslot/2.0 - r
n = 32
pts = []
pts.append((cx - a, cy + r))
for i in range(n+1):
    ang = math.radians(90.0 - i*(180.0/n))
    pts.append((cx + a + r*math.cos(ang), cy + r*math.sin(ang)))
pts.append((cx - a, cy - r))
for i in range(1, n):
    ang = math.radians(270.0 - i*(180.0/n))
    pts.append((cx - a + r*math.cos(ang), cy + r*math.sin(ang)))
N = len(pts)
for i in range(N):
    x1,y1 = pts[i]
    x2,y2 = pts[(i+1)%N]
    sketch_left.addGeometry(Part.LineSegment(FreeCAD.Vector(x1,y1,0), FreeCAD.Vector(x2,y2,0)), False)
for i in range(N):
    sketch_left.addConstraint(Sketcher.Constraint('Coincident', i, 1, (i+1)%N, 0))
doc.recompute()

pocket_left = body.newObject('PartDesign::Pocket','Pocket_LeftSlot')
pocket_left.Profile = sketch_left
pocket_left.Type = 0
pocket_left.Length = 60.0
pocket_left.Midplane = True
pocket_left.Reversed = False
doc.recompute()

sketch_top = body.newObject('Sketcher::SketchObject','Sketch_TopSlot')
sketch_top.Placement = FreeCAD.Placement(FreeCAD.Vector(0,5,0), FreeCAD.Rotation(FreeCAD.Vector(1,0,0), 90))
cx = 17.0
cy = 14.5
Lslot = 16.0
r = 3.5
a = Lslot/2.0 - r
n = 32
pts2 = []
pts2.append((cx - a, cy + r))
for i in range(n+1):
    ang = math.radians(90.0 - i*(180.0/n))
    pts2.append((cx + a + r*math.cos(ang), cy + r*math.sin(ang)))
pts2.append((cx - a, cy - r))
for i in range(1, n):
    ang = math.radians(270.0 - i*(180.0/n))
    pts2.append((cx - a + r*math.cos(ang), cy + r*math.sin(ang)))
N2 = len(pts2)
for i in range(N2):
    x1,y1 = pts2[i]
    x2,y2 = pts2[(i+1)%N2]
    sketch_top.addGeometry(Part.LineSegment(FreeCAD.Vector(x1,y1,0), FreeCAD.Vector(x2,y2,0)), False)
for i in range(N2):
    sketch_top.addConstraint(Sketcher.Constraint('Coincident', i, 1, (i+1)%N2, 0))
doc.recompute()

pocket_top = body.newObject('PartDesign::Pocket','Pocket_TopSlot')
pocket_top.Profile = sketch_top
pocket_top.Type = 0
pocket_top.Length = 60.0
pocket_top.Midplane = True
pocket_top.Reversed = False
doc.recompute()

sketch_bottom = body.newObject('Sketcher::SketchObject','Sketch_BottomRecess')
sketch_bottom.Placement = FreeCAD.Placement(FreeCAD.Vector(0,0,0), FreeCAD.Rotation(FreeCAD.Vector(1,0,0), 90))
x1 = 4.0
x2 = 34.5
y1 = 3.0
y2 = 26.0
sketch_bottom.addGeometry(Part.LineSegment(FreeCAD.Vector(x1,y1,0), FreeCAD.Vector(x2,y1,0)), False)
sketch_bottom.addGeometry(Part.LineSegment(FreeCAD.Vector(x2,y1,0), FreeCAD.Vector(x2,y2,0)), False)
sketch_bottom.addGeometry(Part.LineSegment(FreeCAD.Vector(x2,y2,0), FreeCAD.Vector(x1,y2,0)), False)
sketch_bottom.addGeometry(Part.LineSegment(FreeCAD.Vector(x1,y2,0), FreeCAD.Vector(x1,y1,0)), False)
for i in range(4):
    sketch_bottom.addConstraint(Sketcher.Constraint('Coincident', i, 1, (i+1)%4, 0))
doc.recompute()

pocket_bottom = body.newObject('PartDesign::Pocket','Pocket_BottomRecess')
pocket_bottom.Profile = sketch_bottom
pocket_bottom.Type = 0
pocket_bottom.Length = 31.0
pocket_bottom.Midplane = False
pocket_bottom.Reversed = True
doc.recompute()

doc.recompute()
doc.saveAs('/app/answer.FCStd')