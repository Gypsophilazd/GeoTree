import FreeCAD as App
import Part
import Sketcher
import math

doc = App.newDocument()
body = doc.addObject('PartDesign::Body','Body')

W = 32.36
x0 = -81.93
y0 = 47.38
L = 57.0
t_flange = 3.99
t_web = 2.0
leg = 66.99
cutout_L = 40.0
cutout_W = 20.0
cutout_depth = 10.0
mount_d = 3.0
left_off = 4.8
right_off = 4.44
plate_t = 4.0
attach_len = 92.14
servo_mount_d = 4.2
center_bore_d = 3.10
left_x = -12.0
right_x = 12.0
horiz_pair_y = 0.0
vert_pair_x = 0.01
top_y = 12.0
bottom_y = -12.0

x_end = x0 + L
y_bottom = y0 - leg
y_flange_bottom = y0 - t_flange
x_web_left = x_end - t_web
x_center = x0 + L*0.5
z_center = W*0.5
z_low = z_center - cutout_W*0.25
z_high = z_center + cutout_W*0.25
u_c = y0 - attach_len
v_c = W*0.5
R = W*0.5
u_top = y0

sketchL = body.newObject('Sketcher::SketchObject','Sketch_L')
p0 = App.Vector(x0, y0, 0)
p1 = App.Vector(x_end, y0, 0)
p2 = App.Vector(x_end, y_bottom, 0)
p3 = App.Vector(x_web_left, y_bottom, 0)
p4 = App.Vector(x_web_left, y_flange_bottom, 0)
p5 = App.Vector(x0, y_flange_bottom, 0)
pts = [p0, p1, p2, p3, p4, p5]
for i in range(6):
    pta = pts[i]
    ptb = pts[(i+1) % 6]
    sketchL.addGeometry(Part.LineSegment(pta, ptb), False)
for i in range(6):
    j = (i+1) % 6
    sketchL.addConstraint(Sketcher.Constraint('Coincident', i, 2, j, 1))

padL = body.newObject('PartDesign::Pad','L_Support')
padL.Profile = sketchL
padL.Length = W
padL.Type = 0
padL.Midplane = False
padL.Reversed = False
body.Tip = padL

sketchRecess = body.newObject('Sketcher::SketchObject','Sketch_BlindRecess')
rotYtoXZ = App.Rotation(0.7071067811865476, 0.0, 0.0, 0.7071067811865476)
sketchRecess.Placement = App.Placement(App.Vector(0, y0, 0), rotYtoXZ)
rect_pts = [
    App.Vector(x_center - cutout_L*0.5, z_center - cutout_W*0.5, 0),
    App.Vector(x_center + cutout_L*0.5, z_center - cutout_W*0.5, 0),
    App.Vector(x_center + cutout_L*0.5, z_center + cutout_W*0.5, 0),
    App.Vector(x_center - cutout_L*0.5, z_center + cutout_W*0.5, 0)
]
for i in range(4):
    pta = rect_pts[i]
    ptb = rect_pts[(i+1) % 4]
    sketchRecess.addGeometry(Part.LineSegment(pta, ptb), False)
for i in range(4):
    j = (i+1) % 4
    sketchRecess.addConstraint(Sketcher.Constraint('Coincident', i, 2, j, 1))

pocketRecess = body.newObject('PartDesign::Pocket','BlindRecess')
pocketRecess.Profile = sketchRecess
pocketRecess.Length = cutout_depth
pocketRecess.Type = 0
pocketRecess.Reversed = False
pocketRecess.BaseFeature = padL
body.Tip = pocketRecess

sketchMount = body.newObject('Sketcher::SketchObject','Sketch_MountingHoles')
sketchMount.Placement = App.Placement(App.Vector(0, y0, 0), rotYtoXZ)
hole_r = mount_d * 0.5
x_left_hole = x0 + left_off
x_right_hole = x_end - right_off
hole_positions = [
    (x_left_hole, z_low),
    (x_left_hole, z_high),
    (x_right_hole, z_low),
    (x_right_hole, z_high)
]
for (hx, hz) in hole_positions:
    circ = Part.Circle(App.Vector(hx, hz, 0), App.Vector(0,0,1), hole_r)
    sketchMount.addGeometry(circ, False)

pocketMount = body.newObject('PartDesign::Pocket','MountingHoles')
pocketMount.Profile = sketchMount
pocketMount.Length = cutout_depth
pocketMount.Type = 0
pocketMount.Reversed = False
pocketMount.BaseFeature = pocketRecess
body.Tip = pocketMount

sketchPlate = body.newObject('Sketcher::SketchObject','Sketch_ServoPlate')
rotPlate = App.Rotation(0.5, 0.5, 0.5, 0.5)
x_plate_start = x_end - plate_t*0.5
sketchPlate.Placement = App.Placement(App.Vector(x_plate_start, 0, 0), rotPlate)
plate_p0 = App.Vector(u_top, 0, 0)
plate_p1 = App.Vector(u_top, W, 0)
plate_p2 = App.Vector(u_c, W, 0)
plate_p3 = App.Vector(u_c, 0, 0)
sketchPlate.addGeometry(Part.LineSegment(plate_p0, plate_p1), False)
sketchPlate.addGeometry(Part.LineSegment(plate_p1, plate_p2), False)
arc_circle = Part.Circle(App.Vector(u_c, v_c, 0), App.Vector(0,0,1), R)
arc = Part.ArcOfCircle(arc_circle, math.radians(90), math.radians(270))
sketchPlate.addGeometry(arc, False)
sketchPlate.addGeometry(Part.LineSegment(plate_p3, plate_p0), False)
sketchPlate.addConstraint(Sketcher.Constraint('Coincident', 0, 2, 1, 1))
sketchPlate.addConstraint(Sketcher.Constraint('Coincident', 1, 2, 2, 1))
sketchPlate.addConstraint(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
sketchPlate.addConstraint(Sketcher.Constraint('Coincident', 3, 2, 0, 1))

padPlate = body.newObject('PartDesign::Pad','ServoPlate')
padPlate.Profile = sketchPlate
padPlate.Length = plate_t
padPlate.Type = 0
padPlate.Midplane = False
padPlate.Reversed = False
padPlate.BaseFeature = pocketMount
body.Tip = padPlate

sketchServoHoles = body.newObject('Sketcher::SketchObject','Sketch_ServoHoles')
x_hole_start = x_plate_start - 1.0
sketchServoHoles.Placement = App.Placement(App.Vector(x_hole_start, 0, 0), rotPlate)
servo_r = servo_mount_d * 0.5
center_r = center_bore_d * 0.5
circ = Part.Circle(App.Vector(u_c, v_c, 0), App.Vector(0,0,1), center_r)
sketchServoHoles.addGeometry(circ, False)
circ = Part.Circle(App.Vector(u_c + horiz_pair_y, v_c + left_x, 0), App.Vector(0,0,1), servo_r)
sketchServoHoles.addGeometry(circ, False)
circ = Part.Circle(App.Vector(u_c + horiz_pair_y, v_c + right_x, 0), App.Vector(0,0,1), servo_r)
sketchServoHoles.addGeometry(circ, False)
circ = Part.Circle(App.Vector(u_c + top_y, v_c + vert_pair_x, 0), App.Vector(0,0,1), servo_r)
sketchServoHoles.addGeometry(circ, False)
circ = Part.Circle(App.Vector(u_c + bottom_y, v_c + vert_pair_x, 0), App.Vector(0,0,1), servo_r)
sketchServoHoles.addGeometry(circ, False)

pocketServo = body.newObject('PartDesign::Pocket','ServoHoles')
pocketServo.Profile = sketchServoHoles
pocketServo.Length = plate_t + 2.0
pocketServo.Type = 0
pocketServo.Reversed = False
pocketServo.BaseFeature = padPlate
body.Tip = pocketServo

doc.recompute()
doc.saveAs('/app/answer.FCStd')
