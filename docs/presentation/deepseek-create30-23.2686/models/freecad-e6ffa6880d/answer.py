import FreeCAD, Part, Sketcher, math
doc = FreeCAD.newDocument('answer')
body = doc.addObject('PartDesign::Body', 'Body')
doc.recompute()
L = 103.88
D_outer = 23.88
R_outer = D_outer * 0.5
D_inner = 7.12
R_inner = D_inner * 0.5
D_end = 12.7
R_end = D_end * 0.5
T = 15.35
cx = 8.35
x_left = cx - L * 0.5
x_right = cx + L * 0.5
x_lt = x_left + T
x_rt = x_right - T
left = body.newObject('PartDesign::AdditiveCone', 'LeftTaper')
left.Radius1 = R_end
left.Radius2 = R_outer
left.Height = T
left.Placement = FreeCAD.Placement(FreeCAD.Vector(x_left, 0, 0), FreeCAD.Rotation(FreeCAD.Vector(0, 1, 0), 90))
mid = body.newObject('PartDesign::AdditiveCylinder', 'Shank')
mid.Radius = R_outer
mid.Height = L - 2 * T
mid.Placement = FreeCAD.Placement(FreeCAD.Vector(x_lt, 0, 0), FreeCAD.Rotation(FreeCAD.Vector(0, 1, 0), 90))
right = body.newObject('PartDesign::AdditiveCone', 'RightTaper')
right.Radius1 = R_outer
right.Radius2 = R_end
right.Height = T
right.Placement = FreeCAD.Placement(FreeCAD.Vector(x_rt, 0, 0), FreeCAD.Rotation(FreeCAD.Vector(0, 1, 0), 90))
mid.BaseFeature = left
right.BaseFeature = mid
bore = body.newObject('PartDesign::SubtractiveCylinder', 'Bore')
bore.Radius = R_inner
bore.Height = L + 20
bore.Placement = FreeCAD.Placement(FreeCAD.Vector(x_left - 10, 0, 0), FreeCAD.Rotation(FreeCAD.Vector(0, 1, 0), 90))
bore.BaseFeature = right
sk1 = body.newObject('Sketcher::SketchObject', 'OuterForkSketch')
R = 12.7
W = 59.7
S = 7.88
x_off = 8.35
y_off = -5.8
x1 = x_off - W * 0.5
x2 = x_off + W * 0.5
wires = []
for side in [1, -1]:
    yc = y_off + side * (S * 0.5 + R)
    y_inner = y_off + side * S * 0.5
    inner_angle = 270.0 if side == 1 else 90.0
    left_end_angle = inner_angle - side * 70.0
    right_end_angle = inner_angle + side * 70.0
    left_mid_angle = inner_angle - side * 35.0
    right_mid_angle = inner_angle + side * 35.0
    p_left_inner = (x1, y_inner)
    p_right_inner = (x2, y_inner)
    p_left_outer = (x1 + R * math.cos(math.radians(left_end_angle)), yc + R * math.sin(math.radians(left_end_angle)))
    p_right_outer = (x2 + R * math.cos(math.radians(right_end_angle)), yc + R * math.sin(math.radians(right_end_angle)))
    p_left_mid = (x1 + R * math.cos(math.radians(left_mid_angle)), yc + R * math.sin(math.radians(left_mid_angle)))
    p_right_mid = (x2 + R * math.cos(math.radians(right_mid_angle)), yc + R * math.sin(math.radians(right_mid_angle)))
    y_outer = y_off + side * (R_outer - y_off)
    p_outer_left = (x_lt, y_outer)
    p_outer_right = (x_rt, y_outer)
    idx = []
    idx.append(sk1.addGeometry(Part.LineSegment(FreeCAD.Vector(p_left_inner[0], p_left_inner[1], 0), FreeCAD.Vector(p_right_inner[0], p_right_inner[1], 0)), False))
    idx.append(sk1.addGeometry(Part.ArcOfCircle(FreeCAD.Vector(p_right_inner[0], p_right_inner[1], 0), FreeCAD.Vector(p_right_mid[0], p_right_mid[1], 0), FreeCAD.Vector(p_right_outer[0], p_right_outer[1], 0)), False))
    idx.append(sk1.addGeometry(Part.LineSegment(FreeCAD.Vector(p_right_outer[0], p_right_outer[1], 0), FreeCAD.Vector(p_outer_right[0], p_outer_right[1], 0)), False))
    idx.append(sk1.addGeometry(Part.LineSegment(FreeCAD.Vector(p_outer_right[0], p_outer_right[1], 0), FreeCAD.Vector(p_outer_left[0], p_outer_left[1], 0)), False))
    idx.append(sk1.addGeometry(Part.LineSegment(FreeCAD.Vector(p_outer_left[0], p_outer_left[1], 0), FreeCAD.Vector(p_left_outer[0], p_left_outer[1], 0)), False))
    idx.append(sk1.addGeometry(Part.ArcOfCircle(FreeCAD.Vector(p_left_outer[0], p_left_outer[1], 0), FreeCAD.Vector(p_left_mid[0], p_left_mid[1], 0), FreeCAD.Vector(p_left_inner[0], p_left_inner[1], 0)), False))
    wires.append(idx)
for idx in wires:
    for j in range(6):
        sk1.addConstraint(Sketcher.Constraint('Coincident', idx[j], 2, idx[(j + 1) % 6], 1))
pocket1 = body.newObject('PartDesign::Pocket', 'OuterForkPocket')
pocket1.Profile = sk1
pocket1.Type = 0
pocket1.Length = 50.0
pocket1.Midplane = True
pocket1.BaseFeature = bore
sk2 = body.newObject('Sketcher::SketchObject', 'CentralSlotSketch')
sk2.Placement = FreeCAD.Placement(FreeCAD.Vector(0, 0, 0), FreeCAD.Rotation(FreeCAD.Vector(1, 0, 0), 90))
slot_len = 76.45
slot_width = 13.2
slot_x_off = 13.73
r_slot = slot_width * 0.5
xL_slot = slot_x_off - (slot_len - slot_width) * 0.5
xR_slot = slot_x_off + (slot_len - slot_width) * 0.5
p_top_left = (xL_slot, r_slot)
p_bottom_left = (xL_slot, -r_slot)
p_left_mid = (xL_slot - r_slot, 0)
p_top_right = (xR_slot, r_slot)
p_bottom_right = (xR_slot, -r_slot)
p_right_mid = (xR_slot + r_slot, 0)
idx2 = []
idx2.append(sk2.addGeometry(Part.ArcOfCircle(FreeCAD.Vector(p_top_left[0], p_top_left[1], 0), FreeCAD.Vector(p_left_mid[0], p_left_mid[1], 0), FreeCAD.Vector(p_bottom_left[0], p_bottom_left[1], 0)), False))
idx2.append(sk2.addGeometry(Part.LineSegment(FreeCAD.Vector(p_bottom_left[0], p_bottom_left[1], 0), FreeCAD.Vector(p_bottom_right[0], p_bottom_right[1], 0)), False))
idx2.append(sk2.addGeometry(Part.ArcOfCircle(FreeCAD.Vector(p_bottom_right[0], p_bottom_right[1], 0), FreeCAD.Vector(p_right_mid[0], p_right_mid[1], 0), FreeCAD.Vector(p_top_right[0], p_top_right[1], 0)), False))
idx2.append(sk2.addGeometry(Part.LineSegment(FreeCAD.Vector(p_top_right[0], p_top_right[1], 0), FreeCAD.Vector(p_top_left[0], p_top_left[1], 0)), False))
for j in range(4):
    sk2.addConstraint(Sketcher.Constraint('Coincident', idx2[j], 2, idx2[(j + 1) % 4], 1))
pocket2 = body.newObject('PartDesign::Pocket', 'CentralSlotPocket')
pocket2.Profile = sk2
pocket2.Type = 0
pocket2.Length = 50.0
pocket2.Midplane = True
pocket2.BaseFeature = pocket1
body.Tip = pocket2
doc.recompute()
doc.saveAs('/app/answer.FCStd')
