import FreeCAD, Part, Sketcher, math
doc = FreeCAD.newDocument('Bracket')
body = doc.addObject('PartDesign::Body', 'Body')
doc.recompute()
m = FreeCAD.Matrix()
m.A11 = 0.0
m.A12 = 0.0
m.A13 = 1.0
m.A21 = 1.0
m.A22 = 0.0
m.A23 = 0.0
m.A31 = 0.0
m.A32 = 1.0
m.A33 = 0.0
rot_yz = FreeCAD.Rotation(m)
pts1 = [(-25,0), (-25,10), (-21,10), (-17,6), (17,6), (21,10), (25,10), (25,0)]
sk1 = body.newObject('Sketcher::SketchObject', 'ChannelProfile')
sk1.Placement = FreeCAD.Placement(FreeCAD.Vector(-23.1,0,0), rot_yz)
n1 = len(pts1)
for i in range(n1):
    p1 = pts1[i]
    p2 = pts1[(i+1)%n1]
    sk1.addGeometry(Part.LineSegment(FreeCAD.Vector(p1[0], p1[1], 0), FreeCAD.Vector(p2[0], p2[1], 0)), False)
for i in range(n1):
    j = (i+1)%n1
    sk1.addConstraint(Sketcher.Constraint('Coincident', i, 2, j, 1))
pad1 = body.newObject('PartDesign::Pad', 'ChannelPad')
pad1.Profile = sk1
pad1.Length = 55.1
pad1.Type = 'Length'
pad1.Midplane = False
pad1.Reversed = False
body.Tip = pad1
doc.recompute()
pts2 = [(-25,0), (-25,40), (-21,44), (-21,10), (-17,6), (17,6), (21,10), (21,44), (25,40), (25,0)]
sk2 = body.newObject('Sketcher::SketchObject', 'JawProfile')
sk2.Placement = FreeCAD.Placement(FreeCAD.Vector(32.0,0,0), rot_yz)
n2 = len(pts2)
for i in range(n2):
    p1 = pts2[i]
    p2 = pts2[(i+1)%n2]
    sk2.addGeometry(Part.LineSegment(FreeCAD.Vector(p1[0], p1[1], 0), FreeCAD.Vector(p2[0], p2[1], 0)), False)
for i in range(n2):
    j = (i+1)%n2
    sk2.addConstraint(Sketcher.Constraint('Coincident', i, 2, j, 1))
pad2 = body.newObject('PartDesign::Pad', 'JawPad')
pad2.Profile = sk2
pad2.Length = 8.9
pad2.Type = 'Length'
pad2.Midplane = False
pad2.Reversed = False
body.Tip = pad2
doc.recompute()
sk3 = body.newObject('Sketcher::SketchObject', 'PivotHolesProfile')
sk3.Placement = FreeCAD.Placement(FreeCAD.Vector(0,0,0), FreeCAD.Rotation())
circles3 = [(4.45, 0, 1.6), (16.45, 0, 2.1), (-7.55, 0, 2.1), (4.45, 12, 2.1), (4.45, -12, 2.1)]
for c in circles3:
    sk3.addGeometry(Part.Circle(FreeCAD.Vector(c[0], c[1], 0), FreeCAD.Vector(0,0,1), c[2]), False)
pocket1 = body.newObject('PartDesign::Pocket', 'PivotHoles')
pocket1.Profile = sk3
pocket1.Type = 'ThroughAll'
pocket1.Reversed = False
body.Tip = pocket1
doc.recompute()
sk4 = body.newObject('Sketcher::SketchObject', 'JawHolesProfile')
sk4.Placement = FreeCAD.Placement(FreeCAD.Vector(32.0,0,0), rot_yz)
circles4 = [(-23, 35.25, 1.6), (-23, 18.75, 1.6), (23, 35.25, 1.6), (23, 18.75, 1.6)]
for c in circles4:
    sk4.addGeometry(Part.Circle(FreeCAD.Vector(c[0], c[1], 0), FreeCAD.Vector(0,0,1), c[2]), False)
pocket2 = body.newObject('PartDesign::Pocket', 'JawHoles')
pocket2.Profile = sk4
pocket2.Type = 'ThroughAll'
pocket2.Reversed = False
body.Tip = pocket2
doc.recompute()
doc.saveAs('/app/answer.FCStd')
