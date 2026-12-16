import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
doc = FreeCAD.newDocument('ServoArmBracket')
ver = FreeCAD.Version()
print('FREECAD_VERSION', ver[0], ver[1], ver[2])

# Public parameters (mm and degrees)
P = [
    ('bracket_overall_width', 32.36),
    ('bracket_flange_left_x', -81.93),
    ('bracket_flange_outer_y', 47.38),
    ('bracket_top_flange_length', 57.0),
    ('bracket_top_flange_thickness', 3.99),
    ('bracket_vertical_web_thickness', 2.0),
    ('bracket_leg_length', 66.99),
    ('bracket_cutout_length', 40.0),
    ('bracket_cutout_width', 20.0),
    ('bracket_cutout_depth', 10.0),
    ('bracket_mounting_hole_diameter', 3.0),
    ('bracket_left_mounting_hole_end_offset', 4.8),
    ('bracket_right_mounting_hole_end_offset', 4.44),
    ('servo_arm_plate_thickness', 4.0),
    ('servo_arm_attachment_to_round_center_length', 92.14),
    ('servo_arm_mounting_hole_diameter', 4.2),
    ('servo_attachment_left_hole_x_offset', -12.0),
    ('servo_attachment_horizontal_pair_y_offset', 0.0),
    ('servo_attachment_vertical_pair_x_offset', 0.01),
    ('servo_attachment_top_hole_y_offset', 12.0),
    ('servo_attachment_right_hole_x_offset', 12.0),
    ('servo_attachment_bottom_hole_y_offset', -12.0),
    ('servo_center_bore_diameter', 3.10),
    ('servo_arm_semicircle_angle', 180.0),
]
prm = {}
for item in P:
    prm[item[0]] = float(item[1])

W = prm['bracket_overall_width']
FLX = prm['bracket_flange_left_x']
FOY = prm['bracket_flange_outer_y']
FL = prm['bracket_top_flange_length']
FT = prm['bracket_top_flange_thickness']
WT = prm['bracket_vertical_web_thickness']
LL = prm['bracket_leg_length']
CL = prm['bracket_cutout_length']
CW = prm['bracket_cutout_width']
CD = prm['bracket_cutout_depth']
MHD = prm['bracket_mounting_hole_diameter']
LHO = prm['bracket_left_mounting_hole_end_offset']
RHO = prm['bracket_right_mounting_hole_end_offset']
PT = prm['servo_arm_plate_thickness']
ARC = prm['servo_arm_attachment_to_round_center_length']
SHD = prm['servo_arm_mounting_hole_diameter']
SLX = prm['servo_attachment_left_hole_x_offset']
SHPY = prm['servo_attachment_horizontal_pair_y_offset']
SVPX = prm['servo_attachment_vertical_pair_x_offset']
STY = prm['servo_attachment_top_hole_y_offset']
SRX = prm['servo_attachment_right_hole_x_offset']
SBY = prm['servo_attachment_bottom_hole_y_offset']
SBD = prm['servo_center_bore_diameter']
SANG = prm['servo_arm_semicircle_angle']
R = W * 0.5

# Parameter spreadsheet that drives the features through expressions
sheet = doc.addObject('Spreadsheet::Sheet', 'Parameters')
sheet.set('A1', 'Parameter')
sheet.set('B1', 'Value')
row = 2
for item in P:
    sheet.set('A' + str(row), item[0])
    sheet.set('B' + str(row), str(float(item[1])))
    sheet.setAlias('B' + str(row), item[0])
    row += 1
doc.recompute()
S = 'Parameters.'

body = doc.addObject('PartDesign::Body', 'Body')
body.Label = 'ServoArmBracket'
xy = None
for f in body.Origin.OriginFeatures:
    rl = ''
    if 'Role' in f.PropertiesList:
        rl = str(f.Role)
    if rl == 'XY_Plane' or f.Name.startswith('XY_Plane'):
        xy = f
if xy is None:
    print('XY_PLANE none')
else:
    print('XY_PLANE', xy.Name)

# Sketch frames as attachment offsets on the body XY plane
# L section: global XY.  Flange frame: origin at datum, local x = +X, local y = -Z, normal +Y.
# Servo plate frame: origin at web outer face top corner, local x = +Y (u), local y = +Z (v), normal +X.
plcL = FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation(V(0, 0, 1), 0))
plcF = FreeCAD.Placement(V(FLX, FOY, 0), FreeCAD.Rotation(V(1, 0, 0), -90))
plcS = FreeCAD.Placement(V(FLX + FL, FOY, 0), FreeCAD.Rotation(V(1, 1, 1), 120))
offF = [('x', S + 'bracket_flange_left_x'), ('y', S + 'bracket_flange_outer_y')]
offS = [('x', S + 'bracket_flange_left_x + ' + S + 'bracket_top_flange_length'), ('y', S + 'bracket_flange_outer_y')]

# ---- L section profile ----
xL = FLX
xR = FLX + FL
xI = FLX + FL - WT
yT = FOY
yB = FOY - LL
yF = FOY - FT
geoL = [
    ('line', xL, yT, xR, yT),
    ('line', xR, yT, xR, yB),
    ('line', xR, yB, xI, yB),
    ('line', xI, yB, xI, yF),
    ('line', xI, yF, xL, yF),
    ('line', xL, yF, xL, yT),
]
conL = [
    (None, 'Coincident', (0, 2, 1, 1), None),
    (None, 'Coincident', (1, 2, 2, 1), None),
    (None, 'Coincident', (2, 2, 3, 1), None),
    (None, 'Coincident', (3, 2, 4, 1), None),
    (None, 'Coincident', (4, 2, 5, 1), None),
    (None, 'Coincident', (5, 2, 0, 1), None),
    (None, 'Horizontal', (0,), None),
    (None, 'Horizontal', (2,), None),
    (None, 'Horizontal', (4,), None),
    (None, 'Vertical', (1,), None),
    (None, 'Vertical', (3,), None),
    (None, 'Vertical', (5,), None),
    ('datum_x', 'DistanceX', (0, 1, -1, 1, -FLX), '-' + S + 'bracket_flange_left_x'),
    ('datum_y', 'DistanceY', (-1, 1, 0, 1, FOY), S + 'bracket_flange_outer_y'),
    ('top_flange_length', 'Distance', (0, FL), S + 'bracket_top_flange_length'),
    ('leg_length', 'Distance', (1, LL), S + 'bracket_leg_length'),
    ('web_thickness', 'Distance', (2, WT), S + 'bracket_vertical_web_thickness'),
    ('top_flange_thickness', 'Distance', (5, FT), S + 'bracket_top_flange_thickness'),
]

# ---- flange recess (flange frame) ----
rcx = FL * 0.5
rcy = -R
rx0 = rcx - CL * 0.5
rx1 = rcx + CL * 0.5
ry0 = rcy - CW * 0.5
ry1 = rcy + CW * 0.5
geoR = [
    ('line', rx0, ry0, rx1, ry0),
    ('line', rx1, ry0, rx1, ry1),
    ('line', rx1, ry1, rx0, ry1),
    ('line', rx0, ry1, rx0, ry0),
    ('point', rcx, rcy),
]
conR = [
    (None, 'Coincident', (0, 2, 1, 1), None),
    (None, 'Coincident', (1, 2, 2, 1), None),
    (None, 'Coincident', (2, 2, 3, 1), None),
    (None, 'Coincident', (3, 2, 0, 1), None),
    (None, 'Horizontal', (0,), None),
    (None, 'Horizontal', (2,), None),
    (None, 'Vertical', (1,), None),
    (None, 'Vertical', (3,), None),
    (None, 'Symmetric', (0, 1, 2, 1, 4, 1), None),
    ('recess_center_along_flange', 'DistanceX', (-1, 1, 4, 1, rcx), S + 'bracket_top_flange_length * 0.5'),
    ('recess_center_across_width', 'DistanceY', (4, 1, -1, 1, -rcy), S + 'bracket_overall_width * 0.5'),
    ('recess_length', 'Distance', (0, CL), S + 'bracket_cutout_length'),
    ('recess_width', 'Distance', (1, CW), S + 'bracket_cutout_width'),
]

# ---- flange mounting holes (flange frame) ----
zA = (W - CW) * 0.5 + CW * 0.25
zB = (W - CW) * 0.5 + CW * 0.75
xa = LHO
xb = FL - RHO
eZA = '(' + S + 'bracket_overall_width - ' + S + 'bracket_cutout_width) * 0.5 + ' + S + 'bracket_cutout_width * 0.25'
eZB = '(' + S + 'bracket_overall_width - ' + S + 'bracket_cutout_width) * 0.5 + ' + S + 'bracket_cutout_width * 0.75'
eXA = S + 'bracket_left_mounting_hole_end_offset'
eXB = S + 'bracket_top_flange_length - ' + S + 'bracket_right_mounting_hole_end_offset'
geoM = [
    ('circle', xa, -zA, MHD * 0.5),
    ('circle', xa, -zB, MHD * 0.5),
    ('circle', xb, -zA, MHD * 0.5),
    ('circle', xb, -zB, MHD * 0.5),
]
conM = [
    ('mounting_hole_diameter', 'Diameter', (0, MHD), S + 'bracket_mounting_hole_diameter'),
    (None, 'Equal', (0, 1), None),
    (None, 'Equal', (0, 2), None),
    (None, 'Equal', (0, 3), None),
    ('left_hole_a_x', 'DistanceX', (-1, 1, 0, 3, xa), eXA),
    ('left_hole_a_z', 'DistanceY', (0, 3, -1, 1, zA), eZA),
    ('left_hole_b_x', 'DistanceX', (-1, 1, 1, 3, xa), eXA),
    ('left_hole_b_z', 'DistanceY', (1, 3, -1, 1, zB), eZB),
    ('right_hole_a_x', 'DistanceX', (-1, 1, 2, 3, xb), eXB),
    ('right_hole_a_z', 'DistanceY', (2, 3, -1, 1, zA), eZA),
    ('right_hole_b_x', 'DistanceX', (-1, 1, 3, 3, xb), eXB),
    ('right_hole_b_z', 'DistanceY', (3, 3, -1, 1, zB), eZB),
]

# ---- servo arm plate outline (servo frame) ----
geoP = [
    ('line', 0.0, 0.0, 0.0, W),
    ('line', 0.0, W, -ARC, W),
    ('arc', -ARC, R, R, 90.0, 90.0 + SANG),
    ('line', -ARC, 0.0, 0.0, 0.0),
]
conP = [
    (None, 'Coincident', (0, 2, 1, 1), None),
    (None, 'Tangent', (1, 2, 2, 1), None),
    (None, 'Tangent', (2, 2, 3, 1), None),
    (None, 'Coincident', (3, 2, 0, 1), None),
    (None, 'Vertical', (0,), None),
    (None, 'Horizontal', (1,), None),
    (None, 'Horizontal', (3,), None),
    (None, 'Coincident', (0, 1, -1, 1), None),
    ('semicircle_diameter', 'Diameter', (2, W), S + 'bracket_overall_width'),
    ('attachment_to_round_center', 'DistanceX', (2, 3, -1, 1, ARC), S + 'servo_arm_attachment_to_round_center_length'),
]

# ---- servo center bore (servo frame) ----
geoB = [('circle', -ARC, R, SBD * 0.5)]
conB = [
    ('center_bore_diameter', 'Diameter', (0, SBD), S + 'servo_center_bore_diameter'),
    ('bore_center_u', 'DistanceX', (0, 3, -1, 1, ARC), S + 'servo_arm_attachment_to_round_center_length'),
    ('bore_center_v', 'DistanceY', (-1, 1, 0, 3, R), S + 'bracket_overall_width * 0.5'),
]

# ---- servo attachment holes (servo frame) ----
hspec = [
    ('left', SLX, SHPY, 'servo_attachment_left_hole_x_offset', 'servo_attachment_horizontal_pair_y_offset'),
    ('right', SRX, SHPY, 'servo_attachment_right_hole_x_offset', 'servo_attachment_horizontal_pair_y_offset'),
    ('top', SVPX, STY, 'servo_attachment_vertical_pair_x_offset', 'servo_attachment_top_hole_y_offset'),
    ('bottom', SVPX, SBY, 'servo_attachment_vertical_pair_x_offset', 'servo_attachment_bottom_hole_y_offset'),
]
geoH = []
conH = [('attachment_hole_diameter', 'Diameter', (0, SHD), S + 'servo_arm_mounting_hole_diameter')]
k = 0
for h in hspec:
    geoH.append(('circle', -ARC + h[1], R + h[2], SHD * 0.5))
    if k > 0:
        conH.append((None, 'Equal', (0, k), None))
    conH.append(('hole_u_' + h[0], 'DistanceX', (k, 3, -1, 1, ARC - h[1]), S + 'servo_arm_attachment_to_round_center_length - ' + S + h[3]))
    conH.append(('hole_v_' + h[0], 'DistanceY', (-1, 1, k, 3, R + h[2]), S + 'bracket_overall_width * 0.5 + ' + S + h[4]))
    k += 1

feats = [
    {'sk': 'LSectionSketch', 'plc': plcL, 'off': [], 'geo': geoL, 'con': conL,
     'ftype': 'PartDesign::Pad', 'fname': 'LSupportPad', 'mode': 'Length',
     'length': W, 'lexpr': S + 'bracket_overall_width', 'sym': False},
    {'sk': 'FlangeRecessSketch', 'plc': plcF, 'off': offF, 'geo': geoR, 'con': conR,
     'ftype': 'PartDesign::Pocket', 'fname': 'FlangeRecessPocket', 'mode': 'Length',
     'length': CD, 'lexpr': S + 'bracket_cutout_depth', 'sym': False},
    {'sk': 'FlangeMountingHolesSketch', 'plc': plcF, 'off': offF, 'geo': geoM, 'con': conM,
     'ftype': 'PartDesign::Pocket', 'fname': 'FlangeMountingHolesPocket', 'mode': 'Length',
     'length': CD, 'lexpr': S + 'bracket_cutout_depth', 'sym': False},
    {'sk': 'ServoArmPlateSketch', 'plc': plcS, 'off': offS, 'geo': geoP, 'con': conP,
     'ftype': 'PartDesign::Pad', 'fname': 'ServoArmPlatePad', 'mode': 'Length',
     'length': PT, 'lexpr': S + 'servo_arm_plate_thickness', 'sym': True},
    {'sk': 'ServoCenterBoreSketch', 'plc': plcS, 'off': offS, 'geo': geoB, 'con': conB,
     'ftype': 'PartDesign::Pocket', 'fname': 'ServoCenterBorePocket', 'mode': 'ThroughAll',
     'length': 0.0, 'lexpr': None, 'sym': True},
    {'sk': 'ServoAttachmentHolesSketch', 'plc': plcS, 'off': offS, 'geo': geoH, 'con': conH,
     'ftype': 'PartDesign::Pocket', 'fname': 'ServoAttachmentHolesPocket', 'mode': 'ThroughAll',
     'length': 0.0, 'lexpr': None, 'sym': True},
]

built = []
for fs in feats:
    sk = body.newObject('Sketcher::SketchObject', fs['sk'])
    pre = 'Placement.Base.'
    if xy is not None:
        if 'AttachmentSupport' in sk.PropertiesList:
            sk.AttachmentSupport = [(xy, '')]
        else:
            sk.Support = [(xy, '')]
        sk.MapMode = 'FlatFace'
        sk.AttachmentOffset = fs['plc']
        pre = 'AttachmentOffset.Base.'
    else:
        sk.Placement = fs['plc']
    for g in fs['geo']:
        if g[0] == 'line':
            sk.addGeometry(Part.LineSegment(V(g[1], g[2], 0), V(g[3], g[4], 0)), False)
        elif g[0] == 'arc':
            sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(g[1], g[2], 0), V(0, 0, 1), g[3]), math.radians(g[4]), math.radians(g[5])), False)
        elif g[0] == 'circle':
            sk.addGeometry(Part.Circle(V(g[1], g[2], 0), V(0, 0, 1), g[3]), False)
        else:
            sk.addGeometry(Part.Point(V(g[1], g[2], 0)), True)
    for c in fs['con']:
        args = [c[1]]
        for a in c[2]:
            args.append(a)
        idx = sk.addConstraint(Sketcher.Constraint(*args))
        if c[0] is not None:
            sk.renameConstraint(idx, c[0])
            if c[3] is not None:
                sk.setExpression('Constraints.' + c[0], c[3])
    for o in fs['off']:
        sk.setExpression(pre + o[0], o[1])
    ft = body.newObject(fs['ftype'], fs['fname'])
    ft.Profile = sk
    ft.Type = fs['mode']
    if fs['mode'] == 'Length':
        ft.Length = fs['length']
        if fs['lexpr'] is not None:
            ft.setExpression('Length', fs['lexpr'])
    if fs['sym']:
        if 'SideType' in ft.PropertiesList:
            for e in ft.getEnumerationsOfProperty('SideType'):
                if 'ymm' in e:
                    ft.SideType = e
        else:
            ft.Midplane = True
    if 'Refine' in ft.PropertiesList:
        ft.Refine = True
    sk.Visibility = False
    built.append((sk, ft))

body.Tip = built[-1][1]
for pair in built[:-1]:
    pair[1].Visibility = False

doc.recompute()
doc.recompute()
doc.saveAs('/app/answer.FCStd')

# ---------------- diagnostics ----------------
print('TIP', body.Tip.Name)
bad = []
for o in doc.Objects:
    if 'Invalid' in o.State or 'Error' in o.State:
        bad.append(o.Name)
print('INVALID_OBJECTS', bad)
for pair in built:
    sk = pair[0]
    ft = pair[1]
    fcs = 'na'
    if 'FullyConstrained' in sk.PropertiesList:
        fcs = str(sk.FullyConstrained)
    print('SKETCH', sk.Name, sk.State, 'map', sk.MapMode, 'fully', fcs, 'ngeo', len(sk.Geometry), 'ncon', len(sk.Constraints))
    print('  PLACEMENT', sk.Placement)
    side = 'na'
    if 'SideType' in ft.PropertiesList:
        side = 'SideType ' + str(ft.SideType)
    elif 'Midplane' in ft.PropertiesList:
        side = 'Midplane ' + str(ft.Midplane)
    if ft.Shape.isNull():
        print('FEATURE', ft.Name, ft.State, 'NULL', side)
    else:
        fb = ft.Shape.BoundBox
        print('FEATURE', ft.Name, ft.State, 'valid', ft.Shape.isValid(), 'solids', len(ft.Shape.Solids), 'vol', round(ft.Shape.Volume, 3), side, 'xrange', round(fb.XMin, 3), round(fb.XMax, 3))
    print('  SOLVE', sk.solve())

Vexp = (FL * FT + WT * (LL - FT)) * W
Vexp = Vexp - CL * CW * FT
Vexp = Vexp - 4.0 * math.pi * (MHD * 0.5) ** 2 * FT
Vexp = Vexp + (ARC * W + 0.5 * math.pi * R * R) * PT
Vexp = Vexp - min(PT * 0.5, WT) * LL * W
Vexp = Vexp - math.pi * (SBD * 0.5) ** 2 * PT
Vexp = Vexp - 4.0 * math.pi * (SHD * 0.5) ** 2 * PT

shape = body.Shape
if shape.isNull():
    print('BODY NULL')
else:
    bb = shape.BoundBox
    print('BODY valid', shape.isValid(), 'solids', len(shape.Solids), 'faces', len(shape.Faces))
    print('VOLUME', round(shape.Volume, 3), 'EXPECTED', round(Vexp, 3))
    print('BBOX', round(bb.XMin, 3), round(bb.XMax, 3), round(bb.YMin, 3), round(bb.YMax, 3), round(bb.ZMin, 3), round(bb.ZMax, 3))
    print('BBOX_EXPECTED', round(FLX, 3), round(FLX + FL + PT * 0.5, 3), round(FOY - ARC - R, 3), round(FOY, 3), 0.0, round(W, 3))
    xw = FLX + FL
    tests = [
        ('flange_solid', V(FLX + 2.0, FOY - 1.0, 2.0), True),
        ('recess_void', V(FLX + FL * 0.5, FOY - 1.0, R), False),
        ('left_mount_hole_void', V(FLX + LHO, FOY - 1.0, zA), False),
        ('right_mount_hole_void', V(FLX + FL - RHO, FOY - 1.0, zB), False),
        ('between_mount_holes_solid', V(FLX + LHO, FOY - 1.0, R), True),
        ('web_solid', V(xw - 1.0, 0.0, R), True),
        ('plate_outer_half_solid', V(xw + 1.0, -10.0, R), True),
        ('beyond_plate_void', V(xw + PT * 0.5 + 0.5, -10.0, R), False),
        ('plate_below_web_solid', V(xw - 1.0, FOY - LL - 10.0, 2.0), True),
        ('inside_web_void', V(xw - WT - 0.5, 0.0, R), False),
        ('center_bore_void', V(xw, FOY - ARC, R), False),
        ('left_servo_hole_void', V(xw + 1.0, FOY - ARC + SLX, R + SHPY), False),
        ('right_servo_hole_void', V(xw - 1.0, FOY - ARC + SRX, R + SHPY), False),
        ('top_servo_hole_void', V(xw - 1.5, FOY - ARC + SVPX, R + STY), False),
        ('bottom_servo_hole_void', V(xw + 1.5, FOY - ARC + SVPX, R + SBY), False),
        ('round_tip_solid', V(xw, FOY - ARC - R + 0.3, R), True),
        ('round_corner_void', V(xw, FOY - ARC - R + 0.3, 0.5), False),
        ('plate_web_solid', V(xw, FOY - ARC + 6.0, R + 6.0), True),
    ]
    for t in tests:
        res = shape.isInside(t[1], 1e-6, True)
        print('PT', t[0], res, 'want', t[2], 'OK' if res == t[2] else 'MISMATCH')
