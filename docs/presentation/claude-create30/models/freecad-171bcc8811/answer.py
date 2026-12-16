import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
print("FreeCAD version", FreeCAD.Version())

# Key parameters in millimetres
profile_length = 175.0
cross_section_outer_size = 30.0
center_bore_diameter = 6.5
quadrant_count = 4
interior_square_corner_hole_size = 3.5
corner_center_offset = 13.5
outer_corner_radius = 1.5
face_slot_opening_half_width = 4.0
slot_lip_inner_offset = 13.0
slot_shoulder_half_width = 8.0
slot_inner_half_width = 6.0
slot_diagonal_outer_offset = 9.41
slot_diagonal_inner_offset = 4.59
slot_cut_overshoot = 1.0

half_size = cross_section_outer_size * 0.5
slot_cut_top = half_size + slot_cut_overshoot
hole_inner = corner_center_offset - interior_square_corner_hole_size
nz = V(0, 0, 1)

doc = FreeCAD.newDocument("AluminumRail")

# Parameter table driving the features through expressions
params = doc.addObject("Spreadsheet::Sheet", "Params")
param_table = [
    ["profile_length", profile_length],
    ["cross_section_outer_size", cross_section_outer_size],
    ["center_bore_diameter", center_bore_diameter],
    ["quadrant_count", quadrant_count],
    ["interior_square_corner_hole_size", interior_square_corner_hole_size],
    ["corner_center_offset", corner_center_offset],
    ["outer_corner_radius", outer_corner_radius],
    ["face_slot_opening_half_width", face_slot_opening_half_width],
    ["slot_lip_inner_offset", slot_lip_inner_offset],
    ["slot_shoulder_half_width", slot_shoulder_half_width],
    ["slot_inner_half_width", slot_inner_half_width],
    ["slot_diagonal_outer_offset", slot_diagonal_outer_offset],
    ["slot_diagonal_inner_offset", slot_diagonal_inner_offset],
    ["slot_cut_overshoot", slot_cut_overshoot],
]
row = 1
for entry in param_table:
    cell = "B" + str(row)
    params.set("A" + str(row), entry[0])
    params.set(cell, str(entry[1]))
    params.setAlias(cell, entry[0])
    row = row + 1
doc.recompute()

# Single PartDesign body
body = doc.addObject("PartDesign::Body", "RailBody")
xy_plane = None
z_axis = None
for feat in body.Origin.OriginFeatures:
    fname = feat.Name
    if fname.startswith("XY_Plane"):
        xy_plane = feat
    if fname.startswith("Z_Axis"):
        z_axis = feat
print("origin refs found", xy_plane is not None, z_axis is not None)

top_offset = FreeCAD.Placement(V(0, 0, profile_length), FreeCAD.Rotation())

# Outer rounded square cross-section, padded along +Z
sk_outer = body.newObject("Sketcher::SketchObject", "OuterProfileSketch")
if xy_plane is not None:
    sk_outer.AttachmentSupport = [(xy_plane, "")]
    sk_outer.MapMode = "FlatFace"
c = corner_center_offset
h = half_size
r = outer_corner_radius
og = []
og.append(sk_outer.addGeometry(Part.LineSegment(V(-c, -h, 0), V(c, -h, 0)), False))
og.append(sk_outer.addGeometry(Part.ArcOfCircle(Part.Circle(V(c, -c, 0), nz, r), math.pi * 1.5, math.pi * 2.0), False))
og.append(sk_outer.addGeometry(Part.LineSegment(V(h, -c, 0), V(h, c, 0)), False))
og.append(sk_outer.addGeometry(Part.ArcOfCircle(Part.Circle(V(c, c, 0), nz, r), 0.0, math.pi * 0.5), False))
og.append(sk_outer.addGeometry(Part.LineSegment(V(c, h, 0), V(-c, h, 0)), False))
og.append(sk_outer.addGeometry(Part.ArcOfCircle(Part.Circle(V(-c, c, 0), nz, r), math.pi * 0.5, math.pi), False))
og.append(sk_outer.addGeometry(Part.LineSegment(V(-h, c, 0), V(-h, -c, 0)), False))
og.append(sk_outer.addGeometry(Part.ArcOfCircle(Part.Circle(V(-c, -c, 0), nz, r), math.pi, math.pi * 1.5), False))
for i in range(8):
    sk_outer.addConstraint(Sketcher.Constraint("Tangent", og[i], 2, og[(i + 1) % 8], 1))
sk_outer.addConstraint(Sketcher.Constraint("Horizontal", og[0]))
sk_outer.addConstraint(Sketcher.Constraint("Horizontal", og[4]))
sk_outer.addConstraint(Sketcher.Constraint("Vertical", og[2]))
sk_outer.addConstraint(Sketcher.Constraint("Vertical", og[6]))
sk_outer.addConstraint(Sketcher.Constraint("Equal", og[1], og[3]))
sk_outer.addConstraint(Sketcher.Constraint("Equal", og[3], og[5]))
sk_outer.addConstraint(Sketcher.Constraint("Equal", og[5], og[7]))
ci = sk_outer.addConstraint(Sketcher.Constraint("Radius", og[3], float(r)))
sk_outer.renameConstraint(ci, "corner_radius")
ci = sk_outer.addConstraint(Sketcher.Constraint("DistanceX", og[6], 1, og[2], 1, float(cross_section_outer_size)))
sk_outer.renameConstraint(ci, "outer_width")
ci = sk_outer.addConstraint(Sketcher.Constraint("DistanceY", og[0], 1, og[4], 1, float(cross_section_outer_size)))
sk_outer.renameConstraint(ci, "outer_height")
sk_outer.addConstraint(Sketcher.Constraint("Symmetric", og[3], 3, og[7], 3, -1, 1))
sk_outer.setExpression("Constraints.corner_radius", "Params.outer_corner_radius")
sk_outer.setExpression("Constraints.outer_width", "Params.cross_section_outer_size")
sk_outer.setExpression("Constraints.outer_height", "Params.cross_section_outer_size")

pad = body.newObject("PartDesign::Pad", "RailPad")
pad.Profile = sk_outer
pad.Length = profile_length
pad.setExpression("Length", "Params.profile_length")

# One T-slot on the +Y face, repeated by the polar pattern
sk_slot = body.newObject("Sketcher::SketchObject", "TSlotSketch")
if xy_plane is not None:
    sk_slot.AttachmentSupport = [(xy_plane, "")]
    sk_slot.MapMode = "FlatFace"
    sk_slot.AttachmentOffset = top_offset
    sk_slot.setExpression(".AttachmentOffset.Base.z", "Params.profile_length")
else:
    sk_slot.Placement = top_offset
a = face_slot_opening_half_width
lip = slot_lip_inner_offset
s = slot_shoulder_half_width
dout = slot_diagonal_outer_offset
din = slot_diagonal_inner_offset
fl = slot_inner_half_width
sp = [V(a, slot_cut_top, 0), V(a, lip, 0), V(s, lip, 0), V(s, dout, 0), V(din, fl, 0),
      V(-din, fl, 0), V(-s, dout, 0), V(-s, lip, 0), V(-a, lip, 0), V(-a, slot_cut_top, 0)]
sg = []
for i in range(10):
    sg.append(sk_slot.addGeometry(Part.LineSegment(sp[i], sp[(i + 1) % 10]), False))
for i in range(10):
    sk_slot.addConstraint(Sketcher.Constraint("Coincident", sg[i], 2, sg[(i + 1) % 10], 1))
sk_slot.addConstraint(Sketcher.Constraint("Vertical", sg[0]))
sk_slot.addConstraint(Sketcher.Constraint("Horizontal", sg[1]))
sk_slot.addConstraint(Sketcher.Constraint("Vertical", sg[2]))
for i in range(5):
    sk_slot.addConstraint(Sketcher.Constraint("Symmetric", sg[i], 1, sg[9 - i], 1, -2))
slot_dims = [
    ["DistanceX", 1, a, "slot_mouth_half_width", "Params.face_slot_opening_half_width"],
    ["DistanceY", 0, slot_cut_top, "slot_cut_top", "Params.cross_section_outer_size * 0.5 + Params.slot_cut_overshoot"],
    ["DistanceY", 1, lip, "slot_lip_offset", "Params.slot_lip_inner_offset"],
    ["DistanceX", 2, s, "slot_shoulder_half", "Params.slot_shoulder_half_width"],
    ["DistanceY", 3, dout, "slot_diag_outer", "Params.slot_diagonal_outer_offset"],
    ["DistanceX", 4, din, "slot_diag_inner", "Params.slot_diagonal_inner_offset"],
    ["DistanceY", 4, fl, "slot_floor_offset", "Params.slot_inner_half_width"],
]
for d in slot_dims:
    ci = sk_slot.addConstraint(Sketcher.Constraint(d[0], -1, 1, sg[d[1]], 1, float(d[2])))
    sk_slot.renameConstraint(ci, d[3])
    sk_slot.setExpression("Constraints." + d[3], d[4])

slot_pocket = body.newObject("PartDesign::Pocket", "TSlotPocket")
slot_pocket.Profile = sk_slot
slot_pocket.Type = "ThroughAll"

# One square corner hole in the +X +Y quadrant
sk_hole = body.newObject("Sketcher::SketchObject", "CornerHoleSketch")
if xy_plane is not None:
    sk_hole.AttachmentSupport = [(xy_plane, "")]
    sk_hole.MapMode = "FlatFace"
    sk_hole.AttachmentOffset = top_offset
    sk_hole.setExpression(".AttachmentOffset.Base.z", "Params.profile_length")
else:
    sk_hole.Placement = top_offset
hp = [V(hole_inner, hole_inner, 0), V(c, hole_inner, 0), V(c, c, 0), V(hole_inner, c, 0)]
hg = []
for i in range(4):
    hg.append(sk_hole.addGeometry(Part.LineSegment(hp[i], hp[(i + 1) % 4]), False))
for i in range(4):
    sk_hole.addConstraint(Sketcher.Constraint("Coincident", hg[i], 2, hg[(i + 1) % 4], 1))
sk_hole.addConstraint(Sketcher.Constraint("Horizontal", hg[0]))
sk_hole.addConstraint(Sketcher.Constraint("Horizontal", hg[2]))
sk_hole.addConstraint(Sketcher.Constraint("Vertical", hg[1]))
sk_hole.addConstraint(Sketcher.Constraint("Vertical", hg[3]))
sk_hole.addConstraint(Sketcher.Constraint("Equal", hg[0], hg[1]))
ci = sk_hole.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, hg[1], 1, float(corner_center_offset)))
sk_hole.renameConstraint(ci, "hole_outer_side_x")
ci = sk_hole.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, hg[1], 2, float(corner_center_offset)))
sk_hole.renameConstraint(ci, "hole_outer_side_y")
ci = sk_hole.addConstraint(Sketcher.Constraint("DistanceX", hg[0], 1, hg[0], 2, float(interior_square_corner_hole_size)))
sk_hole.renameConstraint(ci, "hole_size")
sk_hole.setExpression("Constraints.hole_outer_side_x", "Params.corner_center_offset")
sk_hole.setExpression("Constraints.hole_outer_side_y", "Params.corner_center_offset")
sk_hole.setExpression("Constraints.hole_size", "Params.interior_square_corner_hole_size")

hole_pocket = body.newObject("PartDesign::Pocket", "CornerHolePocket")
hole_pocket.Profile = sk_hole
hole_pocket.Type = "ThroughAll"

# Quadrant rotational symmetry about the profile axis
pattern = body.newObject("PartDesign::PolarPattern", "QuadrantPattern")
pattern.Originals = [slot_pocket, hole_pocket]
pattern.BaseFeature = hole_pocket
if z_axis is not None:
    pattern.Axis = (z_axis, [""])
else:
    pattern.Axis = (sk_slot, ["N_Axis"])
pattern.Angle = 360.0
pattern.Occurrences = quadrant_count
pattern.setExpression("Occurrences", "Params.quadrant_count")
# The pattern only counts as a solid feature once Originals are set,
# so move the body tip onto it before adding later features.
body.Tip = pattern
doc.recompute()
print("tip after pattern", body.Tip.Name if body.Tip is not None else "none")

# Central through bore, added after the pattern
sk_bore = body.newObject("Sketcher::SketchObject", "CenterBoreSketch")
if xy_plane is not None:
    sk_bore.AttachmentSupport = [(xy_plane, "")]
    sk_bore.MapMode = "FlatFace"
    sk_bore.AttachmentOffset = top_offset
    sk_bore.setExpression(".AttachmentOffset.Base.z", "Params.profile_length")
else:
    sk_bore.Placement = top_offset
bg = sk_bore.addGeometry(Part.Circle(V(0, 0, 0), nz, center_bore_diameter * 0.5), False)
sk_bore.addConstraint(Sketcher.Constraint("Coincident", bg, 3, -1, 1))
ci = sk_bore.addConstraint(Sketcher.Constraint("Diameter", bg, float(center_bore_diameter)))
sk_bore.renameConstraint(ci, "bore_diameter")
sk_bore.setExpression("Constraints.bore_diameter", "Params.center_bore_diameter")

bore_pocket = body.newObject("PartDesign::Pocket", "CenterBorePocket")
bore_pocket.Profile = sk_bore
bore_pocket.Type = "ThroughAll"

doc.recompute()
if body.Tip is None or body.Tip.Name != bore_pocket.Name:
    print("tip not on bore pocket, moving it")
    body.Tip = bore_pocket
    doc.recompute()

tip = body.Tip
tip_name = tip.Name if tip is not None else "none"
for gobj in body.Group:
    if gobj.Name != tip_name:
        gobj.Visibility = False

doc.saveAs("/app/answer.FCStd")
print("saved, tip", tip_name)

# Diagnostics
order = []
for gobj in body.Group:
    order.append(gobj.Name)
print("body order", order)
for fobj in [pad, slot_pocket, hole_pocket, pattern, bore_pocket]:
    bf = fobj.BaseFeature
    print("base of", fobj.Name, "is", bf.Name if bf is not None else "none")

for skx in [sk_outer, sk_slot, sk_hole, sk_bore]:
    print("sketch", skx.Name, "solve", skx.solve(), "constraints", len(skx.Constraints), "state", skx.State)

for fobj in [pad, slot_pocket, hole_pocket, pattern, bore_pocket]:
    fs = fobj.Shape
    if fs.isNull():
        print("feature", fobj.Name, "NULL shape", fobj.State)
    else:
        print("feature", fobj.Name, "state", fobj.State, "solids", len(fs.Solids), "volume", round(fs.Volume, 3))

bad = []
for obj in doc.Objects:
    if "Invalid" in obj.State or "Error" in obj.State:
        bad.append(obj.Name)
print("invalid objects", bad)

sq_area = cross_section_outer_size ** 2 - (4.0 - math.pi) * outer_corner_radius ** 2
bore_area = math.pi * (center_bore_diameter * 0.5) ** 2
holes_area = quadrant_count * interior_square_corner_hole_size ** 2
slot_area = 2.0 * a * (half_size - lip) + 2.0 * s * (lip - dout) + (s + din) * (dout - fl)
expected_volume = (sq_area - bore_area - holes_area - quadrant_count * slot_area) * profile_length
print("expected volume", round(expected_volume, 3))

shp = body.Shape
if shp.isNull():
    print("BODY SHAPE IS NULL")
else:
    print("body solids", len(shp.Solids), "valid", shp.isValid(), "volume", round(shp.Volume, 3))
    print("volume match", abs(shp.Volume - expected_volume) < 1.0)
    bb = shp.BoundBox
    print("bbox", round(bb.XMin, 4), round(bb.XMax, 4), round(bb.YMin, 4), round(bb.YMax, 4), round(bb.ZMin, 4), round(bb.ZMax, 4))
    mid_z = profile_length * 0.5
    probes = [
        [0.0, 0.0, False],
        [0.0, 4.6, True],
        [0.0, 7.5, False],
        [7.5, 0.0, False],
        [0.0, -7.5, False],
        [-7.5, 0.0, False],
        [0.0, 14.0, False],
        [14.0, 0.0, False],
        [6.0, 14.0, True],
        [6.0, 12.0, False],
        [6.5, 8.5, False],
        [7.0, 7.0, True],
        [9.0, 9.0, True],
        [5.3, 5.3, True],
        [9.0, 11.0, True],
        [11.75, 11.75, False],
        [-11.75, 11.75, False],
        [-11.75, -11.75, False],
        [11.75, -11.75, False],
        [14.0, 14.0, True],
        [14.9, 14.9, False],
        [-9.0, -9.0, True],
    ]
    mismatch = 0
    for p in probes:
        res = shp.isInside(V(p[0], p[1], mid_z), 0.0001, True)
        if res != p[2]:
            mismatch = mismatch + 1
            print("probe mismatch", p[0], p[1], res)
    print("probe mismatches", mismatch, "of", len(probes))
