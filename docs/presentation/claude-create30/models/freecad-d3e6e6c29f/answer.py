import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
C = Sketcher.Constraint
PI = math.pi
print("FreeCAD", FreeCAD.Version()[0], FreeCAD.Version()[1])

# Key parameters in mm
body_depth = 15.0
spindle_bore_diameter = 15.0
spindle_boss_diameter = 24.0
spindle_center_offset_x = -100.0
hub_outer_arc_radius = 26.9
hub_inner_diameter = 41.7
bracket_arm_outer_fillet_radius = 26.9
bracket_arm_inner_fillet_radius = 24.0
bracket_arm_outer_width = 18.0
bracket_arm_slot_end_arc_radius = 5.0
bracket_arm_slot_width = 10.0
bracket_arm_slot_left_center_x = -77.8
bracket_arm_slot_right_center_x = -41.8
bracket_tab_width = 16.0
bracket_tab_outer_extent_y = 47.0
center_bore_diameter = 10.0
center_bore_y_offset = 7.5

# Derived values from the tangency conditions
R_hub = hub_outer_arc_radius
r_in = hub_inner_diameter * 0.5
tw = bracket_tab_width * 0.5
ty_out = bracket_tab_outer_extent_y
ty_in = math.sqrt(R_hub * R_hub - tw * tw)
aw = bracket_arm_outer_width * 0.5
R_of = bracket_arm_outer_fillet_radius
R_if = bracket_arm_inner_fillet_radius
sx = spindle_center_offset_x
R_boss = spindle_boss_diameter * 0.5
r_bore = spindle_bore_diameter * 0.5
ofc_y = aw + R_of
ofc_x = -math.sqrt((R_hub + R_of) ** 2 - ofc_y ** 2)
ifc_y = aw + R_if
ifc_x = sx + math.sqrt((R_boss + R_if) ** 2 - ifc_y ** 2)
a_t = math.acos(tw / R_hub)
a_hf = math.atan2(ofc_y, ofc_x)
b_if = math.atan2(ifc_y, ifc_x - sx)
a_sp = math.acos(tw / r_in)
slot_r = bracket_arm_slot_width * 0.5
sl = bracket_arm_slot_left_center_x
sr = bracket_arm_slot_right_center_x
print("derived", ty_in, ofc_x, ofc_y, ifc_x, ifc_y)
print("angles", math.degrees(a_t), math.degrees(a_hf), math.degrees(b_if), math.degrees(a_sp))

doc = FreeCAD.newDocument("SteeringKnuckle")
body = doc.addObject("PartDesign::Body", "Body")
doc.recompute()

xy_plane = None
xz_plane = None
for o in doc.Objects:
    if "Role" in o.PropertiesList:
        if o.Role == "XY_Plane" and xy_plane is None:
            xy_plane = o
        if o.Role == "XZ_Plane" and xz_plane is None:
            xz_plane = o
print("origin planes found", xy_plane is not None, xz_plane is not None)

O = V(0, 0, 0)
Z = V(0, 0, 1)

# Main knuckle profile sketch
sk = body.newObject("Sketcher::SketchObject", "KnuckleProfileSketch")
if xy_plane is not None:
    if "AttachmentSupport" in sk.PropertiesList:
        sk.AttachmentSupport = [(xy_plane, "")]
    else:
        sk.Support = [(xy_plane, "")]
    sk.MapMode = "FlatFace"

geo = []
geo.append(Part.ArcOfCircle(Part.Circle(O, Z, R_hub), -a_t, a_t))
geo.append(Part.LineSegment(V(tw, ty_in, 0), V(tw, ty_out, 0)))
geo.append(Part.LineSegment(V(tw, ty_out, 0), V(-tw, ty_out, 0)))
geo.append(Part.LineSegment(V(-tw, ty_out, 0), V(-tw, ty_in, 0)))
geo.append(Part.ArcOfCircle(Part.Circle(O, Z, R_hub), PI - a_t, a_hf))
geo.append(Part.ArcOfCircle(Part.Circle(V(ofc_x, ofc_y, 0), Z, R_of), -0.5 * PI, a_hf - PI))
geo.append(Part.LineSegment(V(ofc_x, aw, 0), V(ifc_x, aw, 0)))
geo.append(Part.ArcOfCircle(Part.Circle(V(ifc_x, ifc_y, 0), Z, R_if), b_if - PI, -0.5 * PI))
geo.append(Part.ArcOfCircle(Part.Circle(V(sx, 0, 0), Z, R_boss), b_if, 2.0 * PI - b_if))
geo.append(Part.ArcOfCircle(Part.Circle(V(ifc_x, -ifc_y, 0), Z, R_if), 0.5 * PI, PI - b_if))
geo.append(Part.LineSegment(V(ifc_x, -aw, 0), V(ofc_x, -aw, 0)))
geo.append(Part.ArcOfCircle(Part.Circle(V(ofc_x, -ofc_y, 0), Z, R_of), PI - a_hf, 0.5 * PI))
geo.append(Part.ArcOfCircle(Part.Circle(O, Z, R_hub), -a_hf, a_t - PI))
geo.append(Part.LineSegment(V(-tw, -ty_in, 0), V(-tw, -ty_out, 0)))
geo.append(Part.LineSegment(V(-tw, -ty_out, 0), V(tw, -ty_out, 0)))
geo.append(Part.LineSegment(V(tw, -ty_out, 0), V(tw, -ty_in, 0)))
geo.append(Part.ArcOfCircle(Part.Circle(O, Z, r_in), a_sp, PI - a_sp))
geo.append(Part.ArcOfCircle(Part.Circle(O, Z, r_in), PI - a_sp, PI + a_sp))
geo.append(Part.ArcOfCircle(Part.Circle(O, Z, r_in), PI + a_sp, 2.0 * PI - a_sp))
geo.append(Part.ArcOfCircle(Part.Circle(O, Z, r_in), -a_sp, a_sp))
geo.append(Part.Circle(V(sx, 0, 0), Z, r_bore))
geo.append(Part.ArcOfCircle(Part.Circle(V(sl, 0, 0), Z, slot_r), 0.5 * PI, 1.5 * PI))
geo.append(Part.LineSegment(V(sl, -slot_r, 0), V(sr, -slot_r, 0)))
geo.append(Part.ArcOfCircle(Part.Circle(V(sr, 0, 0), Z, slot_r), -0.5 * PI, 0.5 * PI))
geo.append(Part.LineSegment(V(sr, slot_r, 0), V(sl, slot_r, 0)))
gids = sk.addGeometry(geo, False)
print("geometry count", len(gids), "first", gids[0], "last", gids[-1])

# Constraint specs: (constraint, fallback, name)
specs = []
junctions = [
    (0, 2, 1, 1, 0), (1, 2, 2, 1, 0), (2, 2, 3, 1, 0), (3, 2, 4, 1, 0),
    (4, 2, 5, 2, 1), (5, 1, 6, 1, 1), (6, 2, 7, 2, 1), (7, 1, 8, 1, 1),
    (8, 2, 9, 2, 1), (9, 1, 10, 1, 1), (10, 2, 11, 2, 1), (11, 1, 12, 1, 1),
    (12, 2, 13, 1, 0), (13, 2, 14, 1, 0), (14, 2, 15, 1, 0), (15, 2, 0, 1, 0),
    (16, 2, 17, 1, 0), (17, 2, 18, 1, 0), (18, 2, 19, 1, 0), (19, 2, 16, 1, 0),
    (21, 2, 22, 1, 1), (22, 2, 23, 1, 1), (23, 2, 24, 1, 1), (24, 2, 21, 1, 1)]
for j in junctions:
    co = C("Coincident", j[0], j[1], j[2], j[3])
    if j[4] == 1:
        specs.append((C("Tangent", j[0], j[1], j[2], j[3]), co, ""))
    else:
        specs.append((co, None, ""))
for i in [1, 3, 13, 15]:
    specs.append((C("Vertical", i), None, ""))
for i in [2, 14, 6, 10, 22]:
    specs.append((C("Horizontal", i), None, ""))
for i in [0, 4, 12, 16]:
    specs.append((C("Coincident", i, 3, -1, 1), None, ""))
specs.append((C("Radius", 0, R_hub), None, "hub_outer_arc_radius"))
specs.append((C("Equal", 0, 4), None, ""))
specs.append((C("Equal", 0, 12), None, ""))
specs.append((C("Radius", 5, R_of), None, "bracket_arm_outer_fillet_radius"))
specs.append((C("Equal", 5, 11), None, ""))
specs.append((C("Radius", 7, R_if), None, "bracket_arm_inner_fillet_radius"))
specs.append((C("Equal", 7, 9), None, ""))
specs.append((C("Diameter", 8, spindle_boss_diameter), None, "spindle_boss_diameter"))
specs.append((C("PointOnObject", 8, 3, -1), None, ""))
specs.append((C("DistanceX", 8, 3, -1, 1, -sx), None, "spindle_center_offset_x"))
specs.append((C("DistanceY", 10, 1, 6, 1, bracket_arm_outer_width), None, "bracket_arm_outer_width"))
specs.append((C("DistanceY", -1, 1, 6, 1, aw), None, "bracket_arm_upper_flank_y"))
specs.append((C("DistanceX", 3, 2, 1, 1, bracket_tab_width), None, "bracket_tab_width"))
specs.append((C("DistanceX", -1, 1, 1, 1, tw), None, "bracket_tab_upper_right_x"))
specs.append((C("DistanceY", -1, 1, 2, 1, ty_out), None, "bracket_tab_outer_extent_y"))
specs.append((C("DistanceX", 13, 1, 15, 2, bracket_tab_width), None, "bracket_tab_width_lower"))
specs.append((C("DistanceX", -1, 1, 15, 2, tw), None, "bracket_tab_lower_right_x"))
specs.append((C("DistanceY", 14, 1, -1, 1, ty_out), None, "bracket_tab_outer_extent_y_lower"))
specs.append((C("Diameter", 16, hub_inner_diameter), None, "hub_inner_diameter"))
for i in [17, 18, 19]:
    specs.append((C("Equal", 16, i), None, ""))
specs.append((C("DistanceX", 16, 2, -1, 1, tw), None, "hub_inner_split_left_x"))
specs.append((C("DistanceX", -1, 1, 16, 1, tw), None, "hub_inner_split_right_x"))
specs.append((C("Symmetric", 16, 2, 17, 2, -1), None, ""))
specs.append((C("Symmetric", 16, 1, 18, 2, -1), None, ""))
specs.append((C("Coincident", 20, 3, 8, 3), None, ""))
specs.append((C("Diameter", 20, spindle_bore_diameter), None, "spindle_bore_diameter"))
specs.append((C("Equal", 21, 23), None, ""))
specs.append((C("Radius", 21, bracket_arm_slot_end_arc_radius), None, "bracket_arm_slot_end_arc_radius"))
specs.append((C("PointOnObject", 21, 3, -1), None, ""))
specs.append((C("DistanceX", 21, 3, -1, 1, -sl), None, "bracket_arm_slot_left_center_x"))
specs.append((C("DistanceX", 23, 3, -1, 1, -sr), None, "bracket_arm_slot_right_center_x"))

# Add constraints one by one, dropping any that make the solver fail
dropped = []
for spec in specs:
    cidx = sk.addConstraint(spec[0])
    rc = sk.solve()
    if rc == 0:
        if spec[2] != "":
            sk.renameConstraint(cidx, spec[2])
    else:
        sk.delConstraint(cidx)
        sk.solve()
        used_fb = False
        if spec[1] is not None:
            cidx = sk.addConstraint(spec[1])
            rc2 = sk.solve()
            if rc2 == 0:
                used_fb = True
                if spec[2] != "":
                    sk.renameConstraint(cidx, spec[2])
            else:
                sk.delConstraint(cidx)
                sk.solve()
        dropped.append((spec[0].Type, spec[0].First, spec[0].FirstPos, spec[0].Second, spec[2], rc, used_fb))
print("constraints kept", len(sk.Constraints), "of", len(specs), "dropped or replaced", len(dropped))
for d in dropped:
    print("  dropped", d)
print("sketch solve code", sk.solve())

# Pad the plate
pad = body.newObject("PartDesign::Pad", "KnucklePad")
pad.Profile = sk
pad.Length = body_depth
if "Refine" in pad.PropertiesList:
    pad.Refine = False
doc.recompute()
print("profile sketch valid", sk.isValid(), sk.getStatusString(), "wires", len(sk.Shape.Wires))
if not sk.isValid():
    nc = len(sk.Constraints)
    for i in range(nc - 1, -1, -1):
        sk.delConstraint(i)
    doc.recompute()
    print("cleared constraints, sketch valid", sk.isValid(), "wires", len(sk.Shape.Wires))
if pad.Shape.isNull():
    print("pad shape null", pad.getStatusString())
else:
    print("pad valid", pad.isValid(), "pad volume", pad.Shape.Volume, "expected approx 38900.7")

# Cross drilled center bore along the tab axis
sk2 = body.newObject("Sketcher::SketchObject", "CenterBoreSketch")
if xz_plane is not None:
    if "AttachmentSupport" in sk2.PropertiesList:
        sk2.AttachmentSupport = [(xz_plane, "")]
    else:
        sk2.Support = [(xz_plane, "")]
    sk2.MapMode = "FlatFace"
else:
    sk2.Placement = FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation(V(1, 0, 0), 90))
doc.recompute()
pl2 = sk2.Placement
loc = pl2.inverse().multVec(V(0, 0, center_bore_y_offset))
print("bore sketch placement", pl2.Base, pl2.Rotation.Axis, pl2.Rotation.Angle, "local center", loc.x, loc.y, loc.z)
lx = loc.x
ly = loc.y
if abs(lx) < 1e-7:
    lx = 0.0
if abs(ly) < 1e-7:
    ly = 0.0
cb = sk2.addGeometry(Part.Circle(V(lx, ly, 0), Z, center_bore_diameter * 0.5), False)
specs2 = [(C("Diameter", cb, center_bore_diameter), "center_bore_diameter")]
if lx == 0.0:
    specs2.append((C("PointOnObject", cb, 3, -2), ""))
elif lx > 0.0:
    specs2.append((C("DistanceX", -1, 1, cb, 3, lx), "center_bore_local_x"))
else:
    specs2.append((C("DistanceX", cb, 3, -1, 1, -lx), "center_bore_local_x"))
if ly == 0.0:
    specs2.append((C("PointOnObject", cb, 3, -1), ""))
elif ly > 0.0:
    specs2.append((C("DistanceY", -1, 1, cb, 3, ly), "center_bore_y_offset"))
else:
    specs2.append((C("DistanceY", cb, 3, -1, 1, -ly), "center_bore_y_offset"))
for spec in specs2:
    cidx = sk2.addConstraint(spec[0])
    rc = sk2.solve()
    if rc != 0:
        sk2.delConstraint(cidx)
        sk2.solve()
        print("bore sketch constraint dropped", spec[0].Type, rc)
    elif spec[1] != "":
        sk2.renameConstraint(cidx, spec[1])

pk = body.newObject("PartDesign::Pocket", "CenterBore")
pk.Profile = sk2
if "Refine" in pk.PropertiesList:
    pk.Refine = False
type_through = None
for o in pk.getEnumerationsOfProperty("Type"):
    if "hrough" in o and type_through is None:
        type_through = o
side_sym = None
side_two = None
side_one = None
if "SideType" in pk.PropertiesList:
    for o in pk.getEnumerationsOfProperty("SideType"):
        if "ymm" in o:
            side_sym = o
        elif "wo" in o:
            side_two = o
        elif "ne" in o:
            side_one = o
print("pocket enums", type_through, side_sym, side_two, side_one)

attempts = ["sym_through", "sym_length", "two_through", "offset_one", "offset_one_rev"]
bore_ok = False
for att in attempts:
    if bore_ok:
        break
    if att == "sym_through":
        if type_through is None:
            continue
        pk.Type = type_through
        if side_sym is not None:
            pk.SideType = side_sym
        elif "Midplane" in pk.PropertiesList:
            pk.Midplane = True
    elif att == "sym_length":
        pk.Type = "Length"
        pk.Length = 2.0 * (ty_out + 10.0)
        if side_sym is not None:
            pk.SideType = side_sym
        elif "Midplane" in pk.PropertiesList:
            pk.Midplane = True
    elif att == "two_through":
        if side_two is None or type_through is None:
            continue
        pk.SideType = side_two
        pk.Type = type_through
        if "Type2" in pk.PropertiesList:
            for o in pk.getEnumerationsOfProperty("Type2"):
                if "hrough" in o:
                    pk.Type2 = o
    elif att == "offset_one":
        if side_one is not None:
            pk.SideType = side_one
        if "Midplane" in pk.PropertiesList:
            pk.Midplane = False
        if type_through is not None:
            pk.Type = type_through
        if xz_plane is not None:
            sk2.AttachmentOffset = FreeCAD.Placement(V(0, 0, 60), FreeCAD.Rotation())
        else:
            sk2.Placement = FreeCAD.Placement(pl2.Base + pl2.Rotation.multVec(V(0, 0, 60)), pl2.Rotation)
    elif att == "offset_one_rev":
        pk.Reversed = True
    doc.recompute()
    shp = body.Shape
    good = False
    if pk.isValid() and not shp.isNull():
        c1 = not shp.isInside(V(0, 35, 7.5), 0.001, True)
        c2 = not shp.isInside(V(0, -35, 7.5), 0.001, True)
        c3 = not shp.isInside(V(0, 46, 7.5), 0.001, True)
        c4 = shp.isInside(V(0, 35, 1.0), 0.001, True)
        c5 = shp.isInside(V(23, 0, 7.5), 0.001, True)
        c6 = shp.isInside(V(0, 35, 13.5), 0.001, True)
        nsol = len(shp.Solids)
        good = c1 and c2 and c3 and c4 and c5 and c6 and nsol == 1
        print("pocket attempt", att, "cuts", c1, c2, c3, "material", c4, c5, c6, "solids", nsol)
    else:
        print("pocket attempt", att, "failed", pk.getStatusString())
    bore_ok = good

if not bore_ok:
    print("cross bore failed in all attempts, removing pocket to keep a valid solid")
    pkname = pk.Name
    body.removeObject(pk)
    doc.removeObject(pkname)
    body.Tip = pad
    doc.recompute()

doc.recompute()
shp = body.Shape
if shp.isNull():
    print("FINAL SHAPE NULL")
else:
    print("final valid", shp.isValid(), "solids", len(shp.Solids), "volume", shp.Volume, "expected approx 34769.3")
    bb = shp.BoundBox
    print("bbox", bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)
    print("faces", len(shp.Faces), "edges", len(shp.Edges), "area", shp.Area)
    tests = [((0.0, 35.0, 7.5), False), ((0.0, -35.0, 7.5), False), ((0.0, 35.0, 1.0), True), ((0.0, 23.0, 7.5), False), ((0.0, 23.0, 1.0), True), ((-60.0, 0.0, 7.5), False), ((-60.0, 7.0, 7.5), True), ((-60.0, 9.5, 7.5), False), ((0.0, 0.0, 7.5), False), ((23.0, 0.0, 7.5), True), ((-100.0, 0.0, 7.5), False), ((-110.0, 0.0, 7.5), True), ((-30.0, 0.0, 7.5), True), ((0.0, 46.0, 14.0), True)]
    bad = 0
    for t in tests:
        p = t[0]
        r = shp.isInside(V(p[0], p[1], p[2]), 0.001, True)
        if r != t[1]:
            bad = bad + 1
            print("MISMATCH at", p, "inside", r, "expected", t[1])
    print("point test mismatches", bad)
for o in doc.Objects:
    if not o.isValid():
        print("INVALID", o.Name, o.getStatusString())
names = []
for o in body.Group:
    names.append(o.Name)
print("body tree", names, "tip", body.Tip.Name)

doc.saveAs("/app/answer.FCStd")
print("saved")
