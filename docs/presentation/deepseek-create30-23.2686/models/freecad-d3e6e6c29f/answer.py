import FreeCAD as App
import Part
import Sketcher
import math

doc = App.newDocument('SteeringKnuckle')
body = doc.addObject('PartDesign::Body', 'Body')
doc.recompute()

body_depth = 15.0
R_hub = 26.9
R_hub_inner = 41.7 * 0.5
spindle_x = -100.0
R_boss = 12.0
R_spindle_bore = 15.0 * 0.5
half_arm = 18.0 * 0.5
R_outer = 26.9
R_inner = 24.0
slot_R = 5.0
slot_half_width = 10.0 * 0.5
slot_left_x = -77.8
slot_right_x = -41.8
tab_half = 16.0 * 0.5
tab_outer_y = 47.0
tab_inner_y = 25.6828737
R_cross = 10.0 * 0.5
z_cross = 7.5
C_out_x = -40.0703132
C_out_y = 35.9
C_in_x = -85.6125054
C_in_y = 33.0

V0 = App.Vector(tab_half, tab_inner_y, 0)
V1 = App.Vector(tab_half, tab_outer_y, 0)
V2 = App.Vector(-tab_half, tab_outer_y, 0)
V3 = App.Vector(-tab_half, tab_inner_y, 0)
ang4 = math.radians(138.1420401)
V4 = App.Vector(R_hub * math.cos(ang4), R_hub * math.sin(ang4), 0)
V5 = App.Vector(C_out_x, half_arm, 0)
V6 = App.Vector(C_in_x, half_arm, 0)
dx = spindle_x - C_in_x
dy = 0 - C_in_y
d = math.sqrt(dx * dx + dy * dy)
V7 = App.Vector(C_in_x + (R_inner / d) * dx, C_in_y + (R_inner / d) * dy, 0)
V8 = App.Vector(V7.x, -V7.y, 0)
V9 = App.Vector(C_in_x, -half_arm, 0)
V10 = App.Vector(C_out_x, -half_arm, 0)
ang11 = math.radians(-138.1420401)
V11 = App.Vector(R_hub * math.cos(ang11), R_hub * math.sin(ang11), 0)
V12 = App.Vector(-tab_half, -tab_inner_y, 0)
V13 = App.Vector(-tab_half, -tab_outer_y, 0)
V14 = App.Vector(tab_half, -tab_outer_y, 0)
V15 = App.Vector(tab_half, -tab_inner_y, 0)

a1 = math.radians(107.301374)
a2 = math.radians(138.1420401)
am = (a1 + a2) * 0.5
M1 = App.Vector(R_hub * math.cos(am), R_hub * math.sin(am), 0)

start2 = math.atan2(V4.y - C_out_y, V4.x - C_out_x)
end2 = -math.pi * 0.5
mid2 = (start2 + end2) * 0.5
M2 = App.Vector(C_out_x + R_outer * math.cos(mid2), C_out_y + R_outer * math.sin(mid2), 0)

start3 = -math.pi * 0.5
end3 = math.atan2(V7.y - C_in_y, V7.x - C_in_x)
mid3 = (start3 + end3) * 0.5
M3 = App.Vector(C_in_x + R_inner * math.cos(mid3), C_in_y + R_inner * math.sin(mid3), 0)

M4 = App.Vector(spindle_x - R_boss, 0, 0)

C_in_low_y = -C_in_y
start5 = math.atan2(V8.y - C_in_low_y, V8.x - C_in_x)
end5 = math.pi * 0.5
mid5 = (start5 + end5) * 0.5
M5 = App.Vector(C_in_x + R_inner * math.cos(mid5), C_in_low_y + R_inner * math.sin(mid5), 0)

C_out_low_y = -C_out_y
start6 = math.pi * 0.5
end6 = math.atan2(V11.y - C_out_low_y, V11.x - C_out_x)
mid6 = (start6 + end6) * 0.5
M6 = App.Vector(C_out_x + R_outer * math.cos(mid6), C_out_low_y + R_outer * math.sin(mid6), 0)

a7s = math.radians(-138.1420401)
a7e = math.radians(-107.301374)
a7m = (a7s + a7e) * 0.5
M7 = App.Vector(R_hub * math.cos(a7m), R_hub * math.sin(a7m), 0)

M8 = App.Vector(R_hub, 0, 0)

sketch_outer = body.newObject('Sketcher::SketchObject', 'OuterProfile')
sketch_outer.addGeometry(Part.LineSegment(V0, V1), False)
sketch_outer.addGeometry(Part.LineSegment(V1, V2), False)
sketch_outer.addGeometry(Part.LineSegment(V2, V3), False)
sketch_outer.addGeometry(Part.ArcOfCircle(V3, M1, V4), False)
sketch_outer.addGeometry(Part.ArcOfCircle(V4, M2, V5), False)
sketch_outer.addGeometry(Part.LineSegment(V5, V6), False)
sketch_outer.addGeometry(Part.ArcOfCircle(V6, M3, V7), False)
sketch_outer.addGeometry(Part.ArcOfCircle(V7, M4, V8), False)
sketch_outer.addGeometry(Part.ArcOfCircle(V8, M5, V9), False)
sketch_outer.addGeometry(Part.LineSegment(V9, V10), False)
sketch_outer.addGeometry(Part.ArcOfCircle(V10, M6, V11), False)
sketch_outer.addGeometry(Part.ArcOfCircle(V11, M7, V12), False)
sketch_outer.addGeometry(Part.LineSegment(V12, V13), False)
sketch_outer.addGeometry(Part.LineSegment(V13, V14), False)
sketch_outer.addGeometry(Part.LineSegment(V14, V15), False)
sketch_outer.addGeometry(Part.ArcOfCircle(V15, M8, V0), False)
for i in range(16):
    sketch_outer.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % 16, 1))
doc.recompute()

pad = body.newObject('PartDesign::Pad', 'OuterPad')
pad.Profile = sketch_outer
pad.Length = body_depth
pad.Midplane = False
doc.recompute()

sketch_hub = body.newObject('Sketcher::SketchObject', 'HubBore')
sketch_hub.addGeometry(Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), R_hub_inner), False)
doc.recompute()
pocket_hub = body.newObject('PartDesign::Pocket', 'HubBorePocket')
pocket_hub.Profile = sketch_hub
pocket_hub.Type = 1
doc.recompute()

sketch_spindle = body.newObject('Sketcher::SketchObject', 'SpindleBore')
sketch_spindle.addGeometry(Part.Circle(App.Vector(spindle_x, 0, 0), App.Vector(0, 0, 1), R_spindle_bore), False)
doc.recompute()
pocket_spindle = body.newObject('PartDesign::Pocket', 'SpindleBorePocket')
pocket_spindle.Profile = sketch_spindle
pocket_spindle.Type = 1
doc.recompute()

L_top = App.Vector(slot_left_x, slot_half_width, 0)
R_top = App.Vector(slot_right_x, slot_half_width, 0)
R_bot = App.Vector(slot_right_x, -slot_half_width, 0)
L_bot = App.Vector(slot_left_x, -slot_half_width, 0)
M_right = App.Vector(slot_right_x + slot_R, 0, 0)
M_left = App.Vector(slot_left_x - slot_R, 0, 0)
sketch_slot = body.newObject('Sketcher::SketchObject', 'ArmSlot')
sketch_slot.addGeometry(Part.LineSegment(L_top, R_top), False)
sketch_slot.addGeometry(Part.ArcOfCircle(R_top, M_right, R_bot), False)
sketch_slot.addGeometry(Part.LineSegment(R_bot, L_bot), False)
sketch_slot.addGeometry(Part.ArcOfCircle(L_bot, M_left, L_top), False)
for i in range(4):
    sketch_slot.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % 4, 1))
doc.recompute()
pocket_slot = body.newObject('PartDesign::Pocket', 'ArmSlotPocket')
pocket_slot.Profile = sketch_slot
pocket_slot.Type = 1
doc.recompute()

sketch_cross = body.newObject('Sketcher::SketchObject', 'CrossHole')
sketch_cross.Placement = App.Placement(App.Vector(0, 0, 0), App.Rotation(App.Vector(1, 0, 0), 90))
sketch_cross.addGeometry(Part.Circle(App.Vector(0, z_cross, 0), App.Vector(0, 0, 1), R_cross), False)
doc.recompute()
pocket_cross = body.newObject('PartDesign::Pocket', 'CrossHolePocket')
pocket_cross.Profile = sketch_cross
pocket_cross.Type = 0
pocket_cross.Length = 200.0
pocket_cross.Midplane = True
doc.recompute()

body.Tip = pocket_cross
doc.recompute()
doc.saveAs('/app/answer.FCStd')