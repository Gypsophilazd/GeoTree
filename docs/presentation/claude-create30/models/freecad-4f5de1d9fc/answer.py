import FreeCAD, Part, Sketcher, math

doc = FreeCAD.newDocument('LTriangleBracketPlate')
V = FreeCAD.Vector

# Key parameters in millimetres
plate_length = 34.5
plate_height = 34.0
plate_depth = 29.0
flange_t = 5.0
vert_inner_straight = 5.0
horiz_inner_straight = 5.0
recess_length = 30.5
recess_width = 23.0
recess_depth = 31.0
recess_cx = 19.25
recess_cy = -14.5
left_slot_length = 16.0
left_slot_r = 3.5
left_slot_v = -17.0
left_slot_x = -14.5
top_slot_length = 16.0
top_slot_r = 3.5
top_slot_h = 17.0
top_slot_y = 14.5

param_rows = [
    ['l_triangle_bracket_plate_length', plate_length],
    ['l_triangle_bracket_plate_height', plate_height],
    ['l_triangle_bracket_plate_depth', plate_depth],
    ['l_triangle_bracket_plate_flange_thickness', flange_t],
    ['l_triangle_bracket_plate_vertical_inner_straight_length', vert_inner_straight],
    ['l_triangle_bracket_plate_horizontal_inner_straight_length', horiz_inner_straight],
    ['bottom_hollow_recess_length', recess_length],
    ['bottom_hollow_recess_width', recess_width],
    ['bottom_hollow_recess_depth', recess_depth],
    ['bottom_hollow_recess_center_x_offset', recess_cx],
    ['bottom_hollow_recess_center_y_offset', recess_cy],
    ['left_mounting_slot_length', left_slot_length],
    ['left_mounting_slot_arc_radius', left_slot_r],
    ['left_mounting_slot_vertical_offset', left_slot_v],
    ['left_mounting_slot_center_x_offset', left_slot_x],
    ['top_mounting_slot_length', top_slot_length],
    ['top_mounting_slot_arc_radius', top_slot_r],
    ['top_mounting_slot_horizontal_offset', top_slot_h],
    ['top_mounting_slot_center_y_offset', top_slot_y],
]

sheet = doc.addObject('Spreadsheet::Sheet', 'Params')
row = 1
for item in param_rows:
    sheet.set('A' + str(row), item[0])
    sheet.set('B' + str(row), str(item[1]))
    sheet.setAlias('B' + str(row), item[0])
    row = row + 1
doc.recompute()

body = doc.addObject('PartDesign::Body', 'Body')

xy_plane = None
for feat in body.Origin.OriginFeatures:
    if 'Role' in feat.PropertiesList:
        if feat.Role == 'XY_Plane':
            xy_plane = feat
if xy_plane is None:
    for feat in body.Origin.OriginFeatures:
        if feat.Name.startswith('XY_Plane'):
            xy_plane = feat

attach_list = []

# 1. Main side profile. Sketch x is global X (toward horizontal arm free end),
#    sketch y is global Z (toward vertical arm free end); padded along +Y by the depth.
prof = body.newObject('Sketcher::SketchObject', 'BracketProfileSketch')
attach_list.append([prof, FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation(V(1, 0, 0), 90))])
pts = [
    V(0, 0, 0),
    V(plate_length, 0, 0),
    V(plate_length, flange_t, 0),
    V(plate_length - horiz_inner_straight, flange_t, 0),
    V(flange_t, plate_height - vert_inner_straight, 0),
    V(flange_t, plate_height, 0),
    V(0, plate_height, 0),
]
npts = len(pts)
for i in range(npts):
    prof.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % npts]), False)
for i in range(npts):
    prof.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % npts, 1))
prof.addConstraint(Sketcher.Constraint('Coincident', 0, 1, -1, 1))
for i in [0, 2, 5]:
    prof.addConstraint(Sketcher.Constraint('Horizontal', i))
for i in [1, 4, 6]:
    prof.addConstraint(Sketcher.Constraint('Vertical', i))
prof_dims = [
    ['plate_length', Sketcher.Constraint('DistanceX', 0, 1, 0, 2, plate_length), 'Params.l_triangle_bracket_plate_length'],
    ['plate_height', Sketcher.Constraint('DistanceY', 6, 2, 6, 1, plate_height), 'Params.l_triangle_bracket_plate_height'],
    ['horizontal_arm_thickness', Sketcher.Constraint('DistanceY', 1, 1, 1, 2, flange_t), 'Params.l_triangle_bracket_plate_flange_thickness'],
    ['vertical_arm_thickness', Sketcher.Constraint('DistanceX', 5, 2, 5, 1, flange_t), 'Params.l_triangle_bracket_plate_flange_thickness'],
    ['horizontal_inner_straight', Sketcher.Constraint('DistanceX', 2, 2, 2, 1, horiz_inner_straight), 'Params.l_triangle_bracket_plate_horizontal_inner_straight_length'],
    ['vertical_inner_straight', Sketcher.Constraint('DistanceY', 4, 1, 4, 2, vert_inner_straight), 'Params.l_triangle_bracket_plate_vertical_inner_straight_length'],
]
for d in prof_dims:
    ci = prof.addConstraint(d[1])
    prof.renameConstraint(ci, d[0])
    prof.setExpression('Constraints.' + d[0], d[2])

pad = body.newObject('PartDesign::Pad', 'BracketBody')
pad.Profile = prof
pad.Length = plate_depth
pad.Reversed = True
pad.Refine = True
pad.setExpression('Length', 'Params.l_triangle_bracket_plate_depth')

# 2. Bottom hollow recess on the outer face of the horizontal arm (Z = 0),
#    sketch x = +X, sketch y = -Y, cut upward (+Z) by the recess depth.
rec = body.newObject('Sketcher::SketchObject', 'BottomHollowRecessSketch')
attach_list.append([rec, FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation(V(1, 0, 0), 180))])
rx0 = recess_cx - recess_length * 0.5
rx1 = recess_cx + recess_length * 0.5
ry0 = recess_cy - recess_width * 0.5
ry1 = recess_cy + recess_width * 0.5
rpts = [V(rx0, ry0, 0), V(rx1, ry0, 0), V(rx1, ry1, 0), V(rx0, ry1, 0)]
for i in range(4):
    rec.addGeometry(Part.LineSegment(rpts[i], rpts[(i + 1) % 4]), False)
for i in range(4):
    rec.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % 4, 1))
rec.addConstraint(Sketcher.Constraint('Horizontal', 0))
rec.addConstraint(Sketcher.Constraint('Horizontal', 2))
rec.addConstraint(Sketcher.Constraint('Vertical', 1))
rec.addConstraint(Sketcher.Constraint('Vertical', 3))
rcp = rec.addGeometry(Part.Point(V(recess_cx, recess_cy, 0)), True)
rec.addConstraint(Sketcher.Constraint('Symmetric', 0, 1, 1, 2, rcp, 1))
rec_dims = [
    ['recess_length', Sketcher.Constraint('DistanceX', 0, 1, 0, 2, recess_length), 'Params.bottom_hollow_recess_length'],
    ['recess_width', Sketcher.Constraint('DistanceY', 1, 1, 1, 2, recess_width), 'Params.bottom_hollow_recess_width'],
    ['recess_center_x', Sketcher.Constraint('DistanceX', -1, 1, rcp, 1, recess_cx), 'Params.bottom_hollow_recess_center_x_offset'],
    ['recess_center_y', Sketcher.Constraint('DistanceY', rcp, 1, -1, 1, -recess_cy), '-Params.bottom_hollow_recess_center_y_offset'],
]
for d in rec_dims:
    ci = rec.addConstraint(d[1])
    rec.renameConstraint(ci, d[0])
    rec.setExpression('Constraints.' + d[0], d[2])

recess = body.newObject('PartDesign::Pocket', 'BottomHollowRecess')
recess.Profile = rec
recess.Length = recess_depth
recess.Refine = True
recess.setExpression('Length', 'Params.bottom_hollow_recess_depth')

# 3. Left mounting slot on the outer face of the vertical arm (X = 0).
#    Sketch origin at the corner on the far broad side, sketch x = +Y, sketch y = -Z, cut toward +X.
lsk = body.newObject('Sketcher::SketchObject', 'LeftMountingSlotSketch')
attach_list.append([lsk, FreeCAD.Placement(V(0, plate_depth, 0), FreeCAD.Rotation(V(-1, -1, 1), 120))])
la = (left_slot_length - 2 * left_slot_r) * 0.5
lcx = left_slot_x
lcy = left_slot_v
lr = left_slot_r
zn = V(0, 0, 1)
lsk.addGeometry(Part.ArcOfCircle(Part.Circle(V(lcx, lcy + la, 0), zn, lr), 0.0, math.pi), False)
lsk.addGeometry(Part.ArcOfCircle(Part.Circle(V(lcx, lcy - la, 0), zn, lr), math.pi, 2.0 * math.pi), False)
lsk.addGeometry(Part.LineSegment(V(lcx - lr, lcy + la, 0), V(lcx - lr, lcy - la, 0)), False)
lsk.addGeometry(Part.LineSegment(V(lcx + lr, lcy - la, 0), V(lcx + lr, lcy + la, 0)), False)
lsk.addConstraint(Sketcher.Constraint('Tangent', 0, 2, 2, 1))
lsk.addConstraint(Sketcher.Constraint('Tangent', 2, 2, 1, 1))
lsk.addConstraint(Sketcher.Constraint('Tangent', 1, 2, 3, 1))
lsk.addConstraint(Sketcher.Constraint('Tangent', 3, 2, 0, 1))
lsk.addConstraint(Sketcher.Constraint('Vertical', 2))
lsk.addConstraint(Sketcher.Constraint('Equal', 0, 1))
lcp = lsk.addGeometry(Part.Point(V(lcx, lcy, 0)), True)
lsk.addConstraint(Sketcher.Constraint('Symmetric', 0, 3, 1, 3, lcp, 1))
lsk_dims = [
    ['left_slot_radius', Sketcher.Constraint('Radius', 0, lr), 'Params.left_mounting_slot_arc_radius'],
    ['left_slot_center_spacing', Sketcher.Constraint('DistanceY', 1, 3, 0, 3, 2.0 * la), 'Params.left_mounting_slot_length - 2 * Params.left_mounting_slot_arc_radius'],
    ['left_slot_center_x', Sketcher.Constraint('DistanceX', lcp, 1, -1, 1, -lcx), '-Params.left_mounting_slot_center_x_offset'],
    ['left_slot_center_y', Sketcher.Constraint('DistanceY', lcp, 1, -1, 1, -lcy), '-Params.left_mounting_slot_vertical_offset'],
]
for d in lsk_dims:
    ci = lsk.addConstraint(d[1])
    lsk.renameConstraint(ci, d[0])
    lsk.setExpression('Constraints.' + d[0], d[2])

lslot = body.newObject('PartDesign::Pocket', 'LeftMountingSlot')
lslot.Profile = lsk
lslot.Length = flange_t
lslot.Refine = True
lslot.setExpression('Length', 'Params.l_triangle_bracket_plate_flange_thickness')

# 4. Top mounting slot on the outer face of the horizontal arm (Z = 0),
#    sketch x = +X, sketch y = +Y, cut upward (+Z) through the arm.
tsk = body.newObject('Sketcher::SketchObject', 'TopMountingSlotSketch')
attach_list.append([tsk, FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation(V(0, 0, 1), 0))])
ta = (top_slot_length - 2 * top_slot_r) * 0.5
tcx = top_slot_h
tcy = top_slot_y
tr = top_slot_r
tsk.addGeometry(Part.ArcOfCircle(Part.Circle(V(tcx - ta, tcy, 0), zn, tr), 0.5 * math.pi, 1.5 * math.pi), False)
tsk.addGeometry(Part.ArcOfCircle(Part.Circle(V(tcx + ta, tcy, 0), zn, tr), -0.5 * math.pi, 0.5 * math.pi), False)
tsk.addGeometry(Part.LineSegment(V(tcx - ta, tcy - tr, 0), V(tcx + ta, tcy - tr, 0)), False)
tsk.addGeometry(Part.LineSegment(V(tcx + ta, tcy + tr, 0), V(tcx - ta, tcy + tr, 0)), False)
tsk.addConstraint(Sketcher.Constraint('Tangent', 0, 2, 2, 1))
tsk.addConstraint(Sketcher.Constraint('Tangent', 2, 2, 1, 1))
tsk.addConstraint(Sketcher.Constraint('Tangent', 1, 2, 3, 1))
tsk.addConstraint(Sketcher.Constraint('Tangent', 3, 2, 0, 1))
tsk.addConstraint(Sketcher.Constraint('Horizontal', 2))
tsk.addConstraint(Sketcher.Constraint('Equal', 0, 1))
tcp = tsk.addGeometry(Part.Point(V(tcx, tcy, 0)), True)
tsk.addConstraint(Sketcher.Constraint('Symmetric', 0, 3, 1, 3, tcp, 1))
tsk_dims = [
    ['top_slot_radius', Sketcher.Constraint('Radius', 0, tr), 'Params.top_mounting_slot_arc_radius'],
    ['top_slot_center_spacing', Sketcher.Constraint('DistanceX', 0, 3, 1, 3, 2.0 * ta), 'Params.top_mounting_slot_length - 2 * Params.top_mounting_slot_arc_radius'],
    ['top_slot_center_x', Sketcher.Constraint('DistanceX', -1, 1, tcp, 1, tcx), 'Params.top_mounting_slot_horizontal_offset'],
    ['top_slot_center_y', Sketcher.Constraint('DistanceY', -1, 1, tcp, 1, tcy), 'Params.top_mounting_slot_center_y_offset'],
]
for d in tsk_dims:
    ci = tsk.addConstraint(d[1])
    tsk.renameConstraint(ci, d[0])
    tsk.setExpression('Constraints.' + d[0], d[2])

tslot = body.newObject('PartDesign::Pocket', 'TopMountingSlot')
tslot.Profile = tsk
tslot.Length = flange_t
tslot.Reversed = True
tslot.Refine = True
tslot.setExpression('Length', 'Params.l_triangle_bracket_plate_flange_thickness')

# Attach all sketches to the body XY plane with explicit offsets
for item in attach_list:
    sk = item[0]
    if xy_plane is not None:
        if 'AttachmentSupport' in sk.PropertiesList:
            sk.AttachmentSupport = [(xy_plane, '')]
        else:
            sk.Support = [(xy_plane, '')]
        sk.MapMode = 'FlatFace'
        sk.AttachmentOffset = item[1]
    else:
        sk.MapMode = 'Deactivated'
        sk.Placement = item[1]
if xy_plane is not None:
    lsk.setExpression('AttachmentOffset.Base.y', 'Params.l_triangle_bracket_plate_depth')

doc.recompute()
doc.saveAs("/app/answer.FCStd")

# Diagnostics
print('XY_PLANE', xy_plane.Name if xy_plane is not None else 'NONE')
print('TIP', body.Tip.Name)
for o in doc.Objects:
    print('OBJ', o.Name, o.TypeId, o.State)
for sk in [prof, rec, lsk, tsk]:
    rot = sk.Placement.Rotation
    print('SKETCH', sk.Name, sk.Placement.Base, rot.multVec(V(1, 0, 0)), rot.multVec(V(0, 1, 0)), rot.multVec(V(0, 0, 1)))
    if 'FullyConstrained' in sk.PropertiesList:
        print('  FULLY_CONSTRAINED', sk.FullyConstrained)
for f in [pad, recess, lslot, tslot]:
    s = f.Shape
    if s.isNull():
        print('FEAT', f.Name, 'NULL')
    else:
        print('FEAT', f.Name, s.isValid(), len(s.Solids), round(s.Volume, 4))
shp = body.Shape
if shp.isNull():
    print('BODY NULL')
else:
    bb = shp.BoundBox
    print('BODY valid', shp.isValid(), 'solids', len(shp.Solids), 'volume', round(shp.Volume, 4), 'area', round(shp.Area, 4))
    print('BBOX', round(bb.XMin, 4), round(bb.XMax, 4), round(bb.YMin, 4), round(bb.YMax, 4), round(bb.ZMin, 4), round(bb.ZMax, 4))
    print('FACES', len(shp.Faces), 'EDGES', len(shp.Edges))
