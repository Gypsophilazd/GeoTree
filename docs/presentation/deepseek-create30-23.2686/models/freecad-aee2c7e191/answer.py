import FreeCAD, Part, Sketcher, math
doc = FreeCAD.newDocument('RoutingClamp')
body = doc.addObject('PartDesign::Body','Body')
body.Label = 'RoutingClampBody'
H = 11.1
W = 31.0
r = 2.22
thick = 12.0
tab_ext = 2.0
tab_h = 4.0
tab_outer = W + tab_ext
sk = body.newObject('Sketcher::SketchObject','MainProfile')
sk.Placement.Base = FreeCAD.Vector(0,0,0)
sk.MapMode = 'Deactivated'
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(0,0,0), FreeCAD.Vector(tab_outer,0,0)), False)
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(tab_outer,0,0), FreeCAD.Vector(tab_outer,tab_h,0)), False)
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(tab_outer,tab_h,0), FreeCAD.Vector(W,tab_h,0)), False)
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(W,tab_h,0), FreeCAD.Vector(W,H-r,0)), False)
arcR = Part.ArcOfCircle(Part.Circle(FreeCAD.Vector(W-r,H-r,0), FreeCAD.Vector(0,0,1), r), 0, math.pi/2)
sk.addGeometry(arcR, False)
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(W-r,H,0), FreeCAD.Vector(r,H,0)), False)
arcL = Part.ArcOfCircle(Part.Circle(FreeCAD.Vector(r,H-r,0), FreeCAD.Vector(0,0,1), r), math.pi/2, math.pi)
sk.addGeometry(arcL, False)
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(0,H-r,0), FreeCAD.Vector(0,0,0)), False)
for i in range(8):
    j = (i+1)%8
    sk.addConstraint(Sketcher.Constraint('Coincident', i, 2, j, 1))
pad = body.newObject('PartDesign::Pad','MainPad')
pad.Profile = sk
pad.Length = thick
pad.Midplane = False
pad.Reversed = False
pad.BaseFeature = None
body.Tip = pad
spacing = 18.0
rad = 3.2/2.0
cx1 = W/2.0 - spacing/2.0
cx2 = W/2.0 + spacing/2.0
for cx in [cx1, cx2]:
    cut = body.newObject('PartDesign::SubtractiveCylinder','RoutingChannel')
    cut.BaseFeature = body.Tip
    cut.Radius = rad
    cut.Height = thick + 2.0
    cut.Placement.Base = FreeCAD.Vector(cx, 0.0, -1.0)
    body.Tip = cut
bore_y = 5.0
rear = body.newObject('PartDesign::SubtractiveCylinder','RearBore')
rear.BaseFeature = body.Tip
rear.Radius = 6.8/2.0
rear.Height = 9.1
rear.Placement.Base = FreeCAD.Vector(W/2.0, bore_y, -0.01)
body.Tip = rear
front = body.newObject('PartDesign::SubtractiveCylinder','FrontBore')
front.BaseFeature = body.Tip
front.Radius = 7.0/2.0
front.Height = 3.1
front.Placement.Base = FreeCAD.Vector(W/2.0, bore_y, 8.9)
body.Tip = front
ts = body.newObject('Sketcher::SketchObject','TabSlots')
ts.Placement.Base = FreeCAD.Vector(0,0,0)
ts.MapMode = 'Deactivated'
tri_pts = [(31.2,4.0), (31.6,4.0), (31.2,2.0)]
for i in range(3):
    p1 = tri_pts[i]
    p2 = tri_pts[(i+1)%3]
    ts.addGeometry(Part.LineSegment(FreeCAD.Vector(p1[0],p1[1],0), FreeCAD.Vector(p2[0],p2[1],0)), False)
hg_pts = [(32.1,4.0), (32.9,4.0), (32.5,2.0), (32.1,2.0)]
for i in range(4):
    p1 = hg_pts[i]
    p2 = hg_pts[(i+1)%4]
    ts.addGeometry(Part.LineSegment(FreeCAD.Vector(p1[0],p1[1],0), FreeCAD.Vector(p2[0],p2[1],0)), False)
ts.addConstraint(Sketcher.Constraint('Coincident',0,2,1,1))
ts.addConstraint(Sketcher.Constraint('Coincident',1,2,2,1))
ts.addConstraint(Sketcher.Constraint('Coincident',2,2,0,1))
for i in range(4):
    a = 3+i
    b = 3+((i+1)%4)
    ts.addConstraint(Sketcher.Constraint('Coincident', a, 2, b, 1))
pocket = body.newObject('PartDesign::Pocket','TabSlotPocket')
pocket.Profile = ts
pocket.Length = 20.0
pocket.BaseFeature = body.Tip
body.Tip = pocket
for i in range(2):
    for j in range(2):
        cx = W/2.0 - 5.0 + i * 10.0
        cy = H/2.0 - 3.0 + j * 6.0
        sc = body.newObject('PartDesign::SubtractiveBox','SideCutout')
        sc.BaseFeature = body.Tip
        sc.Length = 2.02
        sc.Width = 1.9
        sc.Height = 2.0
        sc.Placement.Base = FreeCAD.Vector(cx - 2.02/2.0, cy - 1.9/2.0, thick - 2.0)
        body.Tip = sc
doc.recompute()
doc.saveAs("/app/answer.FCStd")
