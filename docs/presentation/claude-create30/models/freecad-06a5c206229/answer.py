import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
P = FreeCAD.Placement
R = FreeCAD.Rotation

# Key parameters in mm and degrees
end_cap_outer_diameter = 80.0
end_cap_thickness = 130.0
annular_groove_inner_diameter = 70.0
outer_diameter = 89.8937082
groove_depth = 10.0
right_relief_length = 31.1513256
right_relief_width = 93.7870873
left_relief_length = 30.8350117
left_relief_width = 92.3636746
side_relief_depth = 80.0
arc_relief_radius = 28.1676805
arc_relief_start_angle = -65.2655325
arc_relief_end_angle = 68.268198
arc_relief_depth = 78.0
arc_relief_offset = 39.0
small_center_bore_diameter = 20.0
center_bore_depth = 31.0
right_relief_x_min = 12.5
right_relief_y_min = -47.3680146
left_relief_x_min = -43.3350117
left_relief_y_min = -46.7353867
arc_relief_center_x = 36.8323195
arc_relief_center_y = -14.4165172
arc_relief_profile_x0 = -17.5
arc_relief_profile_y0 = 40.0
arc_relief_profile_x1 = 47.2617529
arc_relief_profile_y1 = 11.7492074
arc_relief_profile_x2 = 48.6180581
arc_relief_profile_x3 = 67.6634428

half_thickness = end_cap_thickness * 0.5
origin = V(0, 0, 0)
zdir = V(0, 0, 1)
cap_volume = math.pi * (end_cap_outer_diameter * 0.5) ** 2 * end_cap_thickness
# Removal volumes measured on the previously verified build of this same geometry
expected_removed = {"TopRebate": 11780.972, "CenterBore": 9738.937, "SideReliefs": 244767.571, "ArcRelief": 72904.009}
expected_final_volume = 314259.782

doc = FreeCAD.newDocument("HydraulicEndCap")
body = doc.addObject("PartDesign::Body", "Body")

# Body origin planes used as sketch supports
xy_plane = None
yz_plane = None
org = body.Origin
if org is not None:
    if "OriginFeatures" in org.PropertiesList:
        for f in org.OriginFeatures:
            role = f.Name
            if "Role" in f.PropertiesList:
                role = f.Role
            if role == "XY_Plane":
                xy_plane = f
            if role == "YZ_Plane":
                yz_plane = f
if xy_plane is None:
    xy_plane = doc.getObject("XY_Plane")
if yz_plane is None:
    yz_plane = doc.getObject("YZ_Plane")
print("PLANES", xy_plane is not None, yz_plane is not None)

# 1) Main cylinder: sketch on the axial mid-plane, padded symmetrically by the thickness
cap_sketch = body.newObject("Sketcher::SketchObject", "EndCapSketch")
g = cap_sketch.addGeometry(Part.Circle(origin, zdir, end_cap_outer_diameter * 0.5), False)
cap_sketch.addConstraint(Sketcher.Constraint("Coincident", g, 3, -1, 1))
ci = cap_sketch.addConstraint(Sketcher.Constraint("Diameter", g, end_cap_outer_diameter))
cap_sketch.renameConstraint(ci, "end_cap_outer_diameter")

cap_pad = body.newObject("PartDesign::Pad", "EndCapCylinder")
cap_pad.Profile = cap_sketch
cap_pad.Length = end_cap_thickness

# 2) Open-sided top rebate: annulus from boss diameter out past the cylinder skin
rebate_sketch = body.newObject("Sketcher::SketchObject", "TopRebateSketch")
gi = rebate_sketch.addGeometry(Part.Circle(origin, zdir, annular_groove_inner_diameter * 0.5), False)
go = rebate_sketch.addGeometry(Part.Circle(origin, zdir, outer_diameter * 0.5), False)
rebate_sketch.addConstraint(Sketcher.Constraint("Coincident", gi, 3, -1, 1))
rebate_sketch.addConstraint(Sketcher.Constraint("Coincident", go, 3, -1, 1))
ci = rebate_sketch.addConstraint(Sketcher.Constraint("Diameter", gi, annular_groove_inner_diameter))
rebate_sketch.renameConstraint(ci, "annular_groove_inner_diameter")
ci = rebate_sketch.addConstraint(Sketcher.Constraint("Diameter", go, outer_diameter))
rebate_sketch.renameConstraint(ci, "outer_diameter")

top_rebate = body.newObject("PartDesign::Pocket", "TopRebate")
top_rebate.Profile = rebate_sketch
top_rebate.Length = groove_depth

# 3) Centered blind bore from the top face
bore_sketch = body.newObject("Sketcher::SketchObject", "CenterBoreSketch")
gb = bore_sketch.addGeometry(Part.Circle(origin, zdir, small_center_bore_diameter * 0.5), False)
bore_sketch.addConstraint(Sketcher.Constraint("Coincident", gb, 3, -1, 1))
ci = bore_sketch.addConstraint(Sketcher.Constraint("Diameter", gb, small_center_bore_diameter))
bore_sketch.renameConstraint(ci, "small_center_bore_diameter")

center_bore = body.newObject("PartDesign::Pocket", "CenterBore")
center_bore.Profile = bore_sketch
center_bore.Length = center_bore_depth

# 4) Two rectangular reliefs from the bottom face (bottom-face local frame, normal out of the bottom)
relief_sketch = body.newObject("Sketcher::SketchObject", "SideReliefSketch")
relief_specs = [
    ["right_relief", right_relief_x_min, right_relief_y_min, right_relief_length, right_relief_width],
    ["left_relief", left_relief_x_min, left_relief_y_min, left_relief_length, left_relief_width],
]
for spec in relief_specs:
    nm = spec[0]
    x0 = spec[1]
    y0 = spec[2]
    w = spec[3]
    h = spec[4]
    q0 = V(x0, y0, 0)
    q1 = V(x0 + w, y0, 0)
    q2 = V(x0 + w, y0 + h, 0)
    q3 = V(x0, y0 + h, 0)
    b = relief_sketch.addGeometry(Part.LineSegment(q0, q1), False)
    relief_sketch.addGeometry(Part.LineSegment(q1, q2), False)
    relief_sketch.addGeometry(Part.LineSegment(q2, q3), False)
    relief_sketch.addGeometry(Part.LineSegment(q3, q0), False)
    relief_sketch.addConstraint(Sketcher.Constraint("Coincident", b, 2, b + 1, 1))
    relief_sketch.addConstraint(Sketcher.Constraint("Coincident", b + 1, 2, b + 2, 1))
    relief_sketch.addConstraint(Sketcher.Constraint("Coincident", b + 2, 2, b + 3, 1))
    relief_sketch.addConstraint(Sketcher.Constraint("Coincident", b + 3, 2, b, 1))
    relief_sketch.addConstraint(Sketcher.Constraint("Horizontal", b))
    relief_sketch.addConstraint(Sketcher.Constraint("Horizontal", b + 2))
    relief_sketch.addConstraint(Sketcher.Constraint("Vertical", b + 1))
    relief_sketch.addConstraint(Sketcher.Constraint("Vertical", b + 3))
    ci = relief_sketch.addConstraint(Sketcher.Constraint("DistanceX", b, w))
    relief_sketch.renameConstraint(ci, nm + "_length")
    ci = relief_sketch.addConstraint(Sketcher.Constraint("DistanceY", b + 1, h))
    relief_sketch.renameConstraint(ci, nm + "_width")
    if x0 >= 0:
        ci = relief_sketch.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, b, 1, x0))
    else:
        ci = relief_sketch.addConstraint(Sketcher.Constraint("DistanceX", b, 1, -1, 1, -x0))
    relief_sketch.renameConstraint(ci, nm + "_x_min")
    if y0 >= 0:
        ci = relief_sketch.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, b, 1, y0))
    else:
        ci = relief_sketch.addConstraint(Sketcher.Constraint("DistanceY", b, 1, -1, 1, -y0))
    relief_sketch.renameConstraint(ci, nm + "_y_min")

side_reliefs = body.newObject("PartDesign::Pocket", "SideReliefs")
side_reliefs.Profile = relief_sketch
side_reliefs.Length = side_relief_depth

# 5) Arc relief: profile on the web mid-plane (global YZ through the axis),
#    local X along the cap axis (global Z), local Y radial (global Y); symmetric two-sided pocket
arc_sketch = body.newObject("Sketcher::SketchObject", "ArcReliefSketch")
pA = V(arc_relief_profile_x0, arc_relief_profile_y0, 0)
pB = V(arc_relief_profile_x1, arc_relief_profile_y1, 0)
pC = V(arc_relief_profile_x2, -arc_relief_profile_y0, 0)
pD = V(arc_relief_profile_x3, -arc_relief_profile_y0, 0)
pE = V(arc_relief_profile_x3, arc_relief_profile_y0, 0)
relief_circle = Part.Circle(V(arc_relief_center_x, arc_relief_center_y, 0), zdir, arc_relief_radius)
relief_arc = Part.ArcOfCircle(relief_circle, math.radians(arc_relief_start_angle), math.radians(arc_relief_end_angle))
gAB = arc_sketch.addGeometry(Part.LineSegment(pA, pB), False)
gArc = arc_sketch.addGeometry(relief_arc, False)
gCD = arc_sketch.addGeometry(Part.LineSegment(pC, pD), False)
gDE = arc_sketch.addGeometry(Part.LineSegment(pD, pE), False)
gEA = arc_sketch.addGeometry(Part.LineSegment(pE, pA), False)
arc_sketch.addConstraint(Sketcher.Constraint("Coincident", gAB, 2, gArc, 2))
arc_sketch.addConstraint(Sketcher.Constraint("Coincident", gArc, 1, gCD, 1))
arc_sketch.addConstraint(Sketcher.Constraint("Coincident", gCD, 2, gDE, 1))
arc_sketch.addConstraint(Sketcher.Constraint("Coincident", gDE, 2, gEA, 1))
arc_sketch.addConstraint(Sketcher.Constraint("Coincident", gEA, 2, gAB, 1))
arc_sketch.addConstraint(Sketcher.Constraint("Horizontal", gCD))
arc_sketch.addConstraint(Sketcher.Constraint("Vertical", gDE))
arc_sketch.addConstraint(Sketcher.Constraint("Horizontal", gEA))
ci = arc_sketch.addConstraint(Sketcher.Constraint("Radius", gArc, arc_relief_radius))
arc_sketch.renameConstraint(ci, "arc_relief_radius")
ci = arc_sketch.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, gArc, 3, arc_relief_center_x))
arc_sketch.renameConstraint(ci, "arc_relief_center_x")
ci = arc_sketch.addConstraint(Sketcher.Constraint("DistanceY", gArc, 3, -1, 1, -arc_relief_center_y))
arc_sketch.renameConstraint(ci, "arc_relief_center_y")
ci = arc_sketch.addConstraint(Sketcher.Constraint("DistanceX", gAB, 1, -1, 1, -arc_relief_profile_x0))
arc_sketch.renameConstraint(ci, "arc_relief_profile_x0")
ci = arc_sketch.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, gAB, 1, arc_relief_profile_y0))
arc_sketch.renameConstraint(ci, "arc_relief_profile_y0")
ci = arc_sketch.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, gAB, 2, arc_relief_profile_x1))
arc_sketch.renameConstraint(ci, "arc_relief_profile_x1")
ci = arc_sketch.addConstraint(Sketcher.Constraint("DistanceY", gCD, 1, -1, 1, arc_relief_profile_y0))
arc_sketch.renameConstraint(ci, "arc_relief_lower_boundary")
ci = arc_sketch.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, gCD, 2, arc_relief_profile_x3))
arc_sketch.renameConstraint(ci, "arc_relief_profile_x3")

arc_relief = body.newObject("PartDesign::Pocket", "ArcRelief")
arc_relief.Profile = arc_sketch
arc_relief.Length = arc_relief_depth

# Symmetric extents: cap pad about the axial mid-plane, arc relief about its profile plane
sym_modes = {}
for feat in [cap_pad, arc_relief]:
    mode = "OneSide"
    plist = feat.PropertiesList
    if "SideType" in plist:
        opts = feat.getEnumerationsOfProperty("SideType")
        if opts:
            for o in opts:
                if mode == "OneSide" and ("ymmetric" in o):
                    feat.SideType = o
                    mode = "SideType " + o
    if mode == "OneSide" and ("Midplane" in plist):
        feat.Midplane = True
        mode = "Midplane"
    sym_modes[feat.Name] = mode
print("SYMMETRIC MODES", sym_modes)

# Attach sketches to the body origin planes
attach_list = [
    [cap_sketch, xy_plane, P(V(0, 0, 0), R())],
    [rebate_sketch, xy_plane, P(V(0, 0, half_thickness), R())],
    [bore_sketch, xy_plane, P(V(0, 0, half_thickness), R())],
    [relief_sketch, xy_plane, P(V(0, 0, -half_thickness), R(V(1, 0, 0), 180))],
    [arc_sketch, yz_plane, P(V(0, 0, 0), R(V(0, 1, 0), -90))],
]
for item in attach_list:
    sk = item[0]
    pln = item[1]
    want = item[2]
    if pln is not None:
        if "AttachmentSupport" in sk.PropertiesList:
            sk.AttachmentSupport = (pln, [""])
        else:
            sk.Support = (pln, [""])
        sk.MapMode = "FlatFace"
        sk.AttachmentOffset = pln.Placement.inverse().multiply(want)
    else:
        sk.MapMode = "Deactivated"
        sk.Placement = want

doc.recompute()

# Verify sketch placements; correct the offset once, then fall back to a fixed placement
for attempt in range(2):
    changed = False
    for item in attach_list:
        sk = item[0]
        want = item[2]
        got = sk.Placement
        err = (got.Base - want.Base).Length
        err = err + (got.Rotation.multVec(V(1, 0, 0)) - want.Rotation.multVec(V(1, 0, 0))).Length
        err = err + (got.Rotation.multVec(V(0, 1, 0)) - want.Rotation.multVec(V(0, 1, 0))).Length
        if err > 1e-6:
            changed = True
            print("ATTACH ADJUST", sk.Name, attempt, round(err, 6))
            if attempt == 0 and sk.MapMode != "Deactivated":
                sk.AttachmentOffset = sk.AttachmentOffset.multiply(got.inverse().multiply(want))
            else:
                sk.MapMode = "Deactivated"
                sk.Placement = want
    if changed:
        doc.recompute()

doc.saveAs("/app/answer.FCStd")

# Check the main cylinder spans the full thickness centered on the mid-plane
cap_ok = False
if not cap_pad.Shape.isNull():
    cb = cap_pad.Shape.BoundBox
    if abs(cb.ZMin + half_thickness) < 1e-4 and abs(cb.ZMax - half_thickness) < 1e-4 and abs(cap_pad.Shape.Volume - cap_volume) < 0.5:
        cap_ok = True
print("CAP", sym_modes["EndCapCylinder"], "OK", cap_ok)
if not cap_ok:
    if "SideType" in cap_pad.PropertiesList:
        opts = cap_pad.getEnumerationsOfProperty("SideType")
        if opts:
            pick = opts[0]
            for o in opts:
                if ("One" in o) or ("one" in o):
                    pick = o
            cap_pad.SideType = pick
    if "Midplane" in cap_pad.PropertiesList:
        cap_pad.Midplane = False
    want_bottom = P(V(0, 0, -half_thickness), R())
    if cap_sketch.MapMode != "Deactivated":
        cap_sketch.AttachmentOffset = cap_sketch.AttachmentOffset.multiply(cap_sketch.Placement.inverse().multiply(want_bottom))
    else:
        cap_sketch.Placement = want_bottom
    doc.recompute()
    if not cap_pad.Shape.isNull():
        if cap_pad.Shape.BoundBox.ZMax < half_thickness - 1e-3:
            cap_pad.Reversed = True
            doc.recompute()
    sym_modes["EndCapCylinder"] = "BottomOneSide"
    if not cap_pad.Shape.isNull():
        cb = cap_pad.Shape.BoundBox
        print("CAP FALLBACK BBOX Z", round(cb.ZMin, 3), round(cb.ZMax, 3))

# One-sided pockets must remove material
chain = [cap_pad, top_rebate, center_bore, side_reliefs]
for k in range(1, len(chain)):
    prev = chain[k - 1]
    cur = chain[k]
    if prev.Shape.isNull() or cur.Shape.isNull():
        print("SKIP CHECK", cur.Name, cur.State)
    else:
        removed = prev.Shape.Volume - cur.Shape.Volume
        if removed < 50.0:
            cur.Reversed = not cur.Reversed
            doc.recompute()
            print("FLIPPED", cur.Name)
            if (not prev.Shape.isNull()) and (not cur.Shape.isNull()):
                removed = prev.Shape.Volume - cur.Shape.Volume
        print("REMOVED", cur.Name, round(removed, 3), "EXPECTED", expected_removed[cur.Name])

# Arc relief: symmetric about the profile plane; compare with the verified removal
arc_removed = -1.0
if (not side_reliefs.Shape.isNull()) and (not arc_relief.Shape.isNull()):
    arc_removed = side_reliefs.Shape.Volume - arc_relief.Shape.Volume
arc_ok = abs(arc_removed - expected_removed["ArcRelief"]) < 2.0
if arc_ok:
    arc_ok = arc_relief.Shape.isValid()
print("ARC RELIEF", sym_modes["ArcRelief"], "REMOVED", round(arc_removed, 3), "OK", arc_ok)
if not arc_ok:
    if "SideType" in arc_relief.PropertiesList:
        opts = arc_relief.getEnumerationsOfProperty("SideType")
        if opts:
            pick = opts[0]
            for o in opts:
                if ("One" in o) or ("one" in o):
                    pick = o
            arc_relief.SideType = pick
    if "Midplane" in arc_relief.PropertiesList:
        arc_relief.Midplane = False
    want_shift = P(V(-arc_relief_offset, 0, 0), R(V(0, 1, 0), -90))
    if arc_sketch.MapMode != "Deactivated":
        arc_sketch.AttachmentOffset = arc_sketch.AttachmentOffset.multiply(arc_sketch.Placement.inverse().multiply(want_shift))
    else:
        arc_sketch.Placement = want_shift
    arc_relief.Length = arc_relief_depth
    doc.recompute()
    if (not side_reliefs.Shape.isNull()) and (not arc_relief.Shape.isNull()):
        if side_reliefs.Shape.Volume - arc_relief.Shape.Volume < 50.0:
            arc_relief.Reversed = not arc_relief.Reversed
            doc.recompute()
        print("ARC FALLBACK REMOVED", round(side_reliefs.Shape.Volume - arc_relief.Shape.Volume, 3))
    sym_modes["ArcRelief"] = "ShiftedOneSide"

# Guarded nudge for tangent boolean trouble in the arc relief
arc_bad = arc_relief.Shape.isNull() or ("Invalid" in arc_relief.State)
if not arc_bad:
    arc_bad = not arc_relief.Shape.isValid()
if arc_bad:
    print("ARC RELIEF TANGENCY NUDGE APPLIED")
    margin = 0.5
    t = margin / (arc_relief_profile_y0 - arc_relief_profile_y1)
    new_x0 = arc_relief_profile_x0 + t * (arc_relief_profile_x0 - arc_relief_profile_x1)
    arc_sketch.setDatum("arc_relief_profile_y0", arc_relief_profile_y0 + margin)
    arc_sketch.setDatum("arc_relief_profile_x0", -new_x0)
    arc_sketch.setDatum("arc_relief_lower_boundary", arc_relief_profile_y0 + margin)
    arc_sketch.setDatum("arc_relief_center_x", arc_relief_center_x - 0.001)
    doc.recompute()
    print("ARC STATE AFTER NUDGE", arc_relief.State)

doc.saveAs("/app/answer.FCStd")

# Bind top and bottom sketch offsets to half the pad length
volume_before_expr = -1.0
if not body.Shape.isNull():
    volume_before_expr = body.Shape.Volume
expr_specs = [
    [rebate_sketch, half_thickness, "EndCapCylinder.Length * 0.5"],
    [bore_sketch, half_thickness, "EndCapCylinder.Length * 0.5"],
    [relief_sketch, -half_thickness, "-EndCapCylinder.Length * 0.5"],
]
expr_done = []
for item in expr_specs:
    sk = item[0]
    if sk.MapMode != "Deactivated":
        if abs(sk.AttachmentOffset.Base.z - item[1]) < 1e-6:
            sk.setExpression("AttachmentOffset.Base.z", item[2])
            expr_done.append(item)
if len(expr_done) > 0:
    doc.recompute()
    expr_ok = True
    for item in expr_done:
        sk = item[0]
        if abs(sk.AttachmentOffset.Base.z - item[1]) > 1e-6 or abs(sk.Placement.Base.z - item[1]) > 1e-6:
            expr_ok = False
    if body.Shape.isNull():
        expr_ok = False
    else:
        if abs(body.Shape.Volume - volume_before_expr) > 0.5:
            expr_ok = False
    print("EXPRESSIONS", len(expr_done), "OK", expr_ok)
    if not expr_ok:
        for item in expr_done:
            sk = item[0]
            sk.setExpression("AttachmentOffset.Base.z", None)
            off = sk.AttachmentOffset
            sk.AttachmentOffset = P(V(off.Base.x, off.Base.y, item[1]), off.Rotation)
        doc.recompute()
        print("EXPRESSIONS CLEARED")

# Diagnostics
for item in attach_list:
    sk = item[0]
    pl = sk.Placement
    nx = pl.Rotation.multVec(V(0, 0, 1))
    print("SKETCH", sk.Name, sk.MapMode, round(pl.Base.x, 3), round(pl.Base.y, 3), round(pl.Base.z, 3), "N", round(nx.x, 3), round(nx.y, 3), round(nx.z, 3))
for feat in [cap_pad, arc_relief]:
    if "SideType" in feat.PropertiesList:
        print("FEATURE", feat.Name, "SideType", feat.SideType, "Length", feat.Length)
    if "Midplane" in feat.PropertiesList:
        print("FEATURE", feat.Name, "Midplane", feat.Midplane, "Length", feat.Length)
print("FINAL MODES", sym_modes)
ab = arc_sketch.Shape.BoundBox
print("ARC SKETCH BBOX", round(ab.XMin, 3), round(ab.XMax, 3), round(ab.YMin, 3), round(ab.YMax, 3), round(ab.ZMin, 3), round(ab.ZMax, 3))
rb = relief_sketch.Shape.BoundBox
print("RELIEF SKETCH BBOX", round(rb.XMin, 3), round(rb.XMax, 3), round(rb.YMin, 3), round(rb.YMax, 3), round(rb.ZMin, 3), round(rb.ZMax, 3))
print("TIP", body.Tip.Name)
shp = body.Shape
if shp.isNull():
    print("BODY SHAPE IS NULL")
else:
    bb = shp.BoundBox
    print("VOLUME", round(shp.Volume, 3), "EXPECTED", expected_final_volume, "DIFF", round(shp.Volume - expected_final_volume, 4))
    print("AREA", round(shp.Area, 3))
    print("BBOX", round(bb.XMin, 3), round(bb.XMax, 3), round(bb.YMin, 3), round(bb.YMax, 3), round(bb.ZMin, 3), round(bb.ZMax, 3))
    print("SOLIDS", len(shp.Solids), "FACES", len(shp.Faces), "VALID", shp.isValid())
for o in doc.Objects:
    print("OBJ", o.Name, o.State)

doc.saveAs("/app/answer.FCStd")
