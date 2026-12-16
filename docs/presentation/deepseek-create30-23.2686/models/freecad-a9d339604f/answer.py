import FreeCAD as App
import Part
import Sketcher
import math

doc = App.newDocument('answer')
body = doc.addObject('PartDesign::Body','Body')
body.Label = 'ConnectorBody'

a = 31.8198052
flat = 36.8198052
half_flat = 26.2296352
R = 7.5

profiles = []
for i in range(2):
    z = 0.0
    if i == 1:
        z = 10.0
    sk = body.newObject('Sketcher::SketchObject','RearProfile_' + str(i))
    sk.Placement = App.Placement(App.Vector(0,0,z), App.Rotation())
    sk.addGeometry(Part.LineSegment(App.Vector(-half_flat,-flat,0), App.Vector(half_flat,-flat,0)))
    c = App.Vector(a,-a,0)
    st = math.atan2(-flat + a, half_flat - a)
    en = math.atan2(-half_flat + a, flat - a)
    if en < st:
        en = en + 2 * math.pi
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(c,App.Vector(0,0,1),R),st,en))
    sk.addGeometry(Part.LineSegment(App.Vector(flat,-half_flat,0), App.Vector(flat,half_flat,0)))
    c = App.Vector(a,a,0)
    st = math.atan2(half_flat - a, flat - a)
    en = math.atan2(flat - a, half_flat - a)
    if en < st:
        en = en + 2 * math.pi
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(c,App.Vector(0,0,1),R),st,en))
    sk.addGeometry(Part.LineSegment(App.Vector(half_flat,flat,0), App.Vector(-half_flat,flat,0)))
    c = App.Vector(-a,a,0)
    st = math.atan2(flat - a, -half_flat + a)
    en = math.atan2(half_flat - a, -flat + a)
    if en < st:
        en = en + 2 * math.pi
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(c,App.Vector(0,0,1),R),st,en))
    sk.addGeometry(Part.LineSegment(App.Vector(-flat,half_flat,0), App.Vector(-flat,-half_flat,0)))
    c = App.Vector(-a,-a,0)
    st = math.atan2(-half_flat + a, -flat + a)
    en = math.atan2(-flat + a, -half_flat + a)
    if en < st:
        en = en + 2 * math.pi
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(c,App.Vector(0,0,1),R),st,en))
    profiles.append(sk)

skc = body.newObject('Sketcher::SketchObject','CircularProfile')
skc.Placement = App.Placement(App.Vector(0,0,52.52), App.Rotation())
skc.addGeometry(Part.Circle(App.Vector(0,0,0), App.Vector(0,0,1), 30.0), False)

loft = body.newObject('PartDesign::AdditiveLoft','HousingLoft')
loft.Profile = profiles[0]
loft.Sections = [profiles[1], skc]
loft.Ruled = False

w = 24.5
h = 31.5
sk = body.newObject('Sketcher::SketchObject','EndOpeningSketch')
sk.Placement = App.Placement(App.Vector(0,0,0), App.Rotation())
x1 = -w * 0.5
y1 = -h * 0.5
x2 = w * 0.5
y2 = h * 0.5
sk.addGeometry(Part.LineSegment(App.Vector(x1,y1,0), App.Vector(x2,y1,0)))
sk.addGeometry(Part.LineSegment(App.Vector(x2,y1,0), App.Vector(x2,y2,0)))
sk.addGeometry(Part.LineSegment(App.Vector(x2,y2,0), App.Vector(x1,y2,0)))
sk.addGeometry(Part.LineSegment(App.Vector(x1,y2,0), App.Vector(x1,y1,0)))
p = body.newObject('PartDesign::Pocket','EndOpening')
p.Profile = sk
p.Length = 200.0
p.Midplane = True

z_mid = 52.52 * 0.5
z_center = z_mid - 0.225
y_center = -28.0
w = 24.05
h = 30.0
sk = body.newObject('Sketcher::SketchObject','LowerSideOpeningSketch')
rot = App.Rotation(App.Vector(0,1,0), 90)
sk.Placement = App.Placement(App.Vector(0,0,0), rot)
u = -z_center
v = y_center
x1 = u - w * 0.5
x2 = u + w * 0.5
y1 = v - h * 0.5
y2 = v + h * 0.5
sk.addGeometry(Part.LineSegment(App.Vector(x1,y1,0), App.Vector(x2,y1,0)))
sk.addGeometry(Part.LineSegment(App.Vector(x2,y1,0), App.Vector(x2,y2,0)))
sk.addGeometry(Part.LineSegment(App.Vector(x2,y2,0), App.Vector(x1,y2,0)))
sk.addGeometry(Part.LineSegment(App.Vector(x1,y2,0), App.Vector(x1,y1,0)))
p = body.newObject('PartDesign::Pocket','LowerSideOpening')
p.Profile = sk
p.Length = 200.0
p.Midplane = True

sk = body.newObject('Sketcher::SketchObject','TaperedSideOpeningSketch')
rot = App.Rotation(App.Vector(1,0,0), -90)
sk.Placement = App.Placement(App.Vector(0,0,0), rot)
p1 = App.Vector(-15.0, -10.0, 0)
p2 = App.Vector(15.0, -10.0, 0)
p3 = App.Vector(12.5, -25.0, 0)
p4 = App.Vector(-12.5, -25.0, 0)
sk.addGeometry(Part.LineSegment(p1,p2))
sk.addGeometry(Part.LineSegment(p2,p3))
sk.addGeometry(Part.LineSegment(p3,p4))
sk.addGeometry(Part.LineSegment(p4,p1))
p = body.newObject('PartDesign::Pocket','TaperedSideOpening')
p.Profile = sk
p.Length = 200.0
p.Midplane = True

sk = body.newObject('Sketcher::SketchObject','SideFastenerThroughSketch')
rot = App.Rotation(App.Vector(0,1,0), 90)
sk.Placement = App.Placement(App.Vector(0,0,0), rot)
r = 3.7 * 0.5
sk.addGeometry(Part.Circle(App.Vector(-34.52, 12.0, 0), App.Vector(0,0,1), r), False)
sk.addGeometry(Part.Circle(App.Vector(-34.52, -12.0, 0), App.Vector(0,0,1), r), False)
p = body.newObject('PartDesign::Pocket','SideFastenerThrough')
p.Profile = sk
p.Length = 200.0
p.Midplane = True

sk = body.newObject('Sketcher::SketchObject','SideCounterboreSketch')
rot = App.Rotation(App.Vector(0,1,0), -90)
sk.Placement = App.Placement(App.Vector(33.0,0,0), rot)
r = 7.0 * 0.5
sk.addGeometry(Part.Circle(App.Vector(34.52, 12.0, 0), App.Vector(0,0,1), r), False)
sk.addGeometry(Part.Circle(App.Vector(34.52, -12.0, 0), App.Vector(0,0,1), r), False)
p = body.newObject('PartDesign::Pocket','SideCounterbore')
p.Profile = sk
p.Length = 21.0
p.Midplane = False
p.Reversed = True

sk = body.newObject('Sketcher::SketchObject','CornerThroughSketch')
sk.Placement = App.Placement(App.Vector(0,0,0), App.Rotation())
r = 5.0 * 0.5
sk.addGeometry(Part.Circle(App.Vector(a,a,0), App.Vector(0,0,1), r), False)
sk.addGeometry(Part.Circle(App.Vector(-a,a,0), App.Vector(0,0,1), r), False)
sk.addGeometry(Part.Circle(App.Vector(-a,-a,0), App.Vector(0,0,1), r), False)
sk.addGeometry(Part.Circle(App.Vector(a,-a,0), App.Vector(0,0,1), r), False)
p = body.newObject('PartDesign::Pocket','CornerThroughHoles')
p.Profile = sk
p.Length = 22.6
p.Midplane = False
p.Reversed = True

sk = body.newObject('Sketcher::SketchObject','CornerCounterboreSketch')
sk.Placement = App.Placement(App.Vector(0,0,0), App.Rotation())
r = 8.5 * 0.5
sk.addGeometry(Part.Circle(App.Vector(a,a,0), App.Vector(0,0,1), r), False)
sk.addGeometry(Part.Circle(App.Vector(-a,a,0), App.Vector(0,0,1), r), False)
sk.addGeometry(Part.Circle(App.Vector(-a,-a,0), App.Vector(0,0,1), r), False)
sk.addGeometry(Part.Circle(App.Vector(a,-a,0), App.Vector(0,0,1), r), False)
p = body.newObject('PartDesign::Pocket','CornerCounterbores')
p.Profile = sk
p.Length = 12.52
p.Midplane = False
p.Reversed = True

doc.recompute()
doc.saveAs('/app/answer.FCStd')
