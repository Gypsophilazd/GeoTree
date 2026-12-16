import FreeCAD, Part, Sketcher, math

doc = FreeCAD.newDocument("TaperedClevisPin")
V = FreeCAD.Vector
ZN = V(0, 0, 1)

# Key parameters in mm and degrees
pin_length = 103.88
pin_outer_d = 23.88
pin_inner_d = 7.12
pin_end_d = 12.7
taper_len = 15.35
fork_r = 12.7
fork_width = 59.7
fork_spacing = 7.88
fork_arc_deg = 70.0
fork_cx = 8.35
fork_cy = -5.8
slot_len = 76.45
slot_w = 13.2
slot_cx = 13.73

# Derived values, pin axis along X through y = fork_cy and z = 0
R = pin_outer_d * 0.5
r = pin_inner_d * 0.5
Re = pin_end_d * 0.5
xa = fork_cx - pin_length * 0.5
xb = fork_cx + pin_length * 0.5
xt1 = xa + taper_len
xt2 = xb - taper_len
margin = 5.0
cut_len = 2.0 * R + 2.0 * margin
h = math.pi * 0.5

body = doc.addObject("PartDesign::Body", "Body")
xy = None
for f in body.Origin.OriginFeatures:
    nm = f.Name + " " + f.Label
    if "XY_Plane" in nm:
        xy = f
    elif "Role" in f.PropertiesList:
        if f.Role == "XY_Plane":
            xy = f
att = xy is not None

# 1 Tapered clevis pin, revolved half profile including the axial bore
pl1 = FreeCAD.Placement(V(0, fork_cy, 0), FreeCAD.Rotation())
sk1 = body.newObject("Sketcher::SketchObject", "PinProfileSketch")
if att:
    sk1.AttachmentSupport = (xy, [""])
    sk1.MapMode = "FlatFace"
    sk1.AttachmentOffset = pl1
else:
    sk1.Placement = pl1
pts = [V(xa, r, 0), V(xb, r, 0), V(xb, Re, 0), V(xt2, R, 0), V(xt1, R, 0), V(xa, Re, 0)]
for i in range(6):
    sk1.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 6]), False)
for i in range(6):
    sk1.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % 6, 1))
sk1.addConstraint(Sketcher.Constraint("Horizontal", 0))
sk1.addConstraint(Sketcher.Constraint("Vertical", 1))
sk1.addConstraint(Sketcher.Constraint("Horizontal", 3))
sk1.addConstraint(Sketcher.Constraint("Vertical", 5))
named = [
    ["bore_radius", Sketcher.Constraint("DistanceY", -1, 1, 0, 1, r)],
    ["shank_radius", Sketcher.Constraint("DistanceY", -1, 1, 3, 1, R)],
    ["end_radius_right", Sketcher.Constraint("DistanceY", -1, 1, 1, 2, Re)],
    ["end_radius_left", Sketcher.Constraint("DistanceY", -1, 1, 5, 1, Re)],
    ["pin_start_offset", Sketcher.Constraint("DistanceX", 0, 1, -1, 1, -xa)],
    ["pin_length", Sketcher.Constraint("DistanceX", 0, 1, 0, 2, pin_length)],
    ["taper_length_left", Sketcher.Constraint("DistanceX", 5, 1, 3, 2, taper_len)],
    ["taper_length_right", Sketcher.Constraint("DistanceX", 3, 1, 1, 1, taper_len)],
]
for n in named:
    ci = sk1.addConstraint(n[1])
    sk1.renameConstraint(ci, n[0])

rev = body.newObject("PartDesign::Revolution", "TaperedClevisPin")
rev.Profile = sk1
rev.ReferenceAxis = (sk1, ["H_Axis"])
rev.Angle = 360.0
sk1.Visibility = False

# 2 Outer fork cutouts, two mirrored closed profiles pocketed through Z
pl2 = FreeCAD.Placement(V(0, fork_cy, R + margin), FreeCAD.Rotation())
sk2 = body.newObject("Sketcher::SketchObject", "OuterForkCutoutsSketch")
if att:
    sk2.AttachmentSupport = (xy, [""])
    sk2.MapMode = "FlatFace"
    sk2.AttachmentOffset = pl2
else:
    sk2.Placement = pl2
hs = fork_spacing * 0.5
a = math.radians(fork_arc_deg)
xc1 = fork_cx - fork_width * 0.5
xc2 = fork_cx + fork_width * 0.5
yc = hs + fork_r
yo = R + 3.0
aR = Part.ArcOfCircle(Part.Circle(V(xc2, yc, 0), ZN, fork_r), -h, -h + a)
aL = Part.ArcOfCircle(Part.Circle(V(xc1, yc, 0), ZN, fork_r), -h - a, -h)
bR = Part.ArcOfCircle(Part.Circle(V(xc2, -yc, 0), ZN, fork_r), h - a, h)
bL = Part.ArcOfCircle(Part.Circle(V(xc1, -yc, 0), ZN, fork_r), h, h + a)
g = [
    Part.LineSegment(aL.EndPoint, aR.StartPoint),
    aR,
    Part.LineSegment(aR.EndPoint, V(xt2, yo, 0)),
    Part.LineSegment(V(xt2, yo, 0), V(xt1, yo, 0)),
    Part.LineSegment(V(xt1, yo, 0), aL.StartPoint),
    aL,
    Part.LineSegment(bL.StartPoint, bR.EndPoint),
    bR,
    Part.LineSegment(bR.StartPoint, V(xt2, -yo, 0)),
    Part.LineSegment(V(xt2, -yo, 0), V(xt1, -yo, 0)),
    Part.LineSegment(V(xt1, -yo, 0), bL.EndPoint),
    bL,
]
for e in g:
    sk2.addGeometry(e, False)
tg = [[0, 2, 1, 1], [5, 2, 0, 1], [6, 2, 7, 2], [11, 1, 6, 1]]
for c in tg:
    sk2.addConstraint(Sketcher.Constraint("Tangent", c[0], c[1], c[2], c[3]))
cc = [[1, 2, 2, 1], [2, 2, 3, 1], [3, 2, 4, 1], [4, 2, 5, 1],
      [7, 1, 8, 1], [8, 2, 9, 1], [9, 2, 10, 1], [10, 2, 11, 2]]
for c in cc:
    sk2.addConstraint(Sketcher.Constraint("Coincident", c[0], c[1], c[2], c[3]))
for i in [0, 3, 6, 9]:
    sk2.addConstraint(Sketcher.Constraint("Horizontal", i))
for i in [5, 7, 11]:
    sk2.addConstraint(Sketcher.Constraint("Equal", 1, i))
vv = [[1, 3, 7, 3], [5, 3, 11, 3], [3, 1, 9, 1], [3, 2, 9, 2]]
for c in vv:
    sk2.addConstraint(Sketcher.Constraint("Vertical", c[0], c[1], c[2], c[3]))
named = [
    ["fork_cutout_radius", Sketcher.Constraint("Radius", 1, fork_r)],
    ["fork_cutout_width", Sketcher.Constraint("DistanceX", 5, 3, 1, 3, fork_width)],
    ["fork_cutout_spacing", Sketcher.Constraint("DistanceY", 6, 1, 0, 1, fork_spacing)],
    ["fork_left_center_offset", Sketcher.Constraint("DistanceX", 5, 3, -1, 1, -xc1)],
    ["fork_inner_offset", Sketcher.Constraint("DistanceY", -1, 1, 0, 1, hs)],
    ["fork_arc_angle_upper_right", Sketcher.Constraint("Angle", 1, a)],
    ["fork_arc_angle_upper_left", Sketcher.Constraint("Angle", 5, a)],
    ["fork_arc_angle_lower_right", Sketcher.Constraint("Angle", 7, a)],
    ["fork_arc_angle_lower_left", Sketcher.Constraint("Angle", 11, a)],
    ["outer_segment_upper", Sketcher.Constraint("DistanceY", -1, 1, 3, 1, yo)],
    ["outer_segment_lower", Sketcher.Constraint("DistanceY", 9, 1, -1, 1, yo)],
    ["taper_station_right", Sketcher.Constraint("DistanceX", -1, 1, 3, 1, xt2)],
    ["taper_station_left", Sketcher.Constraint("DistanceX", 3, 2, -1, 1, -xt1)],
]
for n in named:
    ci = sk2.addConstraint(n[1])
    sk2.renameConstraint(ci, n[0])

pk1 = body.newObject("PartDesign::Pocket", "OuterForkCutouts")
pk1.Profile = sk2
pk1.Length = cut_len
sk2.Visibility = False

# 3 Central capsule slot pocketed through Y
pl3 = FreeCAD.Placement(V(0, fork_cy - R - margin, 0), FreeCAD.Rotation(V(1, 0, 0), 90))
sk3 = body.newObject("Sketcher::SketchObject", "CentralForkSlotSketch")
if att:
    sk3.AttachmentSupport = (xy, [""])
    sk3.MapMode = "FlatFace"
    sk3.AttachmentOffset = pl3
else:
    sk3.Placement = pl3
rs = slot_w * 0.5
sl = slot_len - slot_w
xl = slot_cx - sl * 0.5
xr = slot_cx + sl * 0.5
cR = Part.ArcOfCircle(Part.Circle(V(xr, 0, 0), ZN, rs), -h, h)
cL = Part.ArcOfCircle(Part.Circle(V(xl, 0, 0), ZN, rs), h, 3.0 * h)
g = [Part.LineSegment(cL.StartPoint, cR.EndPoint), cR, Part.LineSegment(cR.StartPoint, cL.EndPoint), cL]
for e in g:
    sk3.addGeometry(e, False)
tg = [[0, 2, 1, 2], [1, 1, 2, 1], [2, 2, 3, 2], [3, 1, 0, 1]]
for c in tg:
    sk3.addConstraint(Sketcher.Constraint("Tangent", c[0], c[1], c[2], c[3]))
sk3.addConstraint(Sketcher.Constraint("Horizontal", 0))
sk3.addConstraint(Sketcher.Constraint("Equal", 1, 3))
sk3.addConstraint(Sketcher.Constraint("PointOnObject", 1, 3, -1))
named = [
    ["slot_end_radius", Sketcher.Constraint("Radius", 1, rs)],
    ["slot_center_distance", Sketcher.Constraint("DistanceX", 3, 3, 1, 3, sl)],
    ["slot_left_center_offset", Sketcher.Constraint("DistanceX", 3, 3, -1, 1, -xl)],
]
for n in named:
    ci = sk3.addConstraint(n[1])
    sk3.renameConstraint(ci, n[0])

pk2 = body.newObject("PartDesign::Pocket", "CentralForkSlot")
pk2.Profile = sk3
pk2.Length = cut_len
pk2.Refine = True
sk3.Visibility = False

doc.recompute()
doc.saveAs("/app/answer.FCStd")

print("attached", att)
for o in [sk1, sk2, sk3]:
    fc = "na"
    if "FullyConstrained" in o.PropertiesList:
        fc = o.FullyConstrained
    print(o.Name, "solve", o.solve(), "valid", o.isValid(), "fully", fc, "ncons", len(o.Constraints))
for o in [rev, pk1, pk2]:
    if o.Shape.isNull():
        print(o.Name, "valid", o.isValid(), "NULL shape", o.getStatusString())
    else:
        print(o.Name, "valid", o.isValid(), "shape", o.Shape.isValid(), "solids", len(o.Shape.Solids), "vol", round(o.Shape.Volume, 3))
shp = body.Shape
if shp.isNull():
    print("body shape NULL")
else:
    bb = shp.BoundBox
    print("solids", len(shp.Solids), "volume", round(shp.Volume, 3), "area", round(shp.Area, 3), "valid", shp.isValid())
    print("bbox", round(bb.XMin, 3), round(bb.XMax, 3), round(bb.YMin, 3), round(bb.YMax, 3), round(bb.ZMin, 3), round(bb.ZMax, 3))
    tests = [
        ["tine", V(0, fork_cy, 9.0), True],
        ["slot_center", V(0, fork_cy, 0), False],
        ["upper_opening", V(0, fork_cy + 6.0, 9.0), False],
        ["lower_opening", V(0, fork_cy - 6.0, 9.0), False],
        ["slot_in_right_taper", V(50.0, fork_cy + 5.0, 0), False],
        ["right_end_solid", V(53.0, fork_cy + 5.0, 0), True],
        ["left_end_solid", V(-40.0, fork_cy + 5.0, 0), True],
        ["left_bore", V(-40.0, fork_cy, 0), False],
    ]
    for t in tests:
        print("inside", t[0], shp.isInside(t[1], 0.001, True), "expected", t[2])
if body.Tip is not None:
    print("tip", body.Tip.Name)
