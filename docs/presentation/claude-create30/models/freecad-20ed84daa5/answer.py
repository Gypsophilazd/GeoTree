import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
C = Sketcher.Constraint
doc = FreeCAD.newDocument('PentalobeDriverBit')
body = doc.addObject('PartDesign::Body', 'Body')

# ---- key parameters (mm, degrees) ----
driver_bit_overall_length = 40.13
full_revolution_angle = 360.0
rear_section_radius = 1.75
rear_taper_axial_length = 0.38
main_shank_radius = 1.98
main_shank_length = 20.32
reduced_shank_transition_length = 0.99
reduced_shank_radius = 0.99
tip_taper_axial_length = 5.08
ring_groove_count = 2
ring_groove_arc_radius = 0.64
first_ring_groove_axial_offset = 6.40
ring_groove_pitch = 3.10
ring_groove_half_angle = 36.8698976
driver_lobe_count = 5
driver_lobe_root_arc_radius = 0.05
driver_lobe_root_center_radial_offset = 0.38
driver_lobe_outer_arc_radius = 0.61
driver_lobe_outer_half_angle = 19.4989779
driver_lobe_sweep_path_arc_radius = 25.40
driver_lobe_sweep_path_center_x = 42.91
driver_lobe_sweep_path_center_y = 25.63
driver_lobe_sweep_path_start_angle = -108.5085355
driver_lobe_sweep_path_end_angle = -96.2678608
driver_profile_extrusion_height = 1.52
driver_profile_z_offset = -0.76
driver_crown_axial_center = 12.98
driver_crown_half_width = 2.06
driver_crown_arc_radius = 4.42
driver_crown_base_radius = 1.44
driver_lobe_cutout_arc_radius = 2.72
driver_lower_lobe_cutout_half_angle = 44.71061805
# the tip end face carries the driver profile, its rim is the lobe outer arc
tip_end_radius = driver_lobe_outer_arc_radius

L = driver_bit_overall_length
R0 = rear_section_radius
R1 = main_shank_radius
R2 = reduced_shank_radius
NZ = V(0, 0, 1)
TOL = 1e-6

xy_plane = None
xz_plane = None
yz_plane = None
x_axis = None
for feat in body.Origin.OriginFeatures:
    role = feat.Role
    if role == 'XY_Plane':
        xy_plane = feat
    elif role == 'XZ_Plane':
        xz_plane = feat
    elif role == 'YZ_Plane':
        yz_plane = feat
    elif role == 'X_Axis':
        x_axis = feat

# entries: sketch, geometry list, minimal constraints, full dimensional constraints
sketch_plan = []

# ---- 1. axial half profile revolved about the bit axis ----
shank_sk = body.newObject('Sketcher::SketchObject', 'ShankProfileSketch')
shank_sk.AttachmentSupport = [(xy_plane, '')]
shank_sk.MapMode = 'FlatFace'
gh = math.radians(ring_groove_half_angle)
g_dx = ring_groove_arc_radius * math.cos(gh)
g_cy = R1 + ring_groove_arc_radius * math.sin(gh)
x_red = main_shank_length + reduced_shank_transition_length
x_tip0 = L - tip_taper_axial_length
geo = []
geo.append(Part.LineSegment(V(0, 0, 0), V(0, R0, 0)))
geo.append(Part.LineSegment(V(0, R0, 0), V(rear_taper_axial_length, R1, 0)))
xcur = rear_taper_axial_length
shank_line_ids = []
groove_arc_ids = []
for i in range(ring_groove_count):
    gx = first_ring_groove_axial_offset + i * ring_groove_pitch
    shank_line_ids.append(len(geo))
    geo.append(Part.LineSegment(V(xcur, R1, 0), V(gx - g_dx, R1, 0)))
    groove_arc_ids.append(len(geo))
    geo.append(Part.ArcOfCircle(Part.Circle(V(gx, g_cy, 0), NZ, ring_groove_arc_radius), math.pi + gh, 2.0 * math.pi - gh))
    xcur = gx + g_dx
shank_line_ids.append(len(geo))
geo.append(Part.LineSegment(V(xcur, R1, 0), V(main_shank_length, R1, 0)))
i_trans = len(geo)
geo.append(Part.LineSegment(V(main_shank_length, R1, 0), V(x_red, R2, 0)))
i_red = len(geo)
geo.append(Part.LineSegment(V(x_red, R2, 0), V(x_tip0, R2, 0)))
i_tip = len(geo)
geo.append(Part.LineSegment(V(x_tip0, R2, 0), V(L, tip_end_radius, 0)))
i_end = len(geo)
geo.append(Part.LineSegment(V(L, tip_end_radius, 0), V(L, 0, 0)))
i_axis = len(geo)
geo.append(Part.LineSegment(V(L, 0, 0), V(0, 0, 0)))
ng = len(geo)
shank_sk.addGeometry(geo, False)
shank_base = []
for i in range(ng):
    shank_base.append(C('Coincident', i, 2, (i + 1) % ng, 1))
shank_full = list(shank_base)
shank_full.append(C('Coincident', i_axis, 2, -1, 1))
shank_full.append(C('Horizontal', i_axis))
shank_full.append(C('Vertical', 0))
shank_full.append(C('Vertical', i_end))
for li in shank_line_ids:
    shank_full.append(C('Horizontal', li))
shank_full.append(C('Horizontal', i_red))
shank_full.append(C('DistanceY', 0, 1, 0, 2, R0))
shank_full.append(C('DistanceX', 0, 2, 1, 2, rear_taper_axial_length))
shank_full.append(C('DistanceY', -1, 1, 1, 2, R1))
for k in range(ring_groove_count):
    ai = groove_arc_ids[k]
    shank_full.append(C('Radius', ai, ring_groove_arc_radius))
    if k == 0:
        shank_full.append(C('DistanceX', -1, 1, ai, 3, first_ring_groove_axial_offset))
    else:
        shank_full.append(C('DistanceX', groove_arc_ids[k - 1], 3, ai, 3, ring_groove_pitch))
    shank_full.append(C('DistanceX', ai - 1, 2, ai + 1, 1, 2.0 * g_dx))
    shank_full.append(C('DistanceY', -1, 1, ai + 1, 1, R1))
shank_full.append(C('DistanceX', -1, 1, i_trans, 1, main_shank_length))
shank_full.append(C('DistanceX', i_trans, 1, i_trans, 2, reduced_shank_transition_length))
shank_full.append(C('DistanceY', -1, 1, i_red, 1, R2))
shank_full.append(C('DistanceX', i_tip, 1, i_axis, 1, tip_taper_axial_length))
shank_full.append(C('DistanceX', -1, 1, i_axis, 1, L))
shank_full.append(C('DistanceY', i_end, 2, i_end, 1, tip_end_radius))
sketch_plan.append([shank_sk, geo, shank_base, shank_full])

rev = body.newObject('PartDesign::Revolution', 'ShankRevolution')
rev.Profile = shank_sk
rev.ReferenceAxis = (shank_sk, ['H_Axis'])
rev.Angle = full_revolution_angle

# ---- 2. crown pad on the main shank ----
cxc = driver_crown_axial_center
chw = driver_crown_half_width
xa = cxc - chw
xb = cxc + chw
yb = driver_crown_base_radius
c_h = math.sqrt(driver_crown_arc_radius ** 2 - chw ** 2)
c_cy = R1 - c_h
c_a = math.atan2(c_h, chw)
crown_sk = body.newObject('Sketcher::SketchObject', 'DriverCrownSketch')
crown_sk.AttachmentSupport = [(xy_plane, '')]
crown_sk.MapMode = 'FlatFace'
crown_sk.AttachmentOffset = FreeCAD.Placement(V(0, 0, driver_profile_z_offset), FreeCAD.Rotation())
cg = []
cg.append(Part.LineSegment(V(xa, yb, 0), V(xb, yb, 0)))
cg.append(Part.LineSegment(V(xb, yb, 0), V(xb, R1, 0)))
cg.append(Part.ArcOfCircle(Part.Circle(V(cxc, c_cy, 0), NZ, driver_crown_arc_radius), c_a, math.pi - c_a))
cg.append(Part.LineSegment(V(xa, R1, 0), V(xa, yb, 0)))
crown_sk.addGeometry(cg, False)
crown_base = [C('Coincident', 0, 2, 1, 1), C('Coincident', 1, 2, 2, 1), C('Coincident', 2, 2, 3, 1), C('Coincident', 3, 2, 0, 1)]
crown_full = list(crown_base)
crown_full.append(C('Horizontal', 0))
crown_full.append(C('Vertical', 1))
crown_full.append(C('Vertical', 3))
crown_full.append(C('Radius', 2, driver_crown_arc_radius))
crown_full.append(C('DistanceY', -1, 1, 0, 1, yb))
crown_full.append(C('DistanceY', -1, 1, 1, 2, R1))
crown_full.append(C('DistanceY', -1, 1, 3, 1, R1))
crown_full.append(C('DistanceX', -1, 1, 0, 1, xa))
crown_full.append(C('DistanceX', 0, 1, 0, 2, 2.0 * chw))
sketch_plan.append([crown_sk, cg, crown_base, crown_full])
crown = body.newObject('PartDesign::Pad', 'DriverCrown')
crown.Profile = crown_sk
crown.Length = driver_profile_extrusion_height

# ---- 3. circular segment cutout from the positive Z crown face ----
Rk = driver_lobe_cutout_arc_radius
k_h = math.sqrt(Rk ** 2 - chw ** 2)
k_cy = R1 + k_h
up_sk = body.newObject('Sketcher::SketchObject', 'CrownUpperCutoutSketch')
up_sk.AttachmentSupport = [(xy_plane, '')]
up_sk.MapMode = 'FlatFace'
up_sk.AttachmentOffset = FreeCAD.Placement(V(0, 0, driver_profile_z_offset + driver_profile_extrusion_height), FreeCAD.Rotation())
ua = math.atan2(-k_h, -chw)
ub = math.atan2(-k_h, chw)
ug = []
ug.append(Part.ArcOfCircle(Part.Circle(V(cxc, k_cy, 0), NZ, Rk), ua, ub))
ug.append(Part.LineSegment(V(xb, R1, 0), V(xa, R1, 0)))
up_sk.addGeometry(ug, False)
up_base = [C('Coincident', 0, 2, 1, 1), C('Coincident', 1, 2, 0, 1)]
up_full = list(up_base)
up_full.append(C('Horizontal', 1))
up_full.append(C('Radius', 0, Rk))
up_full.append(C('DistanceY', -1, 1, 1, 1, R1))
up_full.append(C('DistanceX', -1, 1, 1, 2, xa))
up_full.append(C('DistanceX', 1, 2, 1, 1, 2.0 * chw))
sketch_plan.append([up_sk, ug, up_base, up_full])
up_cut = body.newObject('PartDesign::Pocket', 'CrownUpperCutout')
up_cut.Profile = up_sk
up_cut.Type = 'ThroughAll'
up_cut.Reversed = True

# ---- 4. circular segment cutout from the negative Z crown face ----
lh = math.radians(driver_lower_lobe_cutout_half_angle)
la = -0.5 * math.pi - lh
lb = -0.5 * math.pi + lh
lx1 = cxc + Rk * math.cos(la)
ly1 = k_cy + Rk * math.sin(la)
lx2 = cxc + Rk * math.cos(lb)
ly2 = k_cy + Rk * math.sin(lb)
lo_sk = body.newObject('Sketcher::SketchObject', 'CrownLowerCutoutSketch')
lo_sk.AttachmentSupport = [(xy_plane, '')]
lo_sk.MapMode = 'FlatFace'
lo_sk.AttachmentOffset = FreeCAD.Placement(V(0, 0, driver_profile_z_offset), FreeCAD.Rotation())
lg = []
lg.append(Part.ArcOfCircle(Part.Circle(V(cxc, k_cy, 0), NZ, Rk), la, lb))
lg.append(Part.LineSegment(V(lx2, ly2, 0), V(lx1, ly1, 0)))
lo_sk.addGeometry(lg, False)
lo_base = [C('Coincident', 0, 2, 1, 1), C('Coincident', 1, 2, 0, 1)]
lo_full = list(lo_base)
lo_full.append(C('Horizontal', 1))
lo_full.append(C('Radius', 0, Rk))
lo_full.append(C('DistanceX', -1, 1, 0, 3, cxc))
lo_full.append(C('DistanceY', -1, 1, 0, 3, k_cy))
lo_full.append(C('DistanceX', 1, 2, 1, 1, lx2 - lx1))
sketch_plan.append([lo_sk, lg, lo_base, lo_full])
lo_cut = body.newObject('PartDesign::Pocket', 'CrownLowerCutout')
lo_cut.Profile = lo_sk
lo_cut.Type = 'ThroughAll'
lo_cut.Reversed = False

# ---- 5. mirrored crown counterpart across the XZ plane ----
mir = body.newObject('PartDesign::Mirrored', 'CrownMirror')
mir.Originals = [crown, up_cut, lo_cut]
mir.MirrorPlane = (xz_plane, [''])
mir.BaseFeature = lo_cut
body.Tip = mir

# ---- 6. driver lobe groove: tip face profile swept along an arc path ----
lobe_sk = body.newObject('Sketcher::SketchObject', 'DriverLobeProfileSketch')
lobe_sk.AttachmentSupport = [(yz_plane, '')]
lobe_sk.MapMode = 'FlatFace'
lobe_sk.AttachmentOffset = FreeCAD.Placement(V(0, 0, L), FreeCAD.Rotation())
oh = math.radians(driver_lobe_outer_half_angle)
Ro = driver_lobe_outer_arc_radius
rr = driver_lobe_root_arc_radius
rc = driver_lobe_root_center_radial_offset
ex = Ro * math.cos(oh)
ez = Ro * math.sin(oh)
tpa = math.atan2(ez, ex - rc) + math.acos(rr / math.hypot(ex - rc, ez))
tx = rc + rr * math.cos(tpa)
tz = rr * math.sin(tpa)
pg = []
pg.append(Part.ArcOfCircle(Part.Circle(V(0, 0, 0), NZ, Ro), -oh, oh))
pg.append(Part.LineSegment(V(ex, ez, 0), V(tx, tz, 0)))
pg.append(Part.ArcOfCircle(Part.Circle(V(rc, 0, 0), NZ, rr), tpa, 2.0 * math.pi - tpa))
pg.append(Part.LineSegment(V(tx, -tz, 0), V(ex, -ez, 0)))
lobe_sk.addGeometry(pg, False)
lobe_base = [C('Coincident', 0, 2, 1, 1), C('Coincident', 1, 2, 2, 1), C('Coincident', 2, 2, 3, 1), C('Coincident', 3, 2, 0, 1)]
lobe_full = [C('Coincident', 0, 2, 1, 1), C('Tangent', 1, 2, 2, 1), C('Tangent', 2, 2, 3, 1), C('Coincident', 3, 2, 0, 1)]
lobe_full.append(C('Coincident', 0, 3, -1, 1))
lobe_full.append(C('Radius', 0, Ro))
lobe_full.append(C('Radius', 2, rr))
lobe_full.append(C('PointOnObject', 2, 3, -1))
lobe_full.append(C('DistanceX', -1, 1, 2, 3, rc))
lobe_full.append(C('DistanceY', -1, 1, 0, 2, ez))
lobe_full.append(C('DistanceY', 0, 1, -1, 1, ez))
sketch_plan.append([lobe_sk, pg, lobe_base, lobe_full])
print('LOBE SIDE ANGLE', math.degrees(math.atan2(ez - tz, ex - tx)))

path_sk = body.newObject('Sketcher::SketchObject', 'DriverLobeSweepPath')
path_sk.AttachmentSupport = [(xy_plane, '')]
path_sk.MapMode = 'FlatFace'
pcx = driver_lobe_sweep_path_center_x
pcy = driver_lobe_sweep_path_center_y
prad = driver_lobe_sweep_path_arc_radius
path_geo = [Part.ArcOfCircle(Part.Circle(V(pcx, pcy, 0), NZ, prad), math.radians(driver_lobe_sweep_path_start_angle), math.radians(driver_lobe_sweep_path_end_angle))]
path_sk.addGeometry(path_geo, False)
path_full = [C('DistanceX', -1, 1, 0, 3, pcx), C('DistanceY', -1, 1, 0, 3, pcy), C('Radius', 0, prad)]
sketch_plan.append([path_sk, path_geo, [], path_full])

groove = body.newObject('PartDesign::SubtractivePipe', 'DriverLobeGroove')
groove.Profile = lobe_sk
groove.Spine = (path_sk, ['Edge1'])
groove.Mode = 'Standard'
groove.Transition = 'Transformed'

# ---- 7. five lobes over a full revolution about the bit axis ----
pattern = body.newObject('PartDesign::PolarPattern', 'DriverLobePattern')
pattern.Originals = [groove]
pattern.Axis = (x_axis, [''])
pattern.Angle = full_revolution_angle
pattern.Occurrences = driver_lobe_count
pattern.BaseFeature = groove
body.Tip = pattern

# ---- 8. dimensional constraints with fallback to topology-only constraints ----
for item in sketch_plan:
    sk = item[0]
    glist = item[1]
    sk.addConstraint(item[3])
    res = sk.solve()
    moved = 0.0
    if res == 0:
        for gi in range(len(glist)):
            gnew = sk.Geometry[gi]
            moved = max(moved, (gnew.StartPoint - glist[gi].StartPoint).Length, (gnew.EndPoint - glist[gi].EndPoint).Length)
    print('SKETCH', sk.Name, 'solve', res, 'constraints', len(sk.Constraints), 'moved', moved)
    if res != 0 or moved > 1e-7:
        print('FALLBACK', sk.Name)
        while len(sk.Constraints) > 0:
            sk.delConstraint(len(sk.Constraints) - 1)
        while len(sk.Geometry) > 0:
            sk.delGeometry(len(sk.Geometry) - 1)
        sk.addGeometry(glist, False)
        if len(item[2]) > 0:
            sk.addConstraint(item[2])
        print('FALLBACK SOLVE', sk.Name, sk.solve(), len(sk.Constraints))

doc.recompute()

pl = lobe_sk.Placement
ok_pl = (pl.Base - V(L, 0, 0)).Length < TOL and (pl.Rotation.multVec(V(1, 0, 0)) - V(0, 1, 0)).Length < TOL and (pl.Rotation.multVec(V(0, 1, 0)) - V(0, 0, 1)).Length < TOL
if not ok_pl:
    lobe_sk.MapMode = 'Deactivated'
    lobe_sk.Placement = FreeCAD.Placement(V(L, 0, 0), FreeCAD.Rotation(V(1, 1, 1), 120))
    doc.recompute()
print('LOBE SKETCH', ok_pl, lobe_sk.Placement)

# direction self check of the through all cutouts
if (not up_cut.Shape.isNull()) and (up_cut.Shape.isInside(V(cxc, 1.5, 1.0), TOL, True) or (not up_cut.Shape.isInside(V(cxc, 1.9, 0.0), TOL, True))):
    up_cut.Reversed = not up_cut.Reversed
    doc.recompute()
    print('FLIP upper cutout')
if (not lo_cut.Shape.isNull()) and (lo_cut.Shape.isInside(V(cxc, 1.5, -1.0), TOL, True) or (not lo_cut.Shape.isInside(V(cxc, 1.5, 0.0), TOL, True))):
    lo_cut.Reversed = not lo_cut.Reversed
    doc.recompute()
    print('FLIP lower cutout')

doc.saveAs('/app/answer.FCStd')

# ---- diagnostics ----
print('TIP', body.Tip.Name)
for o in body.Group:
    bf = '-'
    if o.isDerivedFrom('PartDesign::Feature'):
        if o.BaseFeature is not None:
            bf = o.BaseFeature.Name
    print('FEATURE', o.Name, o.State, 'base', bf)
for o in [rev, crown, up_cut, lo_cut, mir, groove, pattern]:
    sh = o.Shape
    if sh.isNull():
        print('NULL', o.Name)
    else:
        print('VOL', o.Name, round(sh.Volume, 5), sh.isValid(), len(sh.Solids))
s = body.Shape
if not s.isNull():
    bb = s.BoundBox
    print('FINAL valid', s.isValid(), 'solids', len(s.Solids), 'vol', round(s.Volume, 5), 'area', round(s.Area, 5))
    print('BBOX', round(bb.XMin, 4), round(bb.XMax, 4), round(bb.YMin, 4), round(bb.YMax, 4), round(bb.ZMin, 4), round(bb.ZMax, 4))
    c72 = math.cos(math.radians(72.0))
    s72 = math.sin(math.radians(72.0))
    c144 = math.cos(math.radians(144.0))
    s144 = math.sin(math.radians(144.0))
    c36 = math.cos(math.radians(36.0))
    s36 = math.sin(math.radians(36.0))
    checks = [
        ['seed groove', V(40.0, 0.42, 0.0), False],
        ['groove 72', V(40.0, 0.42 * c72, 0.42 * s72), False],
        ['groove 144', V(40.0, 0.42 * c144, 0.42 * s144), False],
        ['groove 288', V(40.0, 0.42 * c72, -0.42 * s72), False],
        ['lobe 36', V(40.0, 0.5 * c36, 0.5 * s36), True],
        ['lobe 180', V(40.0, -0.5, 0.0), True],
        ['tip core', V(40.1, 0.0, 0.0), True],
        ['crown pY', V(cxc, 2.3, 0.0), True],
        ['crown nY', V(cxc, -2.3, 0.0), True],
        ['crown pY top in', V(cxc, 2.47, 0.0), True],
        ['crown nY top in', V(cxc, -2.47, 0.0), True],
        ['crown top out', V(cxc, 2.51, 0.0), False],
        ['crown z out', V(cxc, 2.2, 0.8), False],
        ['cut pY pZ', V(cxc, 1.5, 1.0), False],
        ['cut pY nZ', V(cxc, 1.5, -1.0), False],
        ['cut nY pZ', V(cxc, -1.5, 1.0), False],
        ['cut nY nZ', V(cxc, -1.5, -1.0), False],
        ['ring groove 1', V(first_ring_groove_axial_offset, 1.9, 0.0), False],
        ['ring groove 2', V(first_ring_groove_axial_offset + ring_groove_pitch, 1.9, 0.0), False],
        ['shank', V(5.0, 1.9, 0.0), True],
        ['reduced in', V(30.0, 0.95, 0.0), True],
        ['reduced out', V(30.0, 1.05, 0.0), False],
    ]
    for c in checks:
        print('CHECK', c[0], s.isInside(c[1], TOL, True), 'expect', c[2])
