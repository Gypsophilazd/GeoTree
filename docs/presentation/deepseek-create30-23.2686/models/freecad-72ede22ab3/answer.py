import FreeCAD, Part, Sketcher, math

doc = FreeCAD.newDocument('PulleyWheel')
body = doc.addObject('PartDesign::Body', 'Body')

sketch_wheel = body.newObject('Sketcher::SketchObject', 'WheelProfile')
r_bore = 12.5
r_hub = 20.0
r_outer = 97.5
y_hub_end = -55.0
y_bore_end = -70.0
y_rim_front = -80.0
y_rear = -95.0
r_iw_small = 65.77
r_iw_large = 73.77
r_rim_inner_small = 72.0
r_rim_inner_large = 80.0

pts = [
    (r_bore, 0.0),
    (r_hub, 0.0),
    (r_hub, y_hub_end),
    (r_iw_large, y_hub_end),
    (r_rim_inner_large, y_rim_front),
    (r_outer, y_rim_front),
    (r_outer, y_rear),
    (r_rim_inner_small, y_rear),
    (r_iw_small, y_bore_end),
    (r_bore, y_bore_end)
]
n = len(pts)
for i in range(n):
    p1 = pts[i]
    p2 = pts[(i+1)%n]
    geo = Part.LineSegment(FreeCAD.Vector(p1[0], p1[1], 0.0), FreeCAD.Vector(p2[0], p2[1], 0.0))
    sketch_wheel.addGeometry(geo, False)
for i in range(n):
    j = (i+1)%n
    sketch_wheel.addConstraint(Sketcher.Constraint('Coincident', i, 2, j, 1))

rev = body.newObject('PartDesign::Revolution', 'WheelRevolution')
rev.Profile = sketch_wheel
rev.ReferenceAxis = (sketch_wheel, ['V_Axis'])
rev.Angle = 360.0
rev.Midplane = False
rev.Reversed = False
rev.Solid = True

sketch_plate = body.newObject('Sketcher::SketchObject', 'MountingPlateProfile')
sketch_plate.Placement = FreeCAD.Placement(FreeCAD.Vector(0,0,0), FreeCAD.Rotation(FreeCAD.Vector(1,0,0), 90))

L = 25.0
H = 34.5
S = 47.5
Rl = 17.0
Rf = 13.0
X_ext = S - Rf
Z_fillet = Rl + Rf

sketch_plate.addGeometry(Part.LineSegment(FreeCAD.Vector(-L, H, 0), FreeCAD.Vector(L, H, 0)), False)
sketch_plate.addGeometry(Part.LineSegment(FreeCAD.Vector(L, H, 0), FreeCAD.Vector(X_ext, H, 0)), False)
sketch_plate.addGeometry(Part.LineSegment(FreeCAD.Vector(X_ext, H, 0), FreeCAD.Vector(X_ext, Z_fillet, 0)), False)
circ = Part.Circle(FreeCAD.Vector(S, Z_fillet, 0), FreeCAD.Vector(0,0,1), Rf)
sketch_plate.addGeometry(Part.ArcOfCircle(circ, math.pi, 1.5*math.pi), False)
circ = Part.Circle(FreeCAD.Vector(S, 0, 0), FreeCAD.Vector(0,0,1), Rl)
sketch_plate.addGeometry(Part.ArcOfCircle(circ, -0.5*math.pi, 0.5*math.pi), False)
circ = Part.Circle(FreeCAD.Vector(S, -Z_fillet, 0), FreeCAD.Vector(0,0,1), Rf)
sketch_plate.addGeometry(Part.ArcOfCircle(circ, 0.5*math.pi, math.pi), False)
sketch_plate.addGeometry(Part.LineSegment(FreeCAD.Vector(X_ext, -Z_fillet, 0), FreeCAD.Vector(X_ext, -H, 0)), False)
sketch_plate.addGeometry(Part.LineSegment(FreeCAD.Vector(X_ext, -H, 0), FreeCAD.Vector(L, -H, 0)), False)
sketch_plate.addGeometry(Part.LineSegment(FreeCAD.Vector(L, -H, 0), FreeCAD.Vector(-L, -H, 0)), False)
sketch_plate.addGeometry(Part.LineSegment(FreeCAD.Vector(-L, -H, 0), FreeCAD.Vector(-X_ext, -H, 0)), False)
sketch_plate.addGeometry(Part.LineSegment(FreeCAD.Vector(-X_ext, -H, 0), FreeCAD.Vector(-X_ext, -Z_fillet, 0)), False)
circ = Part.Circle(FreeCAD.Vector(-S, -Z_fillet, 0), FreeCAD.Vector(0,0,1), Rf)
sketch_plate.addGeometry(Part.ArcOfCircle(circ, 0.0, 0.5*math.pi), False)
circ = Part.Circle(FreeCAD.Vector(-S, 0, 0), FreeCAD.Vector(0,0,1), Rl)
sketch_plate.addGeometry(Part.ArcOfCircle(circ, 0.5*math.pi, 1.5*math.pi), False)
circ = Part.Circle(FreeCAD.Vector(-S, Z_fillet, 0), FreeCAD.Vector(0,0,1), Rf)
sketch_plate.addGeometry(Part.ArcOfCircle(circ, 1.5*math.pi, 2.0*math.pi), False)
sketch_plate.addGeometry(Part.LineSegment(FreeCAD.Vector(-X_ext, Z_fillet, 0), FreeCAD.Vector(-X_ext, H, 0)), False)
sketch_plate.addGeometry(Part.LineSegment(FreeCAD.Vector(-X_ext, H, 0), FreeCAD.Vector(-L, H, 0)), False)

circ = Part.Circle(FreeCAD.Vector(0,0,0), FreeCAD.Vector(0,0,1), r_bore)
sketch_plate.addGeometry(circ, False)
circ = Part.Circle(FreeCAD.Vector(S,0,0), FreeCAD.Vector(0,0,1), 7.5)
sketch_plate.addGeometry(circ, False)
circ = Part.Circle(FreeCAD.Vector(-S,0,0), FreeCAD.Vector(0,0,1), 7.5)
sketch_plate.addGeometry(circ, False)

sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 0, 2, 1, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 1, 2, 2, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 3, 2, 4, 2))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 4, 1, 5, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 5, 2, 6, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 6, 2, 7, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 7, 2, 8, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 8, 2, 9, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 9, 2, 10, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 10, 2, 11, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 11, 2, 12, 2))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 12, 1, 13, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 13, 2, 14, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 14, 2, 15, 1))
sketch_plate.addConstraint(Sketcher.Constraint('Coincident', 15, 2, 0, 1))

pad = body.newObject('PartDesign::Pad', 'MountingPlate')
pad.Profile = sketch_plate
pad.Length = 20.0
pad.Midplane = False
pad.Reversed = False
pad.Solid = True

body.Tip = pad
doc.recompute()
doc.saveAs('/app/answer.FCStd')