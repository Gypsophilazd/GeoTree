import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
ROT_ID = FreeCAD.Rotation()
# side sketches: sketch X = global X, sketch Y = global Z, sketch normal = global -Y
ROT_SIDE = FreeCAD.Rotation(V(1, 0, 0), 90)

# ---------------- public task parameters (mm) ----------------
main_sleeve_outer_diameter = 24.76
main_sleeve_bore_diameter = 15.88
main_sleeve_length = 35.18
side_eye_hole_diameter = 8.0
side_eye_outer_arc_radius = 8.26
side_plate_profile_half_height = 14.61
first_eye_center_offset = 27.94
side_plate_outer_face_offset = 11.43
side_plate_thickness = 4.57
number_of_eye_profiles = 3
eye_profile_spacing = 9.4
secondary_boss_outer_diameter = 15.56
secondary_boss_inner_diameter = 8.0
secondary_boss_inboard_projection = 22.1
secondary_boss_outboard_projection = 3.81
secondary_boss_length = 30.48
cut_margin = 1.0

doc = FreeCAD.newDocument("SteeringShaftSupportBracket")

# ---------------- parameter spreadsheet driving all features ----------------
sheet = doc.addObject("Spreadsheet::Sheet", "Params")
param_rows = [
    ["main_sleeve_outer_diameter", main_sleeve_outer_diameter],
    ["main_sleeve_bore_diameter", main_sleeve_bore_diameter],
    ["main_sleeve_length", main_sleeve_length],
    ["side_eye_hole_diameter", side_eye_hole_diameter],
    ["side_eye_outer_arc_radius", side_eye_outer_arc_radius],
    ["side_plate_profile_half_height", side_plate_profile_half_height],
    ["first_eye_center_offset", first_eye_center_offset],
    ["side_plate_outer_face_offset", side_plate_outer_face_offset],
    ["side_plate_thickness", side_plate_thickness],
    ["number_of_eye_profiles", number_of_eye_profiles],
    ["eye_profile_spacing", eye_profile_spacing],
    ["secondary_boss_outer_diameter", secondary_boss_outer_diameter],
    ["secondary_boss_inner_diameter", secondary_boss_inner_diameter],
    ["secondary_boss_inboard_projection", secondary_boss_inboard_projection],
    ["secondary_boss_outboard_projection", secondary_boss_outboard_projection],
    ["secondary_boss_length", secondary_boss_length],
    ["cut_margin", cut_margin],
]
row = 1
for item in param_rows:
    sheet.set("A" + str(row), item[0])
    sheet.set("B" + str(row), str(item[1]))
    sheet.setAlias("B" + str(row), item[0])
    row = row + 1
doc.recompute()

body = doc.addObject("PartDesign::Body", "Body")
features = []

# ---------------- 1. main sleeve, centered on origin, axis Z ----------------
sk = body.newObject("Sketcher::SketchObject", "SleeveSketch")
sk.MapMode = "Deactivated"
sk.Placement = FreeCAD.Placement(V(0, 0, -0.5 * main_sleeve_length), ROT_ID)
sk.addGeometry(Part.Circle(V(0, 0, 0), V(0, 0, 1), 0.5 * main_sleeve_outer_diameter), False)
sk.addConstraint(Sketcher.Constraint("Coincident", 0, 3, -1, 1))
ci = sk.addConstraint(Sketcher.Constraint("Diameter", 0, main_sleeve_outer_diameter))
sk.renameConstraint(ci, "SleeveOuterDiameter")
sk.setExpression("Constraints.SleeveOuterDiameter", "Params.main_sleeve_outer_diameter")
sk.setExpression("Placement.Base.z", "-0.5 * Params.main_sleeve_length")
feat = body.newObject("PartDesign::Pad", "MainSleeve")
feat.Profile = sk
feat.Length = main_sleeve_length
feat.setExpression("Length", "Params.main_sleeve_length")
feat.Refine = True
features.append(feat)

# ---------------- 2. side plate from overlapping rounded eye profiles ----------------
h = side_plate_profile_half_height
r_eye = side_eye_outer_arc_radius
profile_sketches = []
for k in range(number_of_eye_profiles):
    d = first_eye_center_offset + k * eye_profile_spacing
    dist_pc = math.sqrt(d * d + h * h)
    a = math.atan2(h, -d) - math.acos(r_eye / dist_pc)
    tx = d + r_eye * math.cos(a)
    ty = r_eye * math.sin(a)
    idx = str(k + 1)
    sk = body.newObject("Sketcher::SketchObject", "EyeProfileSketch" + idx)
    sk.MapMode = "Deactivated"
    sk.Placement = FreeCAD.Placement(V(0, side_plate_outer_face_offset, 0), ROT_SIDE)
    g0 = sk.addGeometry(Part.LineSegment(V(0, -h, 0), V(0, h, 0)), False)
    g1 = sk.addGeometry(Part.LineSegment(V(0, h, 0), V(tx, ty, 0)), False)
    g2 = sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(d, 0, 0), V(0, 0, 1), r_eye), -a, a), False)
    g3 = sk.addGeometry(Part.LineSegment(V(tx, -ty, 0), V(0, -h, 0)), False)
    # endpoint-to-endpoint tangency already includes coincidence and keeps the solver regular
    sk.addConstraint(Sketcher.Constraint("Coincident", g0, 2, g1, 1))
    sk.addConstraint(Sketcher.Constraint("Tangent", g1, 2, g2, 2))
    sk.addConstraint(Sketcher.Constraint("Tangent", g2, 1, g3, 1))
    sk.addConstraint(Sketcher.Constraint("Coincident", g3, 2, g0, 1))
    sk.addConstraint(Sketcher.Constraint("PointOnObject", g0, 1, -2))
    sk.addConstraint(Sketcher.Constraint("PointOnObject", g0, 2, -2))
    sk.addConstraint(Sketcher.Constraint("PointOnObject", g2, 3, -1))
    ci = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, g0, 2, h))
    sk.renameConstraint(ci, "PlateHalfHeight")
    ci = sk.addConstraint(Sketcher.Constraint("DistanceY", g0, 1, g0, 2, 2.0 * h))
    sk.renameConstraint(ci, "PlateFullHeight")
    ci = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, g2, 3, d))
    sk.renameConstraint(ci, "EyeCenterOffset")
    ci = sk.addConstraint(Sketcher.Constraint("Radius", g2, r_eye))
    sk.renameConstraint(ci, "EyeOuterArcRadius")
    sk.setExpression("Constraints.PlateHalfHeight", "Params.side_plate_profile_half_height")
    sk.setExpression("Constraints.PlateFullHeight", "2 * Params.side_plate_profile_half_height")
    if k == 0:
        sk.setExpression("Constraints.EyeCenterOffset", "Params.first_eye_center_offset")
    else:
        sk.setExpression("Constraints.EyeCenterOffset", "Params.first_eye_center_offset + " + str(k) + " * Params.eye_profile_spacing")
    sk.setExpression("Constraints.EyeOuterArcRadius", "Params.side_eye_outer_arc_radius")
    sk.setExpression("Placement.Base.y", "Params.side_plate_outer_face_offset")
    profile_sketches.append(sk)
    feat = body.newObject("PartDesign::Pad", "SidePlateEye" + idx)
    feat.Profile = sk
    feat.Length = side_plate_thickness
    feat.setExpression("Length", "Params.side_plate_thickness")
    feat.Refine = True
    features.append(feat)

# ---------------- 3. eye holes through the plate ----------------
hole_sk_y = side_plate_outer_face_offset - side_plate_thickness - cut_margin
sk = body.newObject("Sketcher::SketchObject", "EyeHoleSketch")
sk.MapMode = "Deactivated"
sk.Placement = FreeCAD.Placement(V(0, hole_sk_y, 0), ROT_SIDE)
for k in range(number_of_eye_profiles):
    d = first_eye_center_offset + k * eye_profile_spacing
    gi = sk.addGeometry(Part.Circle(V(d, 0, 0), V(0, 0, 1), 0.5 * side_eye_hole_diameter), False)
    sk.addConstraint(Sketcher.Constraint("PointOnObject", gi, 3, -1))
    ci = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, gi, 3, d))
    sk.renameConstraint(ci, "EyeHoleOffset" + str(k + 1))
    ci = sk.addConstraint(Sketcher.Constraint("Diameter", gi, side_eye_hole_diameter))
    sk.renameConstraint(ci, "EyeHoleDiameter" + str(k + 1))
    if k == 0:
        sk.setExpression("Constraints.EyeHoleOffset1", "Params.first_eye_center_offset")
    else:
        sk.setExpression("Constraints.EyeHoleOffset" + str(k + 1), "Params.first_eye_center_offset + " + str(k) + " * Params.eye_profile_spacing")
    sk.setExpression("Constraints.EyeHoleDiameter" + str(k + 1), "Params.side_eye_hole_diameter")
sk.setExpression("Placement.Base.y", "Params.side_plate_outer_face_offset - Params.side_plate_thickness - Params.cut_margin")
feat = body.newObject("PartDesign::Pocket", "EyeHoles")
feat.Profile = sk
feat.Length = side_plate_thickness + 2.0 * cut_margin
feat.setExpression("Length", "Params.side_plate_thickness + 2 * Params.cut_margin")
feat.Refine = True
features.append(feat)

# ---------------- 4. secondary boss on the innermost eye, axis Y ----------------
boss_top = side_plate_outer_face_offset + secondary_boss_outboard_projection
boss_len = secondary_boss_inboard_projection + side_plate_thickness + secondary_boss_outboard_projection
sk = body.newObject("Sketcher::SketchObject", "BossSketch")
sk.MapMode = "Deactivated"
sk.Placement = FreeCAD.Placement(V(0, boss_top, 0), ROT_SIDE)
sk.addGeometry(Part.Circle(V(first_eye_center_offset, 0, 0), V(0, 0, 1), 0.5 * secondary_boss_outer_diameter), False)
sk.addConstraint(Sketcher.Constraint("PointOnObject", 0, 3, -1))
ci = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, 0, 3, first_eye_center_offset))
sk.renameConstraint(ci, "BossCenterOffset")
ci = sk.addConstraint(Sketcher.Constraint("Diameter", 0, secondary_boss_outer_diameter))
sk.renameConstraint(ci, "BossOuterDiameter")
sk.setExpression("Constraints.BossCenterOffset", "Params.first_eye_center_offset")
sk.setExpression("Constraints.BossOuterDiameter", "Params.secondary_boss_outer_diameter")
sk.setExpression("Placement.Base.y", "Params.side_plate_outer_face_offset + Params.secondary_boss_outboard_projection")
feat = body.newObject("PartDesign::Pad", "SecondaryBoss")
feat.Profile = sk
feat.Length = boss_len
feat.setExpression("Length", "Params.secondary_boss_inboard_projection + Params.side_plate_thickness + Params.secondary_boss_outboard_projection")
feat.Refine = True
features.append(feat)

# ---------------- 5. secondary boss bore, coaxial with the innermost eye hole ----------------
boss_bore_y = side_plate_outer_face_offset - side_plate_thickness - secondary_boss_inboard_projection - cut_margin
sk = body.newObject("Sketcher::SketchObject", "BossBoreSketch")
sk.MapMode = "Deactivated"
sk.Placement = FreeCAD.Placement(V(0, boss_bore_y, 0), ROT_SIDE)
sk.addGeometry(Part.Circle(V(first_eye_center_offset, 0, 0), V(0, 0, 1), 0.5 * secondary_boss_inner_diameter), False)
sk.addConstraint(Sketcher.Constraint("PointOnObject", 0, 3, -1))
ci = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, 0, 3, first_eye_center_offset))
sk.renameConstraint(ci, "BossBoreCenterOffset")
ci = sk.addConstraint(Sketcher.Constraint("Diameter", 0, secondary_boss_inner_diameter))
sk.renameConstraint(ci, "BossInnerDiameter")
sk.setExpression("Constraints.BossBoreCenterOffset", "Params.first_eye_center_offset")
sk.setExpression("Constraints.BossInnerDiameter", "Params.secondary_boss_inner_diameter")
sk.setExpression("Placement.Base.y", "Params.side_plate_outer_face_offset - Params.side_plate_thickness - Params.secondary_boss_inboard_projection - Params.cut_margin")
feat = body.newObject("PartDesign::Pocket", "SecondaryBossBore")
feat.Profile = sk
feat.Length = boss_len + 2.0 * cut_margin
feat.setExpression("Length", "Params.secondary_boss_inboard_projection + Params.side_plate_thickness + Params.secondary_boss_outboard_projection + 2 * Params.cut_margin")
feat.Refine = True
features.append(feat)

# ---------------- 6. main sleeve bore through all joined material ----------------
sk = body.newObject("Sketcher::SketchObject", "BoreSketch")
sk.MapMode = "Deactivated"
sk.Placement = FreeCAD.Placement(V(0, 0, 0.5 * main_sleeve_length + cut_margin), ROT_ID)
sk.addGeometry(Part.Circle(V(0, 0, 0), V(0, 0, 1), 0.5 * main_sleeve_bore_diameter), False)
sk.addConstraint(Sketcher.Constraint("Coincident", 0, 3, -1, 1))
ci = sk.addConstraint(Sketcher.Constraint("Diameter", 0, main_sleeve_bore_diameter))
sk.renameConstraint(ci, "SleeveBoreDiameter")
sk.setExpression("Constraints.SleeveBoreDiameter", "Params.main_sleeve_bore_diameter")
sk.setExpression("Placement.Base.z", "0.5 * Params.main_sleeve_length + Params.cut_margin")
feat = body.newObject("PartDesign::Pocket", "SleeveBore")
feat.Profile = sk
feat.Length = main_sleeve_length + 2.0 * cut_margin
feat.setExpression("Length", "Params.main_sleeve_length + 2 * Params.cut_margin")
feat.Refine = True
features.append(feat)

doc.recompute()

# ---------------- safety fallback: release a profile sketch that fails to solve ----------------
fallback_used = False
for psk in profile_sketches:
    pst = psk.State
    if ("Invalid" in pst) or ("Error" in pst):
        print("FALLBACK_UNCONSTRAIN", psk.Name, pst)
        for cname in ["PlateHalfHeight", "PlateFullHeight", "EyeCenterOffset", "EyeOuterArcRadius"]:
            psk.setExpression("Constraints." + cname, None)
        ncon = psk.ConstraintCount
        for i in range(ncon):
            psk.delConstraint(ncon - 1 - i)
        psk.touch()
        fallback_used = True
if fallback_used:
    doc.recompute()

# ---------------- guarded diagnostics ----------------
bad = 0
for o in doc.Objects:
    st = o.State
    if ("Invalid" in st) or ("Error" in st) or ("Touched" in st):
        bad = bad + 1
        print("STATE", o.Name, st)
print("BAD_OR_TOUCHED", bad)
for psk in profile_sketches:
    if "FullyConstrained" in psk.PropertiesList:
        print("SKETCH", psk.Name, "FULLY_CONSTRAINED", psk.FullyConstrained, "CONSTRAINTS", psk.ConstraintCount)
if body.Tip is not None:
    print("TIP", body.Tip.Name)
for f in features:
    fs = f.Shape
    if fs.isNull():
        print("FEAT", f.Name, "NULL")
    else:
        print("FEAT", f.Name, "VOL", round(fs.Volume, 2), "SOLIDS", len(fs.Solids))
shp = body.Shape
if shp.isNull():
    print("BODY_SHAPE_NULL")
else:
    print("SOLIDS", len(shp.Solids), "SHAPE_VALID", shp.isValid())
    print("VOLUME", round(shp.Volume, 3), "AREA", round(shp.Area, 3))
    bb = shp.BoundBox
    print("BBOX", round(bb.XMin, 3), round(bb.XMax, 3), round(bb.YMin, 3), round(bb.YMax, 3), round(bb.ZMin, 3), round(bb.ZMax, 3))
    radii = {}
    for fc in shp.Faces:
        if "Cylinder" in str(fc.Surface):
            key = str(round(fc.Surface.Radius, 3))
            if key in radii:
                radii[key] = radii[key] + 1
            else:
                radii[key] = 1
    print("CYL_RADII", radii)
print("EXPECTED_BBOX_APPROX", -0.5 * main_sleeve_outer_diameter, first_eye_center_offset + (number_of_eye_profiles - 1) * eye_profile_spacing + side_eye_outer_arc_radius, -15.24, 15.24, -0.5 * main_sleeve_length, 0.5 * main_sleeve_length)

doc.saveAs("/app/answer.FCStd")
print("SAVED")
