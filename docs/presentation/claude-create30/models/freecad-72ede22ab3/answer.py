import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector

# Public task parameters in millimetres and degrees
center_bore_diameter = 25.0
hub_outer_diameter = 40.0
pulley_outer_diameter = 195.0
pulley_overall_width = 95.0
hub_axial_width = 55.0
center_bore_axial_depth = 70.0
inner_web_small_diameter = 131.54
inner_web_large_diameter = 147.54
rim_inner_small_diameter = 144.0
rim_inner_large_diameter = 160.0
pulley_base_plate_thickness = 20.0
lug_plate_pad_depth = 20.0
lug_plate_attachment_y = -55.0
number_of_mounting_lugs = 2
number_of_mounting_holes = 2
mounting_hole_diameter = 15.0
mounting_hole_center_half_spacing = 47.5
mounting_lug_outer_arc_radius = 17.0
mounting_lug_outer_arc_central_angle = 180.0
mounting_lug_fillet_radius = 13.0
mounting_lug_fillet_central_angle = 90.0
central_web_half_length = 25.0
central_web_outer_half_height = 34.5

# Derived section values, radii and stations along negative Y
rim_shoulder_setback = rim_inner_large_diameter * 0.5
r_hub = hub_outer_diameter * 0.5
r_out = pulley_outer_diameter * 0.5
r_web_s = inner_web_small_diameter * 0.5
r_web_l = inner_web_large_diameter * 0.5
r_rim_s = rim_inner_small_diameter * 0.5
r_rim_l = rim_inner_large_diameter * 0.5

doc = FreeCAD.newDocument("PulleyWheelWithLugs")
body = doc.addObject("PartDesign::Body", "Body")

xy_plane = None
xz_plane = None
for feat in body.Origin.OriginFeatures:
    if feat.Role == "XY_Plane":
        xy_plane = feat
    if feat.Role == "XZ_Plane":
        xz_plane = feat
print("ORIGIN", xy_plane.Name, xz_plane.Name, xz_plane.Placement)

# 1. Wheel half section on XY plane, sketch x is radius, sketch y is global Y
prof = body.newObject("Sketcher::SketchObject", "WheelProfileSketch")
prof.AttachmentSupport = [(xy_plane, "")]
prof.MapMode = "FlatFace"
pts = [
    V(0.0, 0.0, 0.0),
    V(r_hub, 0.0, 0.0),
    V(r_hub, -hub_axial_width, 0.0),
    V(r_web_l, -hub_axial_width, 0.0),
    V(r_rim_l, -rim_shoulder_setback, 0.0),
    V(r_out, -rim_shoulder_setback, 0.0),
    V(r_out, -pulley_overall_width, 0.0),
    V(r_rim_s, -pulley_overall_width, 0.0),
    V(r_web_s, -center_bore_axial_depth, 0.0),
    V(0.0, -center_bore_axial_depth, 0.0),
]
npts = len(pts)
for i in range(npts):
    prof.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % npts]), False)
pc = []
for i in range(npts):
    pc.append(Sketcher.Constraint("Coincident", i, 2, (i + 1) % npts, 1))
pc.append(Sketcher.Constraint("Coincident", 0, 1, -1, 1))
for i in [0, 2, 4, 6, 8]:
    pc.append(Sketcher.Constraint("Horizontal", i))
for i in [1, 5, 9]:
    pc.append(Sketcher.Constraint("Vertical", i))
prof.addConstraint(pc)
prof_dims = [
    ["hub_outer_radius", Sketcher.Constraint("DistanceX", -1, 1, 1, 1, r_hub)],
    ["hub_axial_width", Sketcher.Constraint("DistanceY", 2, 1, -1, 1, hub_axial_width)],
    ["center_bore_axial_depth", Sketcher.Constraint("DistanceY", 9, 1, -1, 1, center_bore_axial_depth)],
    ["pulley_overall_width", Sketcher.Constraint("DistanceY", 6, 1, -1, 1, pulley_overall_width)],
    ["rim_shoulder_setback", Sketcher.Constraint("DistanceY", 4, 1, -1, 1, rim_shoulder_setback)],
    ["pulley_outer_radius", Sketcher.Constraint("DistanceX", -1, 1, 5, 1, r_out)],
    ["rim_inner_large_radius", Sketcher.Constraint("DistanceX", -1, 1, 4, 1, r_rim_l)],
    ["rim_inner_small_radius", Sketcher.Constraint("DistanceX", -1, 1, 7, 1, r_rim_s)],
    ["inner_web_small_radius", Sketcher.Constraint("DistanceX", -1, 1, 8, 1, r_web_s)],
    ["inner_web_large_radius", Sketcher.Constraint("DistanceX", -1, 1, 3, 1, r_web_l)],
]
for item in prof_dims:
    ci = prof.addConstraint(item[1])
    prof.renameConstraint(ci, item[0])
print("PROFILE solve", prof.solve())

rev = body.newObject("PartDesign::Revolution", "WheelRevolution")
rev.Profile = prof
rev.ReferenceAxis = (prof, ["V_Axis"])
rev.Angle = 360.0
prof.Visibility = False
doc.recompute()
print("REV", rev.State, rev.Shape.isValid(), round(rev.Shape.Volume, 2))

# 2. Two lug mounting plate on XZ plane, front band padded rearward
plate = body.newObject("Sketcher::SketchObject", "LugPlateSketch")
plate.AttachmentSupport = [(xz_plane, "")]
plate.MapMode = "FlatFace"
W = central_web_half_length
H = central_web_outer_half_height
S = mounting_hole_center_half_spacing
R = mounting_lug_outer_arc_radius
F = mounting_lug_fillet_radius
NZ = V(0.0, 0.0, 1.0)
PI = math.pi
half_lug = math.radians(mounting_lug_outer_arc_central_angle) * 0.5
fil = math.radians(mounting_lug_fillet_central_angle)
geo = [
    Part.ArcOfCircle(Part.Circle(V(S, 0.0, 0.0), NZ, R), -half_lug, half_lug),
    Part.LineSegment(V(S, R, 0.0), V(W + F, R, 0.0)),
    Part.ArcOfCircle(Part.Circle(V(W + F, R + F, 0.0), NZ, F), PI, PI + fil),
    Part.LineSegment(V(W, R + F, 0.0), V(W, H, 0.0)),
    Part.LineSegment(V(W, H, 0.0), V(-W, H, 0.0)),
    Part.LineSegment(V(-W, H, 0.0), V(-W, R + F, 0.0)),
    Part.ArcOfCircle(Part.Circle(V(-W - F, R + F, 0.0), NZ, F), 1.5 * PI, 1.5 * PI + fil),
    Part.LineSegment(V(-W - F, R, 0.0), V(-S, R, 0.0)),
    Part.ArcOfCircle(Part.Circle(V(-S, 0.0, 0.0), NZ, R), PI - half_lug, PI + half_lug),
    Part.LineSegment(V(-S, -R, 0.0), V(-W - F, -R, 0.0)),
    Part.ArcOfCircle(Part.Circle(V(-W - F, -R - F, 0.0), NZ, F), 0.0, fil),
    Part.LineSegment(V(-W, -R - F, 0.0), V(-W, -H, 0.0)),
    Part.LineSegment(V(-W, -H, 0.0), V(W, -H, 0.0)),
    Part.LineSegment(V(W, -H, 0.0), V(W, -R - F, 0.0)),
    Part.ArcOfCircle(Part.Circle(V(W + F, -R - F, 0.0), NZ, F), 0.5 * PI, 0.5 * PI + fil),
    Part.LineSegment(V(W + F, -R, 0.0), V(S, -R, 0.0)),
    Part.Circle(V(S, 0.0, 0.0), NZ, mounting_hole_diameter * 0.5),
    Part.Circle(V(-S, 0.0, 0.0), NZ, mounting_hole_diameter * 0.5),
]
plate.addGeometry(geo, False)
pl = []
tangent_pairs = [
    [0, 2, 1, 1],
    [1, 2, 2, 2],
    [2, 1, 3, 1],
    [5, 2, 6, 2],
    [6, 1, 7, 1],
    [7, 2, 8, 1],
    [8, 2, 9, 1],
    [9, 2, 10, 2],
    [10, 1, 11, 1],
    [13, 2, 14, 2],
    [14, 1, 15, 1],
    [15, 2, 0, 1],
]
for tp in tangent_pairs:
    pl.append(Sketcher.Constraint("Tangent", tp[0], tp[1], tp[2], tp[3]))
coin_pairs = [[3, 2, 4, 1], [4, 2, 5, 1], [11, 2, 12, 1], [12, 2, 13, 1]]
for cp in coin_pairs:
    pl.append(Sketcher.Constraint("Coincident", cp[0], cp[1], cp[2], cp[3]))
for i in [1, 4, 7, 9, 12, 15]:
    pl.append(Sketcher.Constraint("Horizontal", i))
for i in [3, 5, 11, 13]:
    pl.append(Sketcher.Constraint("Vertical", i))
pl.append(Sketcher.Constraint("PointOnObject", 0, 3, -1))
pl.append(Sketcher.Constraint("PointOnObject", 8, 3, -1))
pl.append(Sketcher.Constraint("Equal", 0, 8))
pl.append(Sketcher.Constraint("Equal", 2, 6))
pl.append(Sketcher.Constraint("Equal", 2, 10))
pl.append(Sketcher.Constraint("Equal", 2, 14))
pl.append(Sketcher.Constraint("Coincident", 16, 3, 0, 3))
pl.append(Sketcher.Constraint("Coincident", 17, 3, 8, 3))
pl.append(Sketcher.Constraint("Equal", 16, 17))
plate.addConstraint(pl)
plate_dims = [
    ["mounting_hole_center_half_spacing", Sketcher.Constraint("DistanceX", -1, 1, 0, 3, S)],
    ["mounting_hole_center_half_spacing_left", Sketcher.Constraint("DistanceX", 8, 3, -1, 1, S)],
    ["mounting_lug_outer_arc_radius", Sketcher.Constraint("Radius", 0, R)],
    ["mounting_lug_fillet_radius", Sketcher.Constraint("Radius", 2, F)],
    ["central_web_half_length", Sketcher.Constraint("DistanceX", -1, 1, 3, 1, W)],
    ["central_web_half_length_lower_right", Sketcher.Constraint("DistanceX", -1, 1, 13, 1, W)],
    ["central_web_half_length_upper_left", Sketcher.Constraint("DistanceX", 5, 1, -1, 1, W)],
    ["central_web_half_length_lower_left", Sketcher.Constraint("DistanceX", 11, 1, -1, 1, W)],
    ["central_web_outer_half_height", Sketcher.Constraint("DistanceY", -1, 1, 4, 1, H)],
    ["central_web_outer_half_height_bottom", Sketcher.Constraint("DistanceY", 12, 1, -1, 1, H)],
    ["mounting_hole_diameter", Sketcher.Constraint("Diameter", 16, mounting_hole_diameter)],
]
for item in plate_dims:
    ci = plate.addConstraint(item[1])
    plate.renameConstraint(ci, item[0])
print("PLATE solve", plate.solve())

pad = body.newObject("PartDesign::Pad", "LugPlatePad")
pad.Profile = plate
pad.Type = "Length"
pad.Length = pulley_base_plate_thickness
pad.Refine = True
plate.Visibility = False
doc.recompute()
bbp = pad.Shape.BoundBox
print("PAD first", pad.State, round(bbp.YMin, 3), round(bbp.YMax, 3))
if bbp.YMax > 0.5:
    pad.Reversed = True
    doc.recompute()
    print("PAD reversed", round(pad.Shape.BoundBox.YMin, 3), round(pad.Shape.BoundBox.YMax, 3))

# 3. Center bore through hub and plate
bore_sk = body.newObject("Sketcher::SketchObject", "CenterBoreSketch")
bore_sk.AttachmentSupport = [(xz_plane, "")]
bore_sk.MapMode = "FlatFace"
bore_sk.addGeometry(Part.Circle(V(0.0, 0.0, 0.0), NZ, center_bore_diameter * 0.5), False)
bore_sk.addConstraint(Sketcher.Constraint("Coincident", 0, 3, -1, 1))
ci = bore_sk.addConstraint(Sketcher.Constraint("Diameter", 0, center_bore_diameter))
bore_sk.renameConstraint(ci, "center_bore_diameter")

bore = body.newObject("PartDesign::Pocket", "CenterBorePocket")
bore.Profile = bore_sk
bore.Type = "ThroughAll"
bore.Midplane = True
bore.Refine = True
bore_sk.Visibility = False
doc.recompute()

shp = body.Shape
bb = shp.BoundBox
print("FINAL valid", shp.isValid(), "solids", len(shp.Solids), "volume", round(shp.Volume, 2), "expected approx 662771")
print("FINAL bbox X", round(bb.XMin, 3), round(bb.XMax, 3), "Y", round(bb.YMin, 3), round(bb.YMax, 3), "Z", round(bb.ZMin, 3), round(bb.ZMax, 3))
if len(shp.Solids) > 0:
    sol = shp.Solids[0]
    probes = [
        ["bore_front", V(0.0, -10.0, 0.0), False],
        ["hub_wall", V(16.0, -40.0, 0.0), True],
        ["plate_hole", V(S, -10.0, 0.0), False],
        ["lug_body", V(60.0, -10.0, 0.0), True],
        ["plate_top", V(0.0, -10.0, 30.0), True],
        ["gap_behind_plate", V(0.0, -30.0, 30.0), False],
        ["web", V(40.0, -62.0, 0.0), True],
        ["open_back", V(40.0, -85.0, 0.0), False],
        ["rim", V(0.0, -90.0, 90.0), True],
        ["front_of_rim", V(90.0, -70.0, 0.0), False],
        ["fillet_notch", V(37.0, -10.0, 28.0), False],
        ["plate_corner", V(24.0, -10.0, 34.0), True],
    ]
    for pr in probes:
        got = sol.isInside(pr[1], 0.001, True)
        print("PROBE", pr[0], got, "expected", pr[2], "OK" if got == pr[2] else "MISMATCH")
for o in doc.Objects:
    print("OBJ", o.Name, o.TypeId, o.State)

doc.saveAs("/app/answer.FCStd")
