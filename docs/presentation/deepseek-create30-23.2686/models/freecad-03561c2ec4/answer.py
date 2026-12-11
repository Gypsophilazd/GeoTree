import FreeCAD as App
import Part
import Sketcher
import math

doc = App.newDocument('answer')
body = doc.addObject('PartDesign::Body','Body')

pts = [
(0.0,-11.75),
(6.0,-11.75),
(6.0,28.25),
(10.0,28.25),
(26.58,30.75),
(27.08,34.25),
(36.15,35.25),
(36.50,35.40),
(47.85,46.75),
(57.00,49.75),
(57.00,54.75),
(69.50,54.75),
(69.50,59.75),
(60.00,60.75),
(60.00,101.75),
(60.00,102.75),
(69.50,102.75),
(69.50,107.75),
(57.00,108.75),
(57.00,112.75),
(57.00,115.75),
(20.00,117.27),
(20.00,118.75),
(17.00,127.75),
(17.00,155.75),
(6.00,155.75),
(6.00,188.25),
(0.0,188.25)
]

sketch = body.newObject('Sketcher::SketchObject','ProfileSketch')
sketch.Placement = App.Placement(App.Vector(0,0,0), App.Rotation(App.Vector(1,0,0), math.radians(90)))
for i in range(len(pts)):
    p1 = pts[i]
    p2 = pts[(i+1)%len(pts)]
    line = Part.LineSegment(App.Vector(p1[0], p1[1], 0), App.Vector(p2[0], p2[1], 0))
    sketch.addGeometry(line, False)

rev = body.newObject('PartDesign::Revolution','Revolution')
rev.Profile = sketch
rev.ReferenceAxis = (sketch, ['V_Axis'])
rev.Angle = 360.0
body.Tip = rev

holeSketch = body.newObject('Sketcher::SketchObject','HoleSketch')
for i in range(18):
    angle = i * 2.0 * math.pi / 18.0
    cx = 63.25 * math.cos(angle)
    cy = 63.25 * math.sin(angle)
    circ = Part.Circle(App.Vector(cx, cy, 0), App.Vector(0,0,1), 1.3)
    holeSketch.addGeometry(circ, False)

holePocket = body.newObject('PartDesign::Pocket','HolePocket')
holePocket.Profile = holeSketch
holePocket.Type = 1
holePocket.Length = 1000.0
body.Tip = holePocket

leftCutSketch = body.newObject('Sketcher::SketchObject','LeftCutoutSketch')
leftCutSketch.Placement = App.Placement(App.Vector(0,0,-11.75), App.Rotation(0,0,0))
for sign in [-1, 1]:
    x_outer = sign * 7.0
    x_inner = sign * 5.0
    y1 = -10.0
    y2 = 10.0
    rect = [(x_outer, y1), (x_inner, y1), (x_inner, y2), (x_outer, y2)]
    for j in range(4):
        p1 = rect[j]
        p2 = rect[(j+1)%4]
        line = Part.LineSegment(App.Vector(p1[0], p1[1], 0), App.Vector(p2[0], p2[1], 0))
        leftCutSketch.addGeometry(line, False)

leftPocket = body.newObject('PartDesign::Pocket','LeftCutoutPocket')
leftPocket.Profile = leftCutSketch
leftPocket.Type = 0
leftPocket.Length = 40.0
leftPocket.Reversed = False
body.Tip = leftPocket

rightCutSketch = body.newObject('Sketcher::SketchObject','RightCutoutSketch')
rightCutSketch.Placement = App.Placement(App.Vector(0,0,188.25), App.Rotation(0,0,0))
for sign in [-1, 1]:
    x_outer = sign * 7.0
    x_inner = sign * 5.0
    y1 = -5.14
    y2 = 5.14
    rect = [(x_outer, y1), (x_inner, y1), (x_inner, y2), (x_outer, y2)]
    for j in range(4):
        p1 = rect[j]
        p2 = rect[(j+1)%4]
        line = Part.LineSegment(App.Vector(p1[0], p1[1], 0), App.Vector(p2[0], p2[1], 0))
        rightCutSketch.addGeometry(line, False)

rightPocket = body.newObject('PartDesign::Pocket','RightCutoutPocket')
rightPocket.Profile = rightCutSketch
rightPocket.Type = 0
rightPocket.Length = 32.5
rightPocket.Reversed = True
body.Tip = rightPocket

doc.recompute()
doc.saveAs('/app/answer.FCStd')