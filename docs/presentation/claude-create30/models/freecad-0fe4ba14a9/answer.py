import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector

# Key parameters in mm, taken from the part description
rod_outer_diameter = 30.0
rod_cross_section_length = 30.0
rod_cross_section_width = 30.0
rod_end_body_length = 40.0
rectangular_slot_width = 7.0
rectangular_slot_count = 3
spacing_distance_between_rectangular_slots = 15.0
first_slot_left_edge_x_offset = 210.0
clevis_pin_hole_diameter = 15.0
clevis_slot_end_arc_radius = 15.66
clevis_slot_end_arc_center_x = -233.58

# Derived values
rod_radius = rod_outer_diameter * 0.5
rod_half_length = first_slot_left_edge_x_offset + rod_end_body_length
cut_overrun = rod_outer_diameter * 0.5
slot_run = rod_end_body_length + cut_overrun
cut_outer_x = first_slot_left_edge_x_offset + slot_run
arc_cx = -clevis_slot_end_arc_center_x
arc_r = clevis_slot_end_arc_radius
pin_r = clevis_pin_hole_diameter * 0.5
trim_half_height = rod_cross_section_width
depth_y = 2.0 * rod_cross_section_width
depth_z = 2.0 * rod_cross_section_length
n_slots = int(rectangular_slot_count)

doc = FreeCAD.newDocument('LinkageRod')

# Parameter table; every alias drives the features through expressions
sheet = doc.addObject('Spreadsheet::Sheet', 'Parameters')
param_rows = [
    ['rod_outer_diameter', rod_outer_diameter, ' mm'],
    ['rod_cross_section_length', rod_cross_section_length, ' mm'],
    ['rod_cross_section_width', rod_cross_section_width, ' mm'],
    ['rod_end_body_length', rod_end_body_length, ' mm'],
    ['rectangular_slot_width', rectangular_slot_width, ' mm'],
    ['rectangular_slot_count', rectangular_slot_count, ''],
    ['spacing_distance_between_rectangular_slots', spacing_distance_between_rectangular_slots, ' mm'],
    ['first_slot_left_edge_x_offset', first_slot_left_edge_x_offset, ' mm'],
    ['clevis_pin_hole_diameter', clevis_pin_hole_diameter, ' mm'],
    ['clevis_slot_end_arc_radius', clevis_slot_end_arc_radius, ' mm'],
    ['clevis_slot_end_arc_center_x', clevis_slot_end_arc_center_x, ' mm'],
]
row = 1
for p in param_rows:
    sheet.set('A' + str(row), p[0])
    sheet.set('B' + str(row), '=' + str(p[1]) + p[2])
    sheet.setAlias('B' + str(row), p[0])
    row = row + 1
doc.recompute()

EX_ARC_CX = '-1 * Parameters.clevis_slot_end_arc_center_x'
EX_CUT_OUTER = 'Parameters.first_slot_left_edge_x_offset + Parameters.rod_end_body_length + Parameters.rod_outer_diameter * 0.5'
EX_SLOT_RUN = 'Parameters.rod_end_body_length + Parameters.rod_outer_diameter * 0.5'
EX_SLOT_FIRST = '(Parameters.rectangular_slot_count - 1) * 0.5 * Parameters.spacing_distance_between_rectangular_slots + Parameters.rectangular_slot_width * 0.5'

# Body and origin planes
body = doc.addObject('PartDesign::Body', 'Body')
body.Label = 'LinkageRod'
xy_plane = None
xz_plane = None
yz_plane = None
for feat in body.Origin.OriginFeatures:
    tag = feat.Name + ' ' + feat.Label
    if 'Role' in feat.PropertiesList:
        tag = tag + ' ' + str(feat.Role)
    if 'XY_Plane' in tag:
        xy_plane = feat
    if 'XZ_Plane' in tag:
        xz_plane = feat
    if 'YZ_Plane' in tag:
        yz_plane = feat
print('PLANES', xy_plane.Name, xz_plane.Name, yz_plane.Name)

bindings = []
dims = []

# 1) Rod stock: circle on YZ plane, padded symmetric along X
sk_rod = body.newObject('Sketcher::SketchObject', 'RodProfileSketch')
if 'AttachmentSupport' in sk_rod.PropertiesList:
    sk_rod.AttachmentSupport = [(yz_plane, '')]
else:
    sk_rod.Support = [(yz_plane, '')]
sk_rod.MapMode = 'FlatFace'
sk_rod.addGeometry(Part.Circle(V(0, 0, 0), V(0, 0, 1), rod_radius), False)
sk_rod.addConstraint(Sketcher.Constraint('Coincident', 0, 3, -1, 1))
ci = sk_rod.addConstraint(Sketcher.Constraint('Diameter', 0, rod_outer_diameter))
sk_rod.renameConstraint(ci, 'RodDiameter')
bindings.append([sk_rod, 'Constraints.RodDiameter', 'Parameters.rod_outer_diameter'])

rod = body.newObject('PartDesign::Pad', 'RodStock')
rod.Profile = sk_rod
rod.Length = 2.0 * rod_half_length
rod.Refine = True
bindings.append([rod, 'Length', '2 * (Parameters.first_slot_left_edge_x_offset + Parameters.rod_end_body_length)'])

# 2) Rounded lug ends: remove stock outside the outward semicircles
sk_trim = body.newObject('Sketcher::SketchObject', 'LugEndRoundingSketch')
if 'AttachmentSupport' in sk_trim.PropertiesList:
    sk_trim.AttachmentSupport = [(xy_plane, '')]
else:
    sk_trim.Support = [(xy_plane, '')]
sk_trim.MapMode = 'FlatFace'
for s in [1, -1]:
    if s == 1:
        tag = 'R'
        a1 = -0.5 * math.pi
        a2 = 0.5 * math.pi
    else:
        tag = 'L'
        a1 = 0.5 * math.pi
        a2 = 1.5 * math.pi
    cx = s * arc_cx
    ey = s * arc_r
    hy = s * trim_half_height
    ox = s * cut_outer_x
    b = sk_trim.addGeometry(Part.ArcOfCircle(Part.Circle(V(cx, 0, 0), V(0, 0, 1), arc_r), a1, a2), False)
    sk_trim.addGeometry(Part.LineSegment(V(cx, ey, 0), V(cx, hy, 0)), False)
    sk_trim.addGeometry(Part.LineSegment(V(cx, hy, 0), V(ox, hy, 0)), False)
    sk_trim.addGeometry(Part.LineSegment(V(ox, hy, 0), V(ox, -hy, 0)), False)
    sk_trim.addGeometry(Part.LineSegment(V(ox, -hy, 0), V(cx, -hy, 0)), False)
    sk_trim.addGeometry(Part.LineSegment(V(cx, -hy, 0), V(cx, -ey, 0)), False)
    for j in range(5):
        sk_trim.addConstraint(Sketcher.Constraint('Coincident', b + j, 2, b + j + 1, 1))
    sk_trim.addConstraint(Sketcher.Constraint('Coincident', b + 5, 2, b, 1))
    sk_trim.addConstraint(Sketcher.Constraint('Vertical', b + 1))
    sk_trim.addConstraint(Sketcher.Constraint('Horizontal', b + 2))
    sk_trim.addConstraint(Sketcher.Constraint('Vertical', b + 3))
    sk_trim.addConstraint(Sketcher.Constraint('Horizontal', b + 4))
    sk_trim.addConstraint(Sketcher.Constraint('Vertical', b + 5))
    sk_trim.addConstraint(Sketcher.Constraint('PointOnObject', b, 3, -1))
    sk_trim.addConstraint(Sketcher.Constraint('PointOnObject', b, 3, b + 1))
    sk_trim.addConstraint(Sketcher.Constraint('PointOnObject', b, 3, b + 5))
    ci = sk_trim.addConstraint(Sketcher.Constraint('Radius', b, arc_r))
    sk_trim.renameConstraint(ci, 'EndArcRadius' + tag)
    bindings.append([sk_trim, 'Constraints.EndArcRadius' + tag, 'Parameters.clevis_slot_end_arc_radius'])
    dims.append([sk_trim, 'DistanceX', b, 3, cx, 'EndArcCenterX' + tag, EX_ARC_CX])
    dims.append([sk_trim, 'DistanceY', b + 2, 1, hy, 'TrimEdgeA' + tag, 'Parameters.rod_cross_section_width'])
    dims.append([sk_trim, 'DistanceY', b + 4, 1, -hy, 'TrimEdgeB' + tag, 'Parameters.rod_cross_section_width'])
    dims.append([sk_trim, 'DistanceX', b + 3, 1, ox, 'TrimOuterX' + tag, EX_CUT_OUTER])

trim = body.newObject('PartDesign::Pocket', 'LugEndRounding')
trim.Profile = sk_trim
trim.Length = depth_z
trim.Refine = True
bindings.append([trim, 'Length', '2 * Parameters.rod_cross_section_length'])

# 3) Clevis slots: transverse rectangular cutting profiles in the XZ plane
sk_slot = body.newObject('Sketcher::SketchObject', 'ClevisSlotSketch')
if 'AttachmentSupport' in sk_slot.PropertiesList:
    sk_slot.AttachmentSupport = [(xz_plane, '')]
else:
    sk_slot.Support = [(xz_plane, '')]
sk_slot.MapMode = 'FlatFace'
right_ids = []
for side in [1, -1]:
    for k in range(n_slots):
        m = k - (n_slots - 1) * 0.5
        y1 = m * spacing_distance_between_rectangular_slots - rectangular_slot_width * 0.5
        y2 = y1 + rectangular_slot_width
        if side == 1:
            x1 = first_slot_left_edge_x_offset
            x2 = cut_outer_x
        else:
            x1 = -cut_outer_x
            x2 = -first_slot_left_edge_x_offset
        b = sk_slot.addGeometry(Part.LineSegment(V(x1, y1, 0), V(x2, y1, 0)), False)
        sk_slot.addGeometry(Part.LineSegment(V(x2, y1, 0), V(x2, y2, 0)), False)
        sk_slot.addGeometry(Part.LineSegment(V(x2, y2, 0), V(x1, y2, 0)), False)
        sk_slot.addGeometry(Part.LineSegment(V(x1, y2, 0), V(x1, y1, 0)), False)
        for j in range(3):
            sk_slot.addConstraint(Sketcher.Constraint('Coincident', b + j, 2, b + j + 1, 1))
        sk_slot.addConstraint(Sketcher.Constraint('Coincident', b + 3, 2, b, 1))
        sk_slot.addConstraint(Sketcher.Constraint('Horizontal', b))
        sk_slot.addConstraint(Sketcher.Constraint('Horizontal', b + 2))
        sk_slot.addConstraint(Sketcher.Constraint('Vertical', b + 1))
        sk_slot.addConstraint(Sketcher.Constraint('Vertical', b + 3))
        if side == 1:
            right_ids.append(b)
            nm = str(k + 1)
            ci = sk_slot.addConstraint(Sketcher.Constraint('DistanceX', b, slot_run))
            sk_slot.renameConstraint(ci, 'SlotRun' + nm)
            bindings.append([sk_slot, 'Constraints.SlotRun' + nm, EX_SLOT_RUN])
            ci = sk_slot.addConstraint(Sketcher.Constraint('DistanceY', b + 1, rectangular_slot_width))
            sk_slot.renameConstraint(ci, 'SlotWidth' + nm)
            bindings.append([sk_slot, 'Constraints.SlotWidth' + nm, 'Parameters.rectangular_slot_width'])
            dims.append([sk_slot, 'DistanceX', b, 1, x1, 'SlotStartX' + nm, 'Parameters.first_slot_left_edge_x_offset'])
            if k == 0:
                dims.append([sk_slot, 'DistanceY', b, 1, y1, 'SlotGroupOffset', EX_SLOT_FIRST])
            else:
                ci = sk_slot.addConstraint(Sketcher.Constraint('DistanceY', right_ids[k - 1], 1, b, 1, spacing_distance_between_rectangular_slots))
                sk_slot.renameConstraint(ci, 'SlotPitch' + nm)
                bindings.append([sk_slot, 'Constraints.SlotPitch' + nm, 'Parameters.spacing_distance_between_rectangular_slots'])
        else:
            rb = right_ids[k]
            sk_slot.addConstraint(Sketcher.Constraint('Symmetric', rb, 1, b, 2, -2))
            sk_slot.addConstraint(Sketcher.Constraint('Symmetric', rb + 1, 2, b + 2, 2, -2))

slots = body.newObject('PartDesign::Pocket', 'ClevisSlots')
slots.Profile = sk_slot
slots.Length = depth_y
slots.Refine = True
bindings.append([slots, 'Length', '2 * Parameters.rod_cross_section_width'])

# 4) Pin holes sharing the end arc centers, axis along Z
sk_pin = body.newObject('Sketcher::SketchObject', 'PinHoleSketch')
if 'AttachmentSupport' in sk_pin.PropertiesList:
    sk_pin.AttachmentSupport = [(xy_plane, '')]
else:
    sk_pin.Support = [(xy_plane, '')]
sk_pin.MapMode = 'FlatFace'
g_r = sk_pin.addGeometry(Part.Circle(V(arc_cx, 0, 0), V(0, 0, 1), pin_r), False)
g_l = sk_pin.addGeometry(Part.Circle(V(-arc_cx, 0, 0), V(0, 0, 1), pin_r), False)
sk_pin.addConstraint(Sketcher.Constraint('PointOnObject', g_r, 3, -1))
ci = sk_pin.addConstraint(Sketcher.Constraint('Diameter', g_r, clevis_pin_hole_diameter))
sk_pin.renameConstraint(ci, 'PinDiameter')
bindings.append([sk_pin, 'Constraints.PinDiameter', 'Parameters.clevis_pin_hole_diameter'])
dims.append([sk_pin, 'DistanceX', g_r, 3, arc_cx, 'PinCenterX', EX_ARC_CX])
sk_pin.addConstraint(Sketcher.Constraint('Symmetric', g_r, 3, g_l, 3, -2))
sk_pin.addConstraint(Sketcher.Constraint('Equal', g_r, g_l))

pins = body.newObject('PartDesign::Pocket', 'PinHoles')
pins.Profile = sk_pin
pins.Length = depth_z
pins.Refine = True
bindings.append([pins, 'Length', '2 * Parameters.rod_cross_section_length'])

# Positional dimensions, always stored as positive values
for d in dims:
    sk = d[0]
    kind = d[1]
    g = d[2]
    pos = d[3]
    val = d[4]
    if val >= 0:
        ci = sk.addConstraint(Sketcher.Constraint(kind, -1, 1, g, pos, val))
    else:
        ci = sk.addConstraint(Sketcher.Constraint(kind, g, pos, -1, 1, -val))
    sk.renameConstraint(ci, d[5])
    bindings.append([sk, 'Constraints.' + d[5], d[6]])

# Symmetric extrusion for every feature
for feat in [rod, trim, slots, pins]:
    plist = feat.PropertiesList
    if 'SideType' in plist:
        opts = feat.getEnumerationsOfProperty('SideType')
        print('SIDETYPE', feat.Name, opts)
        for opt in opts:
            if 'ymmetric' in opt:
                feat.SideType = opt
    elif 'Midplane' in plist:
        feat.Midplane = True
    else:
        print('NO_SYMMETRY_PROPERTY', feat.Name, plist)

for bnd in bindings:
    bnd[0].setExpression(bnd[1], bnd[2])

body.Tip = pins
for o in body.Group:
    o.Visibility = False
pins.Visibility = True
body.Visibility = True

doc.recompute()
doc.recompute()

for o in doc.Objects:
    print('OBJ', o.Name, o.TypeId, o.State, o.getStatusString())
for sk in [sk_rod, sk_trim, sk_slot, sk_pin]:
    print('SKETCH', sk.Name, sk.Placement, 'wires', len(sk.Shape.Wires), 'constraints', len(sk.Constraints))
for feat in [rod, trim, slots, pins]:
    fb = feat.Shape.BoundBox
    print('FEATURE', feat.Name, feat.Length, round(feat.Shape.Volume, 2), round(fb.XMin, 3), round(fb.XMax, 3), round(fb.ZMin, 3), round(fb.ZMax, 3))

shp = body.Shape
bb = shp.BoundBox
print('VALID', shp.isValid(), 'SOLIDS', len(shp.Solids), 'VOLUME', round(shp.Volume, 2), 'EXPECTED_APPROX', 321461)
print('BBOX', round(bb.XMin, 3), round(bb.XMax, 3), round(bb.YMin, 3), round(bb.YMax, 3), round(bb.ZMin, 3), round(bb.ZMax, 3))
probes = [
    [0.0, 0.0, 0.0, True],
    [0.0, 14.0, 0.0, True],
    [200.0, 0.0, 13.0, True],
    [205.0, 0.0, 0.0, True],
    [215.0, 0.0, 0.0, False],
    [220.0, 0.0, 7.5, True],
    [220.0, 0.0, -7.5, True],
    [220.0, 0.0, 13.0, False],
    [220.0, 0.0, -13.0, False],
    [233.58, 0.0, 7.5, False],
    [245.0, 0.0, 7.5, True],
    [249.5, 0.0, 7.5, False],
    [237.0, 12.0, 5.0, True],
    [240.0, 14.0, 4.0, True],
    [240.0, 14.5, 3.6, False],
    [-215.0, 0.0, 0.0, False],
    [-220.0, 0.0, 7.5, True],
    [-245.0, 0.0, -7.5, True],
    [-233.58, 0.0, -7.5, False],
    [-249.5, 0.0, 7.5, False],
    [-240.0, -14.0, -4.0, True],
    [-240.0, 14.5, -3.6, False],
]
nbad = 0
for pr in probes:
    got = shp.isInside(V(pr[0], pr[1], pr[2]), 0.001, True)
    if got != pr[3]:
        nbad = nbad + 1
    print('PROBE', pr[0], pr[1], pr[2], got, pr[3])
print('PROBE_MISMATCHES', nbad)

doc.saveAs("/app/answer.FCStd")
print('SAVED')
