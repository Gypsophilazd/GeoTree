import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
Pl = FreeCAD.Placement
Rot = FreeCAD.Rotation
Z3 = V(0, 0, 1)
PI = math.pi

hinge_leaf_plate_thickness = 1.5
hinge_leaf_corner_arc_radius = 5.0
hinge_leaf_plate_length = 80.0
hinge_leaf_plate_width = 35.0
plate_corner_quarter_angle = 90.0
barrel_knuckle_length = 20.0
outer_barrel_arc_radius = 4.0
inner_barrel_arc_radius = 2.5
barrel_knuckle_fillet_radius = 0.5
barrel_knuckle_open_gap = 0.7819448
barrel_axis_offset_above_leaf_top = 3.9228258
barrel_knuckle_count = 2
spacing_distance_between_barrel_knuckles = 40.0
mounting_hole_diameter = 5.0
number_of_mounting_holes = 3
mounting_hole_center_horizontal_distance = 26.0
mounting_hole_center_vertical_distance = 13.0

T = hinge_leaf_plate_thickness
RC = hinge_leaf_corner_arc_radius
L = hinge_leaf_plate_length
W = hinge_leaf_plate_width
KL = barrel_knuckle_length
RO = outer_barrel_arc_radius
RI = inner_barrel_arc_radius
RF = barrel_knuckle_fillet_radius
GAP = barrel_knuckle_open_gap
OFF = barrel_axis_offset_above_leaf_top
NK = barrel_knuckle_count
SP = spacing_distance_between_barrel_knuckles
HD = mounting_hole_diameter
HH = mounting_hole_center_horizontal_distance
HV = mounting_hole_center_vertical_distance
OVL = 1.0
hx = L * 0.5
hy = W * 0.5

doc = FreeCAD.newDocument('HingeLeaf')
body = doc.addObject('PartDesign::Body', 'Body')

org = {}
for k in ['XY_Plane', 'YZ_Plane']:
    o = doc.getObject(k)
    if o is None:
        lst = doc.getObjectsByLabel(k)
        if len(lst) > 0:
            o = lst[0]
    if o is not None:
        org[k] = o
print('origin planes found', list(org.keys()))

sketches = []

# Plate sketch: knuckle edge at +Y, rounded corners on the -Y edge
psk = body.newObject('Sketcher::SketchObject', 'PlateSketch')
if 'XY_Plane' in org:
    psk.AttachmentSupport = [(org['XY_Plane'], '')]
    psk.MapMode = 'FlatFace'
pg = [Part.LineSegment(V(-hx, hy, 0), V(hx, hy, 0)),
      Part.LineSegment(V(hx, hy, 0), V(hx, -hy + RC, 0)),
      Part.ArcOfCircle(Part.Circle(V(hx - RC, -hy + RC, 0), Z3, RC), -PI * 0.5, 0.0),
      Part.LineSegment(V(hx - RC, -hy, 0), V(-hx + RC, -hy, 0)),
      Part.ArcOfCircle(Part.Circle(V(-hx + RC, -hy + RC, 0), Z3, RC), PI, PI * 1.5),
      Part.LineSegment(V(-hx, -hy + RC, 0), V(-hx, hy, 0))]
for g in pg:
    psk.addGeometry(g, False)
pess = [Sketcher.Constraint('Coincident', 0, 2, 1, 1),
        Sketcher.Constraint('Tangent', 1, 2, 2, 2),
        Sketcher.Constraint('Tangent', 2, 1, 3, 1),
        Sketcher.Constraint('Tangent', 3, 2, 4, 2),
        Sketcher.Constraint('Tangent', 4, 1, 5, 1),
        Sketcher.Constraint('Coincident', 5, 2, 0, 1)]
pdim = [[Sketcher.Constraint('Horizontal', 0), ''],
        [Sketcher.Constraint('Horizontal', 3), ''],
        [Sketcher.Constraint('Vertical', 1), ''],
        [Sketcher.Constraint('Vertical', 5), ''],
        [Sketcher.Constraint('Radius', 2, RC), 'corner_radius_a'],
        [Sketcher.Constraint('Radius', 4, RC), 'corner_radius_b'],
        [Sketcher.Constraint('DistanceX', 0, 1, 0, 2, L), 'plate_length'],
        [Sketcher.Constraint('DistanceY', 3, 1, 0, 1, W), 'plate_width'],
        [Sketcher.Constraint('DistanceX', -1, 1, 0, 2, hx), 'plate_half_length'],
        [Sketcher.Constraint('DistanceY', -1, 1, 0, 2, hy), 'plate_half_width']]
sketches.append([psk, pess, pdim])

pad = body.newObject('PartDesign::Pad', 'Plate')
pad.Profile = psk
pad.Length = T

# Knuckle cross-section in the YZ plane: sketch x = global Y, sketch y = global Z, normal = +X
x_start = hx - KL
ksk = body.newObject('Sketcher::SketchObject', 'KnuckleSketch')
kattached = False
if 'YZ_Plane' in org:
    ksk.AttachmentSupport = [(org['YZ_Plane'], '')]
    ksk.MapMode = 'FlatFace'
    ksk.AttachmentOffset = Pl(V(0, 0, x_start), Rot())
    kattached = True
else:
    ksk.Placement = Pl(V(x_start, 0, 0), Rot(V(1, 1, 1), 120))
yc = hy + OFF
zc = T + GAP
y0 = hy - OVL
dz1 = -RF - zc
yf1 = yc - math.sqrt((RO + RF) ** 2 - dz1 ** 2)
k1 = RO / (RO + RF)
t1u = yc + (yf1 - yc) * k1
t1v = zc + dz1 * k1
dz2 = (T - RF) - zc
yf2 = yc - math.sqrt((RI + RF) ** 2 - dz2 ** 2)
k2 = RI / (RI + RF)
t2u = yc + (yf2 - yc) * k2
t2v = zc + dz2 * k2
a_t1 = math.atan2(t1v - zc, t1u - yc)
a_t2 = math.atan2(t2v - zc, t2u - yc)
a_f1 = math.atan2(t1v + RF, t1u - yf1)
a_f2 = math.atan2(t2v - (T - RF), t2u - yf2)
kg = [Part.LineSegment(V(y0, 0, 0), V(yf1, 0, 0)),
      Part.ArcOfCircle(Part.Circle(V(yf1, -RF, 0), Z3, RF), a_f1, PI * 0.5),
      Part.ArcOfCircle(Part.Circle(V(yc, zc, 0), Z3, RO), a_t1, PI),
      Part.LineSegment(V(yc - RO, zc, 0), V(yc - RI, zc, 0)),
      Part.ArcOfCircle(Part.Circle(V(yc, zc, 0), Z3, RI), a_t2, PI),
      Part.ArcOfCircle(Part.Circle(V(yf2, T - RF, 0), Z3, RF), a_f2, PI * 0.5),
      Part.LineSegment(V(yf2, T, 0), V(y0, T, 0)),
      Part.LineSegment(V(y0, T, 0), V(y0, 0, 0))]
for g in kg:
    ksk.addGeometry(g, False)
kess = [Sketcher.Constraint('Tangent', 0, 2, 1, 2),
        Sketcher.Constraint('Tangent', 1, 1, 2, 1),
        Sketcher.Constraint('Coincident', 2, 2, 3, 1),
        Sketcher.Constraint('Coincident', 3, 2, 4, 2),
        Sketcher.Constraint('Tangent', 4, 1, 5, 1),
        Sketcher.Constraint('Tangent', 5, 2, 6, 1),
        Sketcher.Constraint('Coincident', 6, 2, 7, 1),
        Sketcher.Constraint('Coincident', 7, 2, 0, 1)]
kdim = [[Sketcher.Constraint('Horizontal', 0), ''],
        [Sketcher.Constraint('Horizontal', 3), ''],
        [Sketcher.Constraint('Horizontal', 6), ''],
        [Sketcher.Constraint('Vertical', 7), ''],
        [Sketcher.Constraint('Coincident', 2, 3, 4, 3), ''],
        [Sketcher.Constraint('PointOnObject', 2, 3, 3), ''],
        [Sketcher.Constraint('PointOnObject', 0, 1, -1), ''],
        [Sketcher.Constraint('Radius', 2, RO), 'outer_barrel_radius'],
        [Sketcher.Constraint('Radius', 4, RI), 'inner_barrel_radius'],
        [Sketcher.Constraint('Radius', 1, RF), 'barrel_fillet_radius_a'],
        [Sketcher.Constraint('Radius', 5, RF), 'barrel_fillet_radius_b'],
        [Sketcher.Constraint('DistanceX', -1, 1, 2, 3, yc), 'barrel_axis_y'],
        [Sketcher.Constraint('DistanceY', -1, 1, 2, 3, zc), 'barrel_axis_z'],
        [Sketcher.Constraint('DistanceY', -1, 1, 6, 1, T), 'leaf_face_z'],
        [Sketcher.Constraint('DistanceX', -1, 1, 7, 1, y0), 'leaf_overlap_y']]
sketches.append([ksk, kess, kdim])

kpad = body.newObject('PartDesign::Pad', 'Knuckle')
kpad.Profile = ksk
kpad.Length = KL
kpad.Refine = True

pat = body.newObject('PartDesign::LinearPattern', 'KnucklePattern')
pat.Originals = [kpad]
pat.Direction = (ksk, ['N_Axis'])
pat.Reversed = True
pat.Length = SP * (NK - 1)
pat.Occurrences = NK
if 'Refine' in pat.PropertiesList:
    pat.Refine = True
# The pattern had empty Originals when added, so the body did not move its Tip onto it.
# Chain it explicitly so later features follow the pattern and the result includes it.
pat.BaseFeature = kpad
body.Tip = pat
print('tip after pattern', body.Tip.Name)

# Mounting holes
hsk = body.newObject('Sketcher::SketchObject', 'HoleSketch')
if 'XY_Plane' in org:
    hsk.AttachmentSupport = [(org['XY_Plane'], '')]
    hsk.MapMode = 'FlatFace'
hrow = -hy + KL * 0.5
prow = hrow + HV
hsk.addGeometry(Part.Circle(V(0, hrow, 0), Z3, HD * 0.5), False)
hsk.addGeometry(Part.Circle(V(HH, prow, 0), Z3, HD * 0.5), False)
hsk.addGeometry(Part.Circle(V(-HH, prow, 0), Z3, HD * 0.5), False)
hdim = [[Sketcher.Constraint('Diameter', 0, HD), 'mounting_hole_diameter'],
        [Sketcher.Constraint('Equal', 0, 1), ''],
        [Sketcher.Constraint('Equal', 0, 2), ''],
        [Sketcher.Constraint('PointOnObject', 0, 3, -2), ''],
        [Sketcher.Constraint('DistanceY', 0, 3, -1, 1, hy - KL * 0.5), 'hole_row_offset'],
        [Sketcher.Constraint('Symmetric', 1, 3, 2, 3, -2), ''],
        [Sketcher.Constraint('DistanceX', 2, 3, 1, 3, 2 * HH), 'hole_pair_spacing'],
        [Sketcher.Constraint('DistanceY', 0, 3, 1, 3, HV), 'hole_pair_vertical_offset']]
sketches.append([hsk, [], hdim])

hpk = body.newObject('PartDesign::Pocket', 'MountingHoles')
hpk.Profile = hsk
hpk.Type = 'ThroughAll'
hpk.Reversed = True
if 'Midplane' in hpk.PropertiesList:
    hpk.Midplane = True
hpk.Refine = True
print('group order', [o.Name for o in body.Group], 'tip', body.Tip.Name)

for item in sketches:
    sk = item[0]
    for c in item[1]:
        sk.addConstraint(c)
    ness = len(sk.Constraints)
    for cd in item[2]:
        idx = sk.addConstraint(cd[0])
        if cd[1] != '':
            sk.renameConstraint(idx, cd[1])
    r = sk.solve()
    if r != 0:
        print('WARN solve', sk.Name, r, 'dropping dimensional constraints')
        for j in range(len(sk.Constraints) - 1, ness - 1, -1):
            sk.delConstraint(j)
        r = sk.solve()
        if r != 0:
            for j in range(len(sk.Constraints) - 1, -1, -1):
                sk.delConstraint(j)
    print('sketch', sk.Name, 'constraints', len(sk.Constraints), 'solve', sk.solve())

doc.recompute()
kr = ksk.Placement.Rotation
okp = (kr.multVec(V(1, 0, 0)) - V(0, 1, 0)).Length < 1e-6
okp = okp and (kr.multVec(V(0, 1, 0)) - V(0, 0, 1)).Length < 1e-6
okp = okp and (ksk.Placement.Base - V(x_start, 0, 0)).Length < 1e-6
if not okp:
    print('WARN knuckle sketch placement fallback', ksk.Placement)
    ksk.MapMode = 'Deactivated'
    ksk.Placement = Pl(V(x_start, 0, 0), Rot(V(1, 1, 1), 120))
    kattached = False
    doc.recompute()

# Tip sanity: the body result must be the last solid feature in the tree
lastsolid = None
for o in body.Group:
    if o.isDerivedFrom('PartDesign::Feature'):
        lastsolid = o
if lastsolid is not None:
    if body.Tip is None or body.Tip.Name != lastsolid.Name:
        print('WARN tip moved to last solid feature', lastsolid.Name)
        body.Tip = lastsolid
        doc.recompute()

for f in [pad, kpad, pat, hpk]:
    bf = 'none'
    if f.BaseFeature is not None:
        bf = f.BaseFeature.Name
    if f.Shape.isNull():
        print('VOL', f.Name, 'NULL', f.State, 'base', bf)
    else:
        print('VOL', f.Name, round(f.Shape.Volume, 4), f.State, 'base', bf)
print('TIP', body.Tip.Name, 'GROUP', [o.Name for o in body.Group])
vol1 = -1.0
s = body.Shape
if not s.isNull():
    bb = s.BoundBox
    vol1 = s.Volume
    print('RESULT valid', s.isValid(), 'solids', len(s.Solids), 'volume', round(vol1, 4))
    print('BBOX', round(bb.XMin, 4), round(bb.XMax, 4), round(bb.YMin, 4), round(bb.YMax, 4), round(bb.ZMin, 4), round(bb.ZMax, 4))
    vk = kpad.Shape.Volume - pad.Shape.Volume
    vexp = pad.Shape.Volume + NK * vk - number_of_mounting_holes * PI * (HD * 0.5) ** 2 * T
    print('EXPECTED volume with', NK, 'knuckles', round(vexp, 4), 'diff', round(vol1 - vexp, 4))
    rm = (RO + RI) * 0.5
    pts = [[V(hx - KL * 0.5, yc + rm, zc), True, 'knuckle_1'],
           [V(hx - KL * 0.5 - SP, yc + rm, zc), True, 'knuckle_2'],
           [V(hx - KL * 0.5 - SP * 0.5, yc + rm, zc), False, 'gap_between'],
           [V(-hx + KL * 0.5, yc + rm, zc), False, 'negative_end'],
           [V(0, hrow, T * 0.5), False, 'hole_center'],
           [V(HH, prow, T * 0.5), False, 'hole_pos'],
           [V(-HH, prow, T * 0.5), False, 'hole_neg'],
           [V(0, 0, T * 0.5), True, 'plate_mid']]
    for p in pts:
        print('INSIDE', p[2], s.isInside(p[0], 1e-6, True), 'expected', p[1])
else:
    print('RESULT body shape is null')
if 'Mode' in pat.PropertiesList:
    print('pattern mode', pat.Mode)
doc.saveAs('/app/answer.FCStd')
print('first save done')

# Parameter spreadsheet driving the features
sheet = doc.addObject('Spreadsheet::Sheet', 'Params')
prm = [['plate_length', L], ['plate_width', W], ['plate_thickness', T], ['corner_radius', RC],
       ['knuckle_length', KL], ['outer_radius', RO], ['inner_radius', RI], ['fillet_radius', RF],
       ['open_gap', GAP], ['axis_offset', OFF], ['knuckle_count', NK], ['knuckle_spacing', SP],
       ['hole_diameter', HD], ['hole_dx', HH], ['hole_dy', HV], ['knuckle_overlap', OVL]]
i = 1
for p in prm:
    sheet.set('A' + str(i), p[0])
    sheet.set('B' + str(i), str(p[1]))
    sheet.setAlias('B' + str(i), p[0])
    i += 1
doc.recompute()
pad.setExpression('Length', 'Params.plate_thickness')
kpad.setExpression('Length', 'Params.knuckle_length')
pat.setExpression('Length', 'Params.knuckle_spacing * (Params.knuckle_count - 1)')
pat.setExpression('Occurrences', 'Params.knuckle_count')
cb = [[psk, 'corner_radius_a', 'Params.corner_radius'],
      [psk, 'corner_radius_b', 'Params.corner_radius'],
      [psk, 'plate_length', 'Params.plate_length'],
      [psk, 'plate_width', 'Params.plate_width'],
      [psk, 'plate_half_length', 'Params.plate_length * 0.5'],
      [psk, 'plate_half_width', 'Params.plate_width * 0.5'],
      [ksk, 'outer_barrel_radius', 'Params.outer_radius'],
      [ksk, 'inner_barrel_radius', 'Params.inner_radius'],
      [ksk, 'barrel_fillet_radius_a', 'Params.fillet_radius'],
      [ksk, 'barrel_fillet_radius_b', 'Params.fillet_radius'],
      [ksk, 'barrel_axis_y', 'Params.plate_width * 0.5 + Params.axis_offset'],
      [ksk, 'barrel_axis_z', 'Params.plate_thickness + Params.open_gap'],
      [ksk, 'leaf_face_z', 'Params.plate_thickness'],
      [ksk, 'leaf_overlap_y', 'Params.plate_width * 0.5 - Params.knuckle_overlap'],
      [hsk, 'mounting_hole_diameter', 'Params.hole_diameter'],
      [hsk, 'hole_row_offset', 'Params.plate_width * 0.5 - Params.knuckle_length * 0.5'],
      [hsk, 'hole_pair_spacing', 'Params.hole_dx * 2'],
      [hsk, 'hole_pair_vertical_offset', 'Params.hole_dy']]
for b in cb:
    names = [c.Name for c in b[0].Constraints]
    if b[1] in names:
        b[0].setExpression('Constraints.' + b[1], b[2])
if kattached:
    ksk.setExpression('AttachmentOffset.Base.z', 'Params.plate_length * 0.5 - Params.knuckle_length')
doc.recompute()
s2 = body.Shape
bad2 = s2.isNull()
if not bad2:
    bad2 = (not s2.isValid()) or len(s2.Solids) != 1 or abs(s2.Volume - vol1) > 1e-3
for o in doc.Objects:
    if 'Invalid' in o.State or 'Error' in o.State:
        bad2 = True
        print('ERR', o.Name, o.State)
if not bad2:
    doc.saveAs('/app/answer.FCStd')
    print('saved with spreadsheet expressions, volume', round(s2.Volume, 4), 'tip', body.Tip.Name)
else:
    print('WARN expression binding problem, kept first save')
