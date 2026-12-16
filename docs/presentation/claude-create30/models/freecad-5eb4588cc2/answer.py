import FreeCAD, Part, Sketcher, math

doc = FreeCAD.newDocument('GroovedHeadPin')
V = FreeCAD.Vector

params = [
    ('rod_diameter', 8.0),
    ('rod_length', 112.3),
    ('shoulder_diameter', 19.6),
    ('shoulder_length', 6.5),
    ('shoulder_edge_chamfer_length', 0.3),
    ('piston_head_outer_diameter', 20.0),
    ('piston_head_first_groove_diameter', 11.0),
    ('piston_head_first_groove_width', 3.5),
    ('piston_head_second_groove_diameter', 14.0),
    ('piston_head_second_groove_width', 2.4),
    ('piston_head_first_groove_to_recess_boss_axial_gap', 5.0),
    ('piston_head_first_to_second_groove_axial_gap', 1.0),
    ('piston_head_groove_outer_fillet_radius', 0.3),
    ('piston_head_groove_inner_fillet_radius', 0.2),
    ('piston_head_recess_boss_diameter', 18.0),
    ('piston_head_recess_boss_length', 1.0),
    ('piston_head_end_chamfer_length', 0.3),
    ('rod_extension_length', 4.4),
    ('taper_axial_length', 1.1),
    ('shallow_groove_diameter', 5.8),
    ('shallow_groove_length', 2.0),
    ('tip_diameter', 6.0),
    ('tip_length', 13.0),
    ('tip_end_diameter', 4.77),
    ('tip_end_chamfer_axial_length', 0.61),
    ('trapezoidal_flat_depth', 1.0),
    ('trapezoidal_flat_width', 3.0),
    ('trapezoidal_flat_flank_angle', 135.0),
    ('groove_cutter_clearance', 1.0),
    ('flat_cutter_clearance', 1.0),
]

# Parameter spreadsheet driving all features through expressions
sheet = doc.addObject('Spreadsheet::Sheet', 'Params')
sheet.set('A1', 'Parameter')
sheet.set('B1', 'Value')
P = {}
row = 2
for item in params:
    P[item[0]] = item[1]
    cell = 'B' + str(row)
    sheet.set('A' + str(row), item[0])
    if item[0] == 'trapezoidal_flat_flank_angle':
        sheet.set(cell, '=' + str(item[1]) + ' deg')
    else:
        sheet.set(cell, str(item[1]))
    sheet.setAlias(cell, item[0])
    row += 1
doc.recompute()

# Derived radii and axial stations (datum z = 0 at rod and rod-extension junction)
r_te = P['tip_end_diameter'] * 0.5
r_tip = P['tip_diameter'] * 0.5
r_sg = P['shallow_groove_diameter'] * 0.5
r_rod = P['rod_diameter'] * 0.5
r_sh = P['shoulder_diameter'] * 0.5
r_head = P['piston_head_outer_diameter'] * 0.5
r_g1 = P['piston_head_first_groove_diameter'] * 0.5
r_g2 = P['piston_head_second_groove_diameter'] * 0.5
r_boss = P['piston_head_recess_boss_diameter'] * 0.5
z_ext = -P['rod_extension_length']
z_tap = z_ext - P['taper_axial_length']
z_sg = z_tap - P['shallow_groove_length']
z_tip = z_sg - P['tip_length']
z_tch = z_tip + P['tip_end_chamfer_axial_length']
z_sh0 = P['rod_length']
z_h0 = z_sh0 + P['shoulder_length']
z_g1e = z_h0 + P['piston_head_first_groove_width']
z_g2s = z_g1e + P['piston_head_first_to_second_groove_axial_gap']
z_g2e = z_g2s + P['piston_head_second_groove_width']
z_b0 = z_g1e + P['piston_head_first_groove_to_recess_boss_axial_gap']
z_end = z_b0 + P['piston_head_recess_boss_length']

body = doc.addObject('PartDesign::Body', 'Body')
body.Label = 'GroovedHeadPin'
xz = None
yz = None
for of in body.Origin.OriginFeatures:
    if of.Role == 'XZ_Plane':
        xz = of
    if of.Role == 'YZ_Plane':
        yz = of
print('planes', xz.Name, yz.Name)

# 1. Base turned profile (sketch X = radius, sketch Y = axial position)
sk = body.newObject('Sketcher::SketchObject', 'PinProfileSketch')
sk.AttachmentSupport = [(xz, '')]
sk.MapMode = 'FlatFace'
pts = [(0.0, z_tip), (r_te, z_tip), (r_tip, z_tch), (r_tip, z_sg), (r_sg, z_sg),
       (r_sg, z_tap), (r_rod, z_ext), (r_rod, z_sh0), (r_sh, z_sh0), (r_sh, z_h0),
       (r_head, z_h0), (r_head, z_b0), (r_boss, z_b0), (r_boss, z_end), (0.0, z_end)]
n = len(pts)
for i in range(n):
    a = pts[i]
    b = pts[(i + 1) % n]
    sk.addGeometry(Part.LineSegment(V(a[0], a[1], 0), V(b[0], b[1], 0)), False)
for i in range(n):
    sk.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % n, 1))
for i in [0, 3, 7, 9, 11, 13]:
    sk.addConstraint(Sketcher.Constraint('Horizontal', i))
for i in [2, 4, 6, 8, 10, 12, 14]:
    sk.addConstraint(Sketcher.Constraint('Vertical', i))
sk.addConstraint(Sketcher.Constraint('PointOnObject', 14, 1, -2))
dims = [
    ('tip_end_radius', Sketcher.Constraint('DistanceX', 0, r_te), 'Params.tip_end_diameter * 0.5'),
    ('tip_radius', Sketcher.Constraint('DistanceX', -1, 1, 2, 1, r_tip), 'Params.tip_diameter * 0.5'),
    ('shallow_groove_radius', Sketcher.Constraint('DistanceX', -1, 1, 4, 1, r_sg), 'Params.shallow_groove_diameter * 0.5'),
    ('rod_radius', Sketcher.Constraint('DistanceX', -1, 1, 6, 1, r_rod), 'Params.rod_diameter * 0.5'),
    ('shoulder_radius', Sketcher.Constraint('DistanceX', -1, 1, 8, 1, r_sh), 'Params.shoulder_diameter * 0.5'),
    ('head_outer_radius', Sketcher.Constraint('DistanceX', -1, 1, 10, 1, r_head), 'Params.piston_head_outer_diameter * 0.5'),
    ('boss_radius', Sketcher.Constraint('DistanceX', -1, 1, 12, 1, r_boss), 'Params.piston_head_recess_boss_diameter * 0.5'),
    ('rod_extension_length', Sketcher.Constraint('DistanceY', 6, 1, -1, 1, -z_ext), 'Params.rod_extension_length'),
    ('rod_length', Sketcher.Constraint('DistanceY', -1, 1, 7, 1, z_sh0), 'Params.rod_length'),
    ('shoulder_length', Sketcher.Constraint('DistanceY', 8, z_h0 - z_sh0), 'Params.shoulder_length'),
    ('head_land_length', Sketcher.Constraint('DistanceY', 10, z_b0 - z_h0), 'Params.piston_head_first_groove_width + Params.piston_head_first_groove_to_recess_boss_axial_gap'),
    ('boss_length', Sketcher.Constraint('DistanceY', 12, z_end - z_b0), 'Params.piston_head_recess_boss_length'),
    ('taper_axial_length', Sketcher.Constraint('DistanceY', 5, z_ext - z_tap), 'Params.taper_axial_length'),
    ('shallow_groove_length', Sketcher.Constraint('DistanceY', 4, z_tap - z_sg), 'Params.shallow_groove_length'),
    ('tip_length', Sketcher.Constraint('DistanceY', 0, 1, 3, 1, z_sg - z_tip), 'Params.tip_length'),
    ('tip_end_chamfer_axial_length', Sketcher.Constraint('DistanceY', 1, z_tch - z_tip), 'Params.tip_end_chamfer_axial_length'),
]
for d in dims:
    ci = sk.addConstraint(d[1])
    sk.renameConstraint(ci, d[0])
    sk.setExpression('Constraints.' + d[0], d[2])

rev = body.newObject('PartDesign::Revolution', 'PinRevolution')
rev.Profile = sk
rev.ReferenceAxis = (sk, ['V_Axis'])
rev.Angle = 360.0
doc.recompute()
rb = rev.Shape.BoundBox
zs = 1.0
if abs(rb.ZMax - z_end) > 0.01 and abs(rb.ZMin + z_end) < 0.01:
    zs = -1.0
print('PinRevolution', rev.Shape.isValid(), round(rev.Shape.Volume, 3), round(rb.ZMin, 4), round(rb.ZMax, 4), round(rb.XMax, 4), 'zs', zs)

# 2. Piston head circumferential grooves
xc = r_head + P['groove_cutter_clearance']
gspecs = [
    ('FirstGroove', r_g1, z_h0, z_g1e, 'Params.piston_head_first_groove_diameter * 0.5',
     'Params.rod_length + Params.shoulder_length', 'Params.piston_head_first_groove_width'),
    ('SecondGroove', r_g2, z_g2s, z_g2e, 'Params.piston_head_second_groove_diameter * 0.5',
     'Params.rod_length + Params.shoulder_length + Params.piston_head_first_groove_width + Params.piston_head_first_to_second_groove_axial_gap',
     'Params.piston_head_second_groove_width'),
]
prev = rev
sketches = [sk]
for gs in gspecs:
    gsk = body.newObject('Sketcher::SketchObject', gs[0] + 'Sketch')
    gsk.AttachmentSupport = [(xz, '')]
    gsk.MapMode = 'FlatFace'
    rp = [(gs[1], gs[2]), (xc, gs[2]), (xc, gs[3]), (gs[1], gs[3])]
    for i in range(4):
        a = rp[i]
        b = rp[(i + 1) % 4]
        gsk.addGeometry(Part.LineSegment(V(a[0], a[1], 0), V(b[0], b[1], 0)), False)
    for i in range(4):
        gsk.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % 4, 1))
    gsk.addConstraint(Sketcher.Constraint('Horizontal', 0))
    gsk.addConstraint(Sketcher.Constraint('Horizontal', 2))
    gsk.addConstraint(Sketcher.Constraint('Vertical', 1))
    gsk.addConstraint(Sketcher.Constraint('Vertical', 3))
    gdims = [
        ('groove_bottom_radius', Sketcher.Constraint('DistanceX', -1, 1, 0, 1, gs[1]), gs[4]),
        ('groove_start_position', Sketcher.Constraint('DistanceY', -1, 1, 0, 1, gs[2]), gs[5]),
        ('groove_width', Sketcher.Constraint('DistanceY', 1, gs[3] - gs[2]), gs[6]),
        ('cutter_outer_radius', Sketcher.Constraint('DistanceX', -1, 1, 0, 2, xc), 'Params.piston_head_outer_diameter * 0.5 + Params.groove_cutter_clearance'),
    ]
    for d in gdims:
        ci = gsk.addConstraint(d[1])
        gsk.renameConstraint(ci, d[0])
        gsk.setExpression('Constraints.' + d[0], d[2])
    gr = body.newObject('PartDesign::Groove', gs[0])
    gr.Profile = gsk
    gr.ReferenceAxis = (gsk, ['V_Axis'])
    gr.Angle = 360.0
    doc.recompute()
    print(gs[0], gr.Shape.isValid(), round(gr.Shape.Volume, 3))
    sketches.append(gsk)
    prev = gr

# 3. Chamfers and groove fillets on edges located by radius and axial station
dspecs = [
    ('ShoulderChamfer', 'PartDesign::Chamfer', [(r_sh, z_sh0), (r_sh, z_h0)],
     P['shoulder_edge_chamfer_length'], 'Params.shoulder_edge_chamfer_length'),
    ('HeadEndChamfer', 'PartDesign::Chamfer', [(r_boss, z_end)],
     P['piston_head_end_chamfer_length'], 'Params.piston_head_end_chamfer_length'),
    ('GrooveOuterFillet', 'PartDesign::Fillet', [(r_head, z_g1e), (r_head, z_g2s), (r_head, z_g2e)],
     P['piston_head_groove_outer_fillet_radius'], 'Params.piston_head_groove_outer_fillet_radius'),
    ('GrooveInnerFillet', 'PartDesign::Fillet', [(r_g1, z_h0), (r_g1, z_g1e), (r_g2, z_g2s), (r_g2, z_g2e)],
     P['piston_head_groove_inner_fillet_radius'], 'Params.piston_head_groove_inner_fillet_radius'),
]
for ds in dspecs:
    names = []
    k = 0
    for e in prev.Shape.Edges:
        k += 1
        if e.Length > 0.001:
            cv = e.Curve
            if isinstance(cv, Part.Circle):
                bb = e.BoundBox
                for t in ds[2]:
                    if abs(cv.Radius - t[0]) < 0.0001 and abs(bb.ZMin - zs * t[1]) < 0.0001 and bb.ZLength < 0.0001:
                        names.append('Edge' + str(k))
    f = body.newObject(ds[1], ds[0])
    f.Base = (prev, names)
    if ds[1] == 'PartDesign::Chamfer':
        f.Size = ds[3]
        f.setExpression('Size', ds[4])
    else:
        f.Radius = ds[3]
        f.setExpression('Radius', ds[4])
    doc.recompute()
    print(ds[0], names, f.Shape.isValid(), round(f.Shape.Volume, 3))
    prev = f

# 4. Two perpendicular pairs of trapezoidal flats on the rod extension
xf = r_rod - P['trapezoidal_flat_depth']
xo = r_rod + P['flat_cutter_clearance']
ya = z_tap
yb = z_tap + P['trapezoidal_flat_width']
ang = P['trapezoidal_flat_flank_angle']
dyf = (xo - xf) / math.tan(math.radians(180.0 - ang))
trap = [(xf, ya), (xf, yb), (xo, yb + dyf), (xo, ya - dyf)]
pspecs = [('FlatPairXSketch', 'FlatPairX', xz), ('FlatPairYSketch', 'FlatPairY', yz)]
for ps in pspecs:
    psk = body.newObject('Sketcher::SketchObject', ps[0])
    psk.AttachmentSupport = [(ps[2], '')]
    psk.MapMode = 'FlatFace'
    for sgn in [1.0, -1.0]:
        for i in range(4):
            a = trap[i]
            b = trap[(i + 1) % 4]
            psk.addGeometry(Part.LineSegment(V(sgn * a[0], a[1], 0), V(sgn * b[0], b[1], 0)), False)
    for i in range(4):
        psk.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % 4, 1))
        psk.addConstraint(Sketcher.Constraint('Coincident', 4 + i, 2, 4 + (i + 1) % 4, 1))
    psk.addConstraint(Sketcher.Constraint('Vertical', 0))
    psk.addConstraint(Sketcher.Constraint('Vertical', 2))
    pdims = [
        ('flat_bottom_offset', Sketcher.Constraint('DistanceX', -1, 1, 0, 1, xf),
         'Params.rod_diameter * 0.5 - Params.trapezoidal_flat_depth'),
        ('flat_start_position', Sketcher.Constraint('DistanceY', 0, 1, -1, 1, -ya),
         'Params.rod_extension_length + Params.taper_axial_length'),
        ('flat_width', Sketcher.Constraint('DistanceY', 0, yb - ya), 'Params.trapezoidal_flat_width'),
        ('rod_side_flank_angle', Sketcher.Constraint('Angle', 0, 2, 1, 1, math.radians(ang)),
         'Params.trapezoidal_flat_flank_angle'),
        ('tip_side_flank_angle', Sketcher.Constraint('Angle', 3, 2, 0, 1, math.radians(ang)),
         'Params.trapezoidal_flat_flank_angle'),
        ('cutter_outer_offset', Sketcher.Constraint('DistanceX', -1, 1, 2, 1, xo),
         'Params.rod_diameter * 0.5 + Params.flat_cutter_clearance'),
    ]
    for d in pdims:
        ci = psk.addConstraint(d[1])
        psk.renameConstraint(ci, d[0])
        psk.setExpression('Constraints.' + d[0], d[2])
    for i in range(4):
        psk.addConstraint(Sketcher.Constraint('Symmetric', i, 1, 4 + i, 1, -2))
    pk = body.newObject('PartDesign::Pocket', ps[1])
    pk.Profile = psk
    pk.Type = 'ThroughAll'
    plist = pk.PropertiesList
    if 'SideType' in plist:
        for so in pk.getEnumerationsOfProperty('SideType'):
            if 'ymmetric' in so:
                pk.SideType = so
    else:
        pk.Midplane = True
    doc.recompute()
    print(ps[1], 'SideType' in plist, 'Midplane' in plist, pk.Shape.isValid(), round(pk.Shape.Volume, 3))
    for g in psk.Geometry:
        print('  seg', round(g.StartPoint.x, 4), round(g.StartPoint.y, 4), round(g.EndPoint.x, 4), round(g.EndPoint.y, 4))
    sketches.append(psk)
    prev = pk

# Diagnostics
for s in sketches:
    fc = 'na'
    if 'FullyConstrained' in s.PropertiesList:
        fc = s.FullyConstrained
    print('sketch', s.Name, s.solve(), fc)
doc.recompute()
for o in body.Group:
    print('obj', o.Name, o.TypeId, o.State)
fin = body.Shape
print('final', fin.isValid(), len(fin.Solids), round(fin.Volume, 3), round(fin.Area, 3), 'expected volume approx 10009.76')
fb = fin.BoundBox
print('bbox', round(fb.XMin, 4), round(fb.XMax, 4), round(fb.YMin, 4), round(fb.YMax, 4), round(fb.ZMin, 4), round(fb.ZMax, 4))
for zz in [-20.4, -19.0, -7.0, -5.0, -3.0, -2.0, -1.0, 50.0, 115.0, 120.0, 122.8, 124.5, 126.5, 127.8]:
    ws = fin.slice(V(0, 0, 1), zs * zz)
    if len(ws) > 0:
        cb = Part.Compound(ws).BoundBox
        print('slice', zz, len(ws), round(cb.XMin, 4), round(cb.XMax, 4), round(cb.YMin, 4), round(cb.YMax, 4))
    else:
        print('slice', zz, 'none')
doc.recompute()
doc.saveAs('/app/answer.FCStd')
print('saved')
