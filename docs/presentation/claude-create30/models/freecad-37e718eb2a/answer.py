import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
doc = FreeCAD.newDocument("FlangedMountingBracket")

# ---------------- key parameters in mm ----------------
corner_arc_radius = 63.50
plate_thickness = 482.60
cross_section_length = 255.93
cross_section_width = 255.94
support_profile_inner_wall_top_y = 175.36
support_profile_upper_shoulder_x = 58.62
support_profile_upper_apex_x = 139.19
support_profile_outer_diagonal_y = 139.19
support_profile_neck_x = 165.10
support_profile_neck_y = 48.36
number_of_mounting_holes = 3
mounting_hole_diameter = 127.00
adjacent_hole_center_spacing = 146.05
shaped_opening_depth = 120.65
concave_profile_arc_radius = 76.20
mounting_lobe_arc_radius = 12.70
profile_mounting_hole_diameter = 25.40
inner_lobe_center_x = -73.03
outer_lobe_center_x = -219.07
lobe_center_y = 55.88
secondary_concave_center_y = 0.01
outer_loop_upper_inner_x = -176.49
outer_loop_lower_inner_x = -176.52
outer_loop_outer_x = -228.60
outer_loop_upper_y = 69.86
outer_loop_lower_y = -69.84
outer_loop_lobe_join_offset_y = 64.28
outer_loop_lobe_inner_offset_y = 47.48
lens_outer_x = -30.45
upper_lens_inner_x = -115.61
lower_lens_inner_x = -115.58
number_of_secondary_mounting_holes = 2
small_mounting_hole_diameter = 9.52
small_hole_depth = 76.00
bracket_plate_thickness = 25.40
blind_recess_depth = 22.00
opposed_flange_count = 2
flange_recess_root_x = -152.40
flange_recess_root_outer_y = 53.62
flange_recess_root_inner_y = 48.62
flange_recess_upper_inner_x = -38.36
flange_recess_upper_edge_y = 162.66
flange_recess_mid_x = -63.88
flange_recess_apex_x = -139.19
flange_recess_apex_y = 237.98
flange_recess_outer_x = -237.97
flange_recess_outer_y = 139.20

pi = math.pi
R = corner_arc_radius
HT = plate_thickness * 0.5

# ---------------- driving parameter spreadsheet ----------------
sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
sheet_items = [
    ["plate_thickness", plate_thickness],
    ["bracket_plate_thickness", bracket_plate_thickness],
    ["blind_recess_depth", blind_recess_depth],
    ["shaped_opening_depth", shaped_opening_depth],
    ["small_hole_depth", small_hole_depth],
    ["corner_arc_radius", corner_arc_radius],
    ["mounting_hole_diameter", mounting_hole_diameter],
    ["adjacent_hole_center_spacing", adjacent_hole_center_spacing],
    ["concave_profile_arc_radius", concave_profile_arc_radius],
    ["mounting_lobe_arc_radius", mounting_lobe_arc_radius],
    ["profile_mounting_hole_diameter", profile_mounting_hole_diameter],
    ["small_mounting_hole_diameter", small_mounting_hole_diameter],
    ["inner_lobe_center_x", inner_lobe_center_x],
    ["outer_lobe_center_x", outer_lobe_center_x],
    ["lobe_center_y", lobe_center_y],
    ["number_of_mounting_holes", number_of_mounting_holes],
    ["number_of_secondary_mounting_holes", number_of_secondary_mounting_holes],
    ["opposed_flange_count", opposed_flange_count]]
row = 1
for item in sheet_items:
    sheet.set("A" + str(row), item[0])
    sheet.set("B" + str(row), str(item[1]))
    sheet.setAlias("B" + str(row), item[0])
    row = row + 1
doc.recompute()

EX_CORNER = "Parameters.corner_arc_radius"
EX_BORE = "Parameters.mounting_hole_diameter * 0.5"
EX_SPACING = "Parameters.adjacent_hole_center_spacing"
EX_CONCAVE = "Parameters.concave_profile_arc_radius"
EX_LOBE = "Parameters.mounting_lobe_arc_radius"
EX_PHOLE = "Parameters.profile_mounting_hole_diameter * 0.5"
EX_SMALL = "Parameters.small_mounting_hole_diameter * 0.5"
EX_INNER_X = "-Parameters.inner_lobe_center_x"
EX_OUTER_X = "-Parameters.outer_lobe_center_x"
EX_LOBE_Y = "Parameters.lobe_center_y"

# ---------------- body and origin datums ----------------
body = doc.addObject("PartDesign::Body", "Body")
xy = None
zax = None
for f in body.Origin.OriginFeatures:
    rr = ""
    if "Role" in f.PropertiesList:
        rr = str(f.Role)
    tag = str(f.Name) + " " + rr
    if "XY_Plane" in tag:
        xy = f
    if "Z_Axis" in tag:
        zax = f
print("ORIGIN", xy, zax)

# ---------------- supporting outline (positive quadrant) and its reflection ----------------
pts = [[0.0, R], [0.0, support_profile_inner_wall_top_y], [support_profile_upper_shoulder_x, support_profile_inner_wall_top_y], [support_profile_upper_apex_x, cross_section_width], [cross_section_length, support_profile_outer_diagonal_y], [support_profile_neck_x, support_profile_neck_y], [support_profile_neck_x, 0.0], [R, 0.0]]
prof_q1 = [["A", 0.0, 0.0, R, 0.0, pi * 0.5, EX_CORNER]]
prof_q2 = [["A", 0.0, 0.0, R, pi * 0.5, pi, EX_CORNER]]
for i in range(len(pts) - 1):
    pa = pts[i]
    pb = pts[i + 1]
    prof_q1.append(["L", pa[0], pa[1], pb[0], pb[1]])
    prof_q2.append(["L", -pa[0], pa[1], -pb[0], pb[1]])

# ---------------- six-sided blind recess ----------------
rc = [[flange_recess_root_x, flange_recess_root_inner_y], [flange_recess_upper_inner_x, flange_recess_upper_edge_y], [flange_recess_mid_x, flange_recess_upper_edge_y], [flange_recess_apex_x, flange_recess_apex_y], [flange_recess_outer_x, flange_recess_outer_y], [flange_recess_root_x, flange_recess_root_outer_y]]
recess_loop = []
for i in range(6):
    pa = rc[i]
    pb = rc[(i + 1) % 6]
    recess_loop.append(["L", pa[0], pa[1], pb[0], pb[1]])

# ---------------- oblique mounting face frame ----------------
dxf = support_profile_upper_apex_x - cross_section_length
dyf = cross_section_width - support_profile_outer_diagonal_y
Lf = math.hypot(dxf, dyf)
uy = V(dxf / Lf, dyf / Lf, 0)
un = V(dyf / Lf, -dxf / Lf, 0)
ux = V(0, 0, -1)
fm = V((support_profile_upper_apex_x + cross_section_length) * 0.5, (cross_section_width + support_profile_outer_diagonal_y) * 0.5, 0)
mat = FreeCAD.Matrix()
mat.A11 = ux.x; mat.A12 = uy.x; mat.A13 = un.x; mat.A14 = fm.x
mat.A21 = ux.y; mat.A22 = uy.y; mat.A23 = un.y; mat.A24 = fm.y
mat.A31 = ux.z; mat.A32 = uy.z; mat.A33 = un.z; mat.A34 = fm.z
face_pl = FreeCAD.Placement(mat)

# ---------------- three mounting bores ----------------
rb = mounting_hole_diameter * 0.5
sp = adjacent_hole_center_spacing
bore_loops = [[["C", 0.0, 0.0, rb, EX_BORE, "", ""]], [["C", -sp, 0.0, rb, EX_BORE, EX_SPACING, ""]], [["C", sp, 0.0, rb, EX_BORE, EX_SPACING, ""]]]

# ---------------- shaped opening system on the negative local x half ----------------
Rc = concave_profile_arc_radius
c1x = -adjacent_hole_center_spacing
c1y = 0.0
c2x = 0.0
c2y = secondary_concave_center_y
yu = outer_loop_upper_y
yl = outer_loop_lower_y
xo = outer_loop_outer_x
rl = mounting_lobe_arc_radius
olx = outer_lobe_center_x
ilx = inner_lobe_center_x
lcy = lobe_center_y

xu1 = c1x - math.sqrt(Rc * Rc - (yu - c1y) ** 2)
xl1 = c1x - math.sqrt(Rc * Rc - (yl - c1y) ** 2)
au1 = math.atan2(yu - c1y, xu1 - c1x)
al1 = math.atan2(yl - c1y, xl1 - c1x) + 2 * pi
dxl = xo - olx
dyl = math.sqrt(rl * rl - dxl * dxl)
alob = math.atan2(dyl, dxl)
outer_loop = [
    ["A", c1x, c1y, Rc, au1, al1, EX_CONCAVE],
    ["L", xl1, yl, xo, yl],
    ["L", xo, yl, xo, -lcy - dyl],
    ["A", olx, -lcy, rl, -alob, alob, EX_LOBE],
    ["L", xo, -lcy + dyl, xo, lcy - dyl],
    ["A", olx, lcy, rl, -alob, alob, EX_LOBE],
    ["L", xo, lcy + dyl, xo, yu],
    ["L", xo, yu, xu1, yu]]

dcx = c2x - c1x
dcy = c2y - c1y
dc = math.hypot(dcx, dcy)
hh = math.sqrt(Rc * Rc - (dc * 0.5) ** 2)
mx = (c1x + c2x) * 0.5
my = (c1y + c2y) * 0.5
px = -dcy / dc
py = dcx / dc
tux = mx + hh * px
tuy = my + hh * py
tlx = mx - hh * px
tly = my - hh * py
xtl = c1x + math.sqrt(Rc * Rc - (yu - c1y) ** 2)
xtr = c2x - math.sqrt(Rc * Rc - (yu - c2y) ** 2)
xbl = c1x + math.sqrt(Rc * Rc - (yl - c1y) ** 2)
xbr = c2x - math.sqrt(Rc * Rc - (yl - c2y) ** 2)
upper_tri = [
    ["A", c1x, c1y, Rc, math.atan2(tuy - c1y, tux - c1x), math.atan2(yu - c1y, xtl - c1x), EX_CONCAVE],
    ["L", xtl, yu, xtr, yu],
    ["A", c2x, c2y, Rc, math.atan2(yu - c2y, xtr - c2x), math.atan2(tuy - c2y, tux - c2x), EX_CONCAVE]]
lower_tri = [
    ["A", c1x, c1y, Rc, math.atan2(yl - c1y, xbl - c1x), math.atan2(tly - c1y, tlx - c1x), EX_CONCAVE],
    ["A", c2x, c2y, Rc, math.atan2(tly - c2y, tlx - c2x), math.atan2(yl - c2y, xbr - c2x), EX_CONCAVE],
    ["L", xbr, yl, xbl, yl]]
rpm = profile_mounting_hole_diameter * 0.5
opening_loops = [outer_loop, upper_tri, lower_tri, [["C", ilx, lcy, rpm, EX_PHOLE, EX_INNER_X, EX_LOBE_Y]], [["C", ilx, -lcy, rpm, EX_PHOLE, EX_INNER_X, EX_LOBE_Y]]]
rs = small_mounting_hole_diameter * 0.5
small_loops = [[["C", ilx, lcy, rs, EX_SMALL, EX_INNER_X, EX_LOBE_Y]], [["C", ilx, -lcy, rs, EX_SMALL, EX_INNER_X, EX_LOBE_Y]], [["C", olx, lcy, rs, EX_SMALL, EX_OUTER_X, EX_LOBE_Y]], [["C", olx, -lcy, rs, EX_SMALL, EX_OUTER_X, EX_LOBE_Y]]]

pl_mid = FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation())
pl_neg = FreeCAD.Placement(V(0, 0, -HT - bracket_plate_thickness), FreeCAD.Rotation())
pl_posin = FreeCAD.Placement(V(0, 0, HT - bracket_plate_thickness), FreeCAD.Rotation())
pl_end = FreeCAD.Placement(V(0, 0, HT), FreeCAD.Rotation())

steps = [
    ["SupportProfileSketch", pl_mid, [prof_q1], "PartDesign::Pad", "SupportBody", plate_thickness, "plate_thickness", "sym", ""],
    ["NegativeFlangeSketch", pl_neg, [prof_q1], "PartDesign::Pad", "NegativeEndFlange", bracket_plate_thickness, "bracket_plate_thickness", "", "-Parameters.plate_thickness * 0.5 - Parameters.bracket_plate_thickness"],
    ["PositiveFlangeSketch", pl_posin, [prof_q2], "PartDesign::Pad", "PositiveEndFlange", bracket_plate_thickness, "bracket_plate_thickness", "", "Parameters.plate_thickness * 0.5 - Parameters.bracket_plate_thickness"],
    ["FlangeRecessSketch", pl_end, [recess_loop], "PartDesign::Pocket", "FlangeBlindRecess", blind_recess_depth, "blind_recess_depth", "", "Parameters.plate_thickness * 0.5"],
    ["MountingBoreSketch", face_pl, bore_loops, "PartDesign::Pocket", "MountingBores", 0.0, "", "through", ""],
    ["ShapedOpeningSketch", face_pl, opening_loops, "PartDesign::Pocket", "ShapedOpenings", shaped_opening_depth, "shaped_opening_depth", "", ""],
    ["SmallBoreSketch", face_pl, small_loops, "PartDesign::Pocket", "SecondaryMountingBores", small_hole_depth, "small_hole_depth", "", ""]]

feat = {}
pol = None
for st in steps:
    sk = body.newObject("Sketcher::SketchObject", st[0])
    if xy is not None:
        sk.AttachmentSupport = [(xy, "")]
        sk.MapMode = "FlatFace"
        sk.AttachmentOffset = st[1]
        if st[8] != "":
            sk.setExpression("AttachmentOffset.Base.z", st[8])
    else:
        sk.MapMode = "Deactivated"
        sk.Placement = st[1]
    for lp in st[2]:
        ids = []
        for sg in lp:
            kind = sg[0]
            if kind == "L":
                g = Part.LineSegment(V(sg[1], sg[2], 0), V(sg[3], sg[4], 0))
            elif kind == "A":
                g = Part.ArcOfCircle(Part.Circle(V(sg[1], sg[2], 0), V(0, 0, 1), sg[3]), sg[4], sg[5])
            else:
                g = Part.Circle(V(sg[1], sg[2], 0), V(0, 0, 1), sg[3])
            gid = sk.addGeometry(g, False)
            ids.append(gid)
            if kind == "L":
                if abs(sg[2] - sg[4]) < 1e-9:
                    sk.addConstraint(Sketcher.Constraint("Horizontal", gid))
                elif abs(sg[1] - sg[3]) < 1e-9:
                    sk.addConstraint(Sketcher.Constraint("Vertical", gid))
            else:
                cid = sk.addConstraint(Sketcher.Constraint("Radius", gid, float(sg[3])))
                rex = sg[4]
                if kind == "A":
                    rex = sg[6]
                if rex != "":
                    sk.setExpression("Constraints[" + str(cid) + "]", rex)
                cx = sg[1]
                cy = sg[2]
                if abs(cx) < 1e-12 and abs(cy) < 1e-12:
                    sk.addConstraint(Sketcher.Constraint("Coincident", gid, 3, -1, 1))
                elif kind == "C":
                    if abs(cy) < 1e-12:
                        sk.addConstraint(Sketcher.Constraint("PointOnObject", gid, 3, -1))
                    else:
                        if cy > 0:
                            cid = sk.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, gid, 3, float(cy)))
                        else:
                            cid = sk.addConstraint(Sketcher.Constraint("DistanceY", gid, 3, -1, 1, float(-cy)))
                        if sg[6] != "":
                            sk.setExpression("Constraints[" + str(cid) + "]", sg[6])
                    if abs(cx) < 1e-12:
                        sk.addConstraint(Sketcher.Constraint("PointOnObject", gid, 3, -2))
                    else:
                        if cx > 0:
                            cid = sk.addConstraint(Sketcher.Constraint("DistanceX", -1, 1, gid, 3, float(cx)))
                        else:
                            cid = sk.addConstraint(Sketcher.Constraint("DistanceX", gid, 3, -1, 1, float(-cx)))
                        if sg[5] != "":
                            sk.setExpression("Constraints[" + str(cid) + "]", sg[5])
        n = len(ids)
        if n > 1:
            for k in range(n):
                ga = ids[k]
                gb = ids[(k + 1) % n]
                found = False
                for va in [2, 1]:
                    for vb in [1, 2]:
                        if (not found) and (sk.getPoint(ga, va) - sk.getPoint(gb, vb)).Length < 1e-5:
                            sk.addConstraint(Sketcher.Constraint("Coincident", ga, va, gb, vb))
                            found = True
                if not found:
                    print("GAP", st[0], k)
    ftr = body.newObject(st[3], st[4])
    ftr.Profile = sk
    mode = st[7]
    if mode == "through":
        tl = ftr.getEnumerationsOfProperty("Type") or []
        if "ThroughAll" in tl:
            ftr.Type = "ThroughAll"
        else:
            ftr.Length = 1000.0
    else:
        ftr.Length = st[5]
        if st[6] != "":
            ftr.setExpression("Length", "Parameters." + st[6])
    if mode == "sym":
        plist = ftr.PropertiesList
        symset = False
        if "SideType" in plist:
            for opt in (ftr.getEnumerationsOfProperty("SideType") or []):
                if "ymmetric" in opt:
                    ftr.SideType = opt
                    symset = True
        if (not symset) and ("Midplane" in plist):
            ftr.Midplane = True
            symset = True
        if not symset:
            sk.AttachmentOffset = FreeCAD.Placement(V(0, 0, -HT), FreeCAD.Rotation())
            sk.Placement = FreeCAD.Placement(V(0, 0, -HT), FreeCAD.Rotation())
        print("SYM", symset)
    feat[st[4]] = ftr
    if st[4] == "FlangeBlindRecess":
        # opposed flange-and-recess assembly about the body axis
        pol = body.newObject("PartDesign::PolarPattern", "OpposedFlangePattern")
        pol.Originals = [feat["PositiveEndFlange"], feat["FlangeBlindRecess"]]
        pol.Axis = (zax, [""])
        pol.Angle = 360.0
        pol.Occurrences = opposed_flange_count
        pol.setExpression("Occurrences", "Parameters.opposed_flange_count")
        body.Tip = pol
        doc.recompute()
        print("POLAR", pol.State, round(pol.Shape.Volume, 1), len(pol.Shape.Solids))

# opening system recurs on the opposite axial half
mir = body.newObject("PartDesign::Mirrored", "MirroredOpeningSystem")
mir.Originals = [feat["ShapedOpenings"], feat["SecondaryMountingBores"]]
mir.MirrorPlane = (xy, [""])
body.Tip = mir
doc.recompute()

for ob in body.Group:
    vol = -1.0
    bf = "-"
    if str(ob.TypeId).startswith("PartDesign"):
        vol = round(ob.Shape.Volume, 1)
        if ob.BaseFeature is not None:
            bf = ob.BaseFeature.Name
    print("OBJ", ob.Name, ob.TypeId, ob.State, vol, bf, len(ob.ExpressionEngine))
shp = body.Shape
print("VALID", shp.isValid(), "SOLIDS", len(shp.Solids), "VOLUME", round(shp.Volume, 1), "FACES", len(shp.Faces))
print("BBOX", shp.BoundBox)
print("TIP", body.Tip.Name)
doc.saveAs("/app/answer.FCStd")
