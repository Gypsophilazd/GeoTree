import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
PL = FreeCAD.Placement
RO = FreeCAD.Rotation

doc = FreeCAD.newDocument("AngledConnectorHousing")
body = doc.addObject("PartDesign::Body", "Body")

# key parameters (mm, deg)
rear_thk = 10.0
side_count = 4
cc_off = 31.8198052
arc_r = 7.5
arc_start = 131.8103149
arc_end = -41.8103149
flat_len = 52.4592704
low_flat = -36.8198052
port_d = 60.0
overall = 52.52
port_len = 30.0
trans_end = overall - port_len
end_w = 24.5
end_h = 31.5
low_w = 24.05
low_h = 30.0
low_cx = -0.225
low_cy = -28.0
tap_near = 30.0
tap_far = 25.0
tap_len = 15.0
sf_pos = 34.52
sf_sp = 24.0
sf_d = 3.7
sf_cbd = 7.0
sf_cbdep = 21.0
cf_n = 4
cf_d = 5.0
cf_dep = 22.6
cf_cbd = 8.5
cf_cbdep = 12.52

port_r = port_d * 0.5
a = cc_off
b = -low_flat
h = a - math.sqrt(arc_r * arc_r - (b - a) * (b - a))
print("half flat", h, "given", flat_len * 0.5)

# rounded square vertices (flat end points), CCW starting on right flat
pts = []
for k in range(side_count):
    ang = math.radians(360.0 * k / side_count)
    ca = math.cos(ang)
    sa = math.sin(ang)
    for q in [(b, -h), (b, h)]:
        pts.append((q[0] * ca - q[1] * sa, q[0] * sa + q[1] * ca))
ctr = []
for k in range(side_count):
    ang = math.radians(45.0 + 360.0 * k / side_count)
    ctr.append((a * math.sqrt(2.0) * math.cos(ang), a * math.sqrt(2.0) * math.sin(ang)))

n_e = 2 * side_count
rs_geo = []
for k in range(side_count):
    p0 = pts[2 * k]
    p1 = pts[2 * k + 1]
    p2 = pts[(2 * k + 2) % n_e]
    c = ctr[k]
    rs_geo.append(Part.LineSegment(V(p0[0], p0[1], 0), V(p1[0], p1[1], 0)))
    t1 = math.atan2(p1[1] - c[1], p1[0] - c[0])
    t2 = math.atan2(p2[1] - c[1], p2[0] - c[0])
    if t2 <= t1:
        t2 = t2 + 2.0 * math.pi
    rs_geo.append(Part.ArcOfCircle(Part.Circle(V(c[0], c[1], 0), V(0, 0, 1), arc_r), t1, t2))
    print("corner arc", k, math.degrees(t1), math.degrees(t2))

# circle split into matching arcs for an untwisted loft
cs_geo = []
angs = []
for p in pts:
    angs.append(math.atan2(p[1], p[0]))
for i in range(n_e):
    t1 = angs[i]
    t2 = angs[(i + 1) % n_e]
    if t2 <= t1:
        t2 = t2 + 2.0 * math.pi
    cs_geo.append(Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), port_r), t1, t2))

# rear rounded-square section
s_rear = body.newObject("Sketcher::SketchObject", "RearProfileSketch")
s_rear.Placement = PL(V(0, 0, 0), RO())
for g in rs_geo:
    s_rear.addGeometry(g, False)
for i in range(n_e):
    s_rear.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % n_e, 1))
rear = body.newObject("PartDesign::Pad", "RearSection")
rear.Profile = s_rear
rear.Length = rear_thk

# transition loft rounded square to circle
s_lp = body.newObject("Sketcher::SketchObject", "TransitionProfileSketch")
s_lp.Placement = PL(V(0, 0, rear_thk), RO())
for g in rs_geo:
    s_lp.addGeometry(g, False)
for i in range(n_e):
    s_lp.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % n_e, 1))
s_ls = body.newObject("Sketcher::SketchObject", "TransitionSectionSketch")
s_ls.Placement = PL(V(0, 0, trans_end), RO())
for g in cs_geo:
    s_ls.addGeometry(g, False)
for i in range(n_e):
    s_ls.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % n_e, 1))
loft = body.newObject("PartDesign::AdditiveLoft", "Transition")
loft.Profile = s_lp
loft.Sections = [s_ls]
loft.Ruled = True

# polygons
end_pts = [(-end_w * 0.5, -end_h * 0.5), (end_w * 0.5, -end_h * 0.5), (end_w * 0.5, end_h * 0.5), (-end_w * 0.5, end_h * 0.5)]
tap_pts = [(-tap_near * 0.5, rear_thk), (tap_near * 0.5, rear_thk), (tap_far * 0.5, rear_thk + tap_len), (-tap_far * 0.5, rear_thk + tap_len)]
lx0 = low_cx - low_w * 0.5
lx1 = low_cx + low_w * 0.5
ly0 = low_cy - low_h * 0.5
ly1 = low_cy + low_h * 0.5
low_pts = [(lx0, ly0), (lx1, ly0), (lx1, ly1), (lx0, ly1)]
polys = {}
for item in [("end", end_pts), ("tap", tap_pts), ("low", low_pts)]:
    pp = item[1]
    gl = []
    for i in range(len(pp)):
        q0 = pp[i]
        q1 = pp[(i + 1) % len(pp)]
        gl.append(Part.LineSegment(V(q0[0], q0[1], 0), V(q1[0], q1[1], 0)))
    polys[item[0]] = gl

# circles
sf_c = [(-sf_sp * 0.5, sf_pos), (sf_sp * 0.5, sf_pos)]
cf_c = []
for k in range(cf_n):
    ang = math.radians(45.0 + 360.0 * k / cf_n)
    cf_c.append((a * math.sqrt(2.0) * math.cos(ang), a * math.sqrt(2.0) * math.sin(ang)))
circ = {}
for item in [("sfcb", sf_c, sf_cbd * 0.5), ("sfth", sf_c, sf_d * 0.5), ("cfcb", cf_c, cf_cbd * 0.5), ("cfth", cf_c, cf_d * 0.5), ("port", [(0.0, 0.0)], port_r)]:
    gl = []
    for c in item[1]:
        gl.append(Part.Circle(V(c[0], c[1], 0), V(0, 0, 1), item[2]))
    circ[item[0]] = gl

# side sketch frame: local x = -Y, local y = +Z, normal = -X
mx = FreeCAD.Matrix()
mx.A11 = 0.0
mx.A12 = 0.0
mx.A13 = -1.0
mx.A21 = -1.0
mx.A22 = 0.0
mx.A23 = 0.0
mx.A31 = 0.0
mx.A32 = 1.0
mx.A33 = 0.0
rot_sf = RO(mx)
rot_yz = RO(V(1, 1, 1), 120)
rot_low = RO(V(1, 0, 0), -90)
print("side normal", rot_sf.multVec(V(0, 0, 1)), "yz normal", rot_yz.multVec(V(0, 0, 1)), "low normal", rot_low.multVec(V(0, 0, 1)))

plan = [
    ("PortSketch", PL(V(0, 0, trans_end), RO()), circ["port"], 0, "PartDesign::Pad", "CircularPort", "Length", port_len),
    ("CircularEndOpeningSketch", PL(V(0, 0, overall), RO()), polys["end"], 4, "PartDesign::Pocket", "CircularEndOpening", "ThroughAll", 0.0),
    ("TaperedSideOpeningSketch", PL(V(0, 0, 0), rot_yz), polys["tap"], 4, "PartDesign::Pocket", "TaperedSideOpening", "ThroughAll", 0.0),
    ("LowerSideOpeningSketch", PL(V(0, 0, 0), rot_low), polys["low"], 4, "PartDesign::Pocket", "LowerSideOpening", "ThroughAll", 0.0),
    ("SideFastenerCounterboreSketch", PL(V(-port_r, 0, 0), rot_sf), circ["sfcb"], 0, "PartDesign::Pocket", "SideFastenerCounterbores", "Length", sf_cbdep),
    ("SideFastenerHoleSketch", PL(V(-port_r, 0, 0), rot_sf), circ["sfth"], 0, "PartDesign::Pocket", "SideFastenerThroughHoles", "ThroughAll", 0.0),
    ("CornerCounterboreSketch", PL(V(0, 0, trans_end), RO()), circ["cfcb"], 0, "PartDesign::Pocket", "CornerCounterbores", "Length", cf_cbdep),
    ("CornerHoleSketch", PL(V(0, 0, trans_end), RO()), circ["cfth"], 0, "PartDesign::Pocket", "CornerThroughHoles", "Length", cf_dep),
]
feats = [rear, loft]
for st in plan:
    s = body.newObject("Sketcher::SketchObject", st[0])
    s.Placement = st[1]
    for g in st[2]:
        s.addGeometry(g, False)
    n = st[3]
    for i in range(n):
        s.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % n, 1))
    f = body.newObject(st[4], st[5])
    f.Profile = s
    f.Type = st[6]
    if st[6] == "Length":
        f.Length = st[7]
    feats.append(f)

doc.recompute()
doc.saveAs("/app/answer.FCStd")

for f in feats:
    ok = f.isValid()
    vol = -1.0
    if not f.Shape.isNull():
        vol = f.Shape.Volume
    print(f.Name, "valid" if ok else "INVALID", round(vol, 2))
if not loft.AddSubShape.isNull():
    print("loft add volume", loft.AddSubShape.Volume, "valid", loft.AddSubShape.isValid())
shp = body.Shape
if not shp.isNull():
    print("solids", len(shp.Solids), "valid", shp.isValid(), "volume", shp.Volume)
    bb = shp.BoundBox
    print("bbox", bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)
    probes = [
        ("channel void", 0.0, 0.0, 30.0, False),
        ("plus x port wall", 20.0, 0.0, 30.0, True),
        ("tapered window minus x", -20.0, 0.0, 17.0, False),
        ("plus x transition wall", 20.0, 0.0, 17.0, True),
        ("lower window", 0.0, -20.0, 28.0, False),
        ("bottom wall front", 0.0, -20.0, 48.0, True),
        ("corner hole", -a, a, 5.0, False),
        ("plate near corner hole", -a + 3.5, a, 5.0, True),
        ("corner cbore above plate", a, a, 12.0, False),
        ("side cbore", -20.0, 12.0, sf_pos, False),
        ("side through far wall", 20.0, 12.0, sf_pos, False),
        ("far wall beside hole", 20.0, 15.0, sf_pos, True),
        ("plate solid", 0.0, 25.0, 5.0, True),
    ]
    for pr in probes:
        res = shp.isInside(V(pr[1], pr[2], pr[3]), 1e-6, True)
        print("probe", pr[0], "inside", res, "expected", pr[4])
