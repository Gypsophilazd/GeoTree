import FreeCAD as App
import Part
import Sketcher
import math

doc = App.newDocument('answer')
body = doc.addObject('PartDesign::Body','Body')

main = body.newObject('PartDesign::AdditiveCylinder','MainBody')
main.Radius = 40.0
main.Height = 130.0
main.Placement = App.Placement(App.Vector(0,0,-65), App.Rotation())
body.Tip = main

rebate = body.newObject('PartDesign::SubtractiveCylinder','TopRebateOuter')
rebate.Radius = 44.9468541
rebate.Height = 10.0
rebate.Placement = App.Placement(App.Vector(0,0,55), App.Rotation())
rebate.BaseFeature = main
body.Tip = rebate

boss = body.newObject('PartDesign::AdditiveCylinder','TopBoss')
boss.Radius = 35.0
boss.Height = 10.0
boss.Placement = App.Placement(App.Vector(0,0,55), App.Rotation())
boss.BaseFeature = rebate
body.Tip = boss

bore = body.newObject('PartDesign::SubtractiveCylinder','CenterBore')
bore.Radius = 10.0
bore.Height = 31.0
bore.Placement = App.Placement(App.Vector(0,0,34), App.Rotation())
bore.BaseFeature = boss
body.Tip = bore

right = body.newObject('PartDesign::SubtractiveBox','RightRelief')
right.Length = 31.1513256
right.Width = 93.7870873
right.Height = 80.0
right.Placement = App.Placement(App.Vector(12.5, -47.3680146, -65), App.Rotation())
right.BaseFeature = bore
body.Tip = right

left = body.newObject('PartDesign::SubtractiveBox','LeftRelief')
left.Length = 30.8350117
left.Width = 92.3636746
left.Height = 80.0
left.Placement = App.Placement(App.Vector(-43.3350117, -46.7353867, -65), App.Rotation())
left.BaseFeature = right
body.Tip = left

sketch = body.newObject('Sketcher::SketchObject','ArcReliefSketch')
sketch.Placement = App.Placement(App.Vector(0,0,0), App.Rotation(App.Vector(0,1,0), -90))

y0 = 40.0
x0 = -17.5
x3 = 67.6634428
cx = 36.8323195
cy = -14.4165172
R = 28.1676805
a_start = math.radians(-65.2655325)
a_end = math.radians(68.268198)
Dx = cx + R * math.cos(a_start)
Dy = cy + R * math.sin(a_start)
Bx = cx + R * math.cos(a_end)
By = cy + R * math.sin(a_end)
Ax = x0
Ay = y0
Ex = x3
Ey = -y0
Fx = x3
Fy = y0

sketch.addGeometry(Part.LineSegment(App.Vector(Ax, Ay, 0), App.Vector(Bx, By, 0)))
circle = Part.Circle(App.Vector(cx, cy, 0), App.Vector(0,0,1), R)
arc = Part.ArcOfCircle(circle, a_start, a_end)
sketch.addGeometry(arc)
sketch.addGeometry(Part.LineSegment(App.Vector(Dx, Dy, 0), App.Vector(Ex, Ey, 0)))
sketch.addGeometry(Part.LineSegment(App.Vector(Ex, Ey, 0), App.Vector(Fx, Fy, 0)))
sketch.addGeometry(Part.LineSegment(App.Vector(Fx, Fy, 0), App.Vector(Ax, Ay, 0)))

sketch.addConstraint(Sketcher.Constraint('Coincident', 0, 2, 1, 2))
sketch.addConstraint(Sketcher.Constraint('Coincident', 1, 1, 2, 1))
sketch.addConstraint(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
sketch.addConstraint(Sketcher.Constraint('Coincident', 3, 2, 4, 1))
sketch.addConstraint(Sketcher.Constraint('Coincident', 4, 2, 0, 1))

pocket = body.newObject('PartDesign::Pocket','ArcReliefPocket')
pocket.Profile = sketch
pocket.Length = 78.0
pocket.Midplane = True
pocket.BaseFeature = left
body.Tip = pocket

doc.recompute()
doc.saveAs('/app/answer.FCStd')