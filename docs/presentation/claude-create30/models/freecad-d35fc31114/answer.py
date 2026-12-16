import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
doc = FreeCAD.newDocument("PivotMountingBracket")

# public task parameters in mm and deg
channel_length = 55.1
opposite_channel_end_longitudinal_station = -23.1
channel_clear_width = 42.0
channel_flange_depth = 10.0
channel_web_thickness = 6.0
channel_flange_thickness = 4.0
channel_sidewall_taper_angle = 45.0
jaw_plate_thickness = 8.9
jaw_arm_outer_edge_length = 40.0
jaw_arm_inner_edge_length = 34.0
small_hole_diameter = 3.2
jaw_open_end_hole_center_distance_from_inner_tip = 8.75
cross_pivot_hole_diameter = 4.2
cross_pivot_hole_pattern_radius = 12.0
jaw_throat_hole_center_distance_from_inner_tip = 25.25

# frame: X across width (symmetric), Y longitudinal, Z depth from outer web face (Z = 0)
jaw_end_station = opposite_channel_end_longitudinal_station + channel_length
jaw_inner_station = jaw_end_station - jaw_plate_thickness
jaw_mid_station = jaw_end_station - 0.5 * jaw_plate_thickness
half_clear = 0.5 * channel_clear_width
half_outer = half_clear + channel_flange_thickness
taper_run = (channel_flange_depth - channel_web_thickness) * math.tan(math.radians(channel_sidewall_taper_angle))
half_throat = half_clear - taper_run
inner_tip_z = channel_flange_depth + jaw_arm_inner_edge_length
outer_top_z = jaw_arm_outer_edge_length
open_hole_z = inner_tip_z - jaw_open_end_hole_center_distance_from_inner_tip
throat_hole_z = inner_tip_z - jaw_throat_hole_center_distance_from_inner_tip

sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
param_table = [
    ["channel_length", channel_length, "mm"],
    ["opposite_channel_end_longitudinal_station", opposite_channel_end_longitudinal_station, "mm"],
    ["channel_clear_width", channel_clear_width, "mm"],
    ["channel_flange_depth", channel_flange_depth, "mm"],
    ["channel_web_thickness", channel_web_thickness, "mm"],
    ["channel_flange_thickness", channel_flange_thickness, "mm"],
    ["channel_sidewall_taper_angle", channel_sidewall_taper_angle, "deg"],
    ["jaw_plate_thickness", jaw_plate_thickness, "mm"],
    ["jaw_arm_outer_edge_length", jaw_arm_outer_edge_length, "mm"],
    ["jaw_arm_inner_edge_length", jaw_arm_inner_edge_length, "mm"],
    ["small_hole_diameter", small_hole_diameter, "mm"],
    ["jaw_open_end_hole_center_distance_from_inner_tip", jaw_open_end_hole_center_distance_from_inner_tip, "mm"],
    ["cross_pivot_hole_diameter", cross_pivot_hole_diameter, "mm"],
    ["cross_pivot_hole_pattern_radius", cross_pivot_hole_pattern_radius, "mm"],
    ["jaw_throat_hole_center_distance_from_inner_tip", jaw_throat_hole_center_distance_from_inner_tip, "mm"],
]
row = 1
for entry in param_table:
    cell = "B" + str(row)
    sheet.set("A" + str(row), entry[0])
    sheet.set(cell, "=" + str(entry[1]) + entry[2])
    sheet.setAlias(cell, entry[0])
    row = row + 1
doc.recompute()
P = "Parameters."

body = doc.addObject("PartDesign::Body", "BracketBody")
rot_long = FreeCAD.Rotation(V(0, 1, 1), 180)
rot_side = FreeCAD.Rotation(V(1, 1, 1), 120)
bindings = []

# 1 channel cross-section padded along +Y
sk_ch = body.newObject("Sketcher::SketchObject", "ChannelProfileSketch")
sk_ch.MapMode = "Deactivated"
sk_ch.Placement = FreeCAD.Placement(V(0, opposite_channel_end_longitudinal_station, 0), rot_long)
ch_pts = [
    [-half_outer, 0.0],
    [half_outer, 0.0],
    [half_outer, channel_flange_depth],
    [half_clear, channel_flange_depth],
    [half_throat, channel_web_thickness],
    [-half_throat, channel_web_thickness],
    [-half_clear, channel_flange_depth],
    [-half_outer, channel_flange_depth],
]
n_ch = len(ch_pts)
for i in range(n_ch):
    pa = ch_pts[i]
    pb = ch_pts[(i + 1) % n_ch]
    sk_ch.addGeometry(Part.LineSegment(V(pa[0], pa[1], 0), V(pb[0], pb[1], 0)), False)
for i in range(n_ch):
    sk_ch.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % n_ch, 1))
sk_ch.addConstraint(Sketcher.Constraint("Symmetric", 0, 1, 0, 2, -2))
sk_ch.addConstraint(Sketcher.Constraint("Symmetric", 2, 1, 7, 1, -2))
sk_ch.addConstraint(Sketcher.Constraint("Symmetric", 3, 1, 6, 1, -2))
sk_ch.addConstraint(Sketcher.Constraint("Symmetric", 4, 1, 4, 2, -2))
sk_ch.addConstraint(Sketcher.Constraint("Vertical", 1))
sk_ch.addConstraint(Sketcher.Constraint("Horizontal", 2))
sk_ch.addConstraint(Sketcher.Constraint("PointOnObject", 0, 1, -1))
ch_named = [
    ["ChannelClearWidth", Sketcher.Constraint("DistanceX", 6, 1, 3, 1, channel_clear_width), P + "channel_clear_width"],
    ["ChannelFlangeThickness", Sketcher.Constraint("DistanceX", 3, 1, 2, 1, channel_flange_thickness), P + "channel_flange_thickness"],
    ["ChannelFlangeDepth", Sketcher.Constraint("DistanceY", 1, 1, 1, 2, channel_flange_depth), P + "channel_flange_depth"],
    ["ChannelWebThickness", Sketcher.Constraint("DistanceY", 0, 2, 4, 1, channel_web_thickness), P + "channel_web_thickness"],
    ["ChannelSidewallTaperAngle", Sketcher.Constraint("Angle", 1, 5, math.radians(channel_sidewall_taper_angle)), P + "channel_sidewall_taper_angle"],
]
for item in ch_named:
    cidx = sk_ch.addConstraint(item[1])
    sk_ch.renameConstraint(cidx, item[0])
    bindings.append([sk_ch, item[0], item[2]])
pad_ch = body.newObject("PartDesign::Pad", "ChannelPad")
pad_ch.Profile = sk_ch
pad_ch.Length = channel_length

# 2 transverse C-shaped jaw plate at the flush end
sk_jaw = body.newObject("Sketcher::SketchObject", "JawPlateSketch")
sk_jaw.MapMode = "Deactivated"
sk_jaw.Placement = FreeCAD.Placement(V(0, jaw_inner_station, 0), rot_long)
jaw_pts = [
    [-half_outer, 0.0],
    [half_outer, 0.0],
    [half_outer, outer_top_z],
    [half_clear, inner_tip_z],
    [half_clear, channel_flange_depth],
    [half_throat, channel_web_thickness],
    [-half_throat, channel_web_thickness],
    [-half_clear, channel_flange_depth],
    [-half_clear, inner_tip_z],
    [-half_outer, outer_top_z],
]
n_jaw = len(jaw_pts)
for i in range(n_jaw):
    pa = jaw_pts[i]
    pb = jaw_pts[(i + 1) % n_jaw]
    sk_jaw.addGeometry(Part.LineSegment(V(pa[0], pa[1], 0), V(pb[0], pb[1], 0)), False)
for i in range(n_jaw):
    sk_jaw.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % n_jaw, 1))
sk_jaw.addConstraint(Sketcher.Constraint("Symmetric", 0, 1, 0, 2, -2))
sk_jaw.addConstraint(Sketcher.Constraint("Symmetric", 2, 1, 9, 1, -2))
sk_jaw.addConstraint(Sketcher.Constraint("Symmetric", 3, 1, 8, 1, -2))
sk_jaw.addConstraint(Sketcher.Constraint("Symmetric", 4, 1, 7, 1, -2))
sk_jaw.addConstraint(Sketcher.Constraint("Symmetric", 5, 1, 5, 2, -2))
sk_jaw.addConstraint(Sketcher.Constraint("PointOnObject", 0, 1, -1))
sk_jaw.addConstraint(Sketcher.Constraint("Vertical", 1))
sk_jaw.addConstraint(Sketcher.Constraint("Vertical", 3))
jaw_named = [
    ["JawClearWidth", Sketcher.Constraint("DistanceX", 7, 1, 4, 1, channel_clear_width), P + "channel_clear_width"],
    ["JawArmThickness", Sketcher.Constraint("DistanceX", 4, 1, 1, 1, channel_flange_thickness), P + "channel_flange_thickness"],
    ["JawArmOuterEdgeLength", Sketcher.Constraint("DistanceY", 1, 1, 1, 2, jaw_arm_outer_edge_length), P + "jaw_arm_outer_edge_length"],
    ["JawArmInnerEdgeLength", Sketcher.Constraint("DistanceY", 4, 1, 3, 1, jaw_arm_inner_edge_length), P + "jaw_arm_inner_edge_length"],
    ["JawShoulderHeight", Sketcher.Constraint("DistanceY", 1, 1, 4, 1, channel_flange_depth), P + "channel_flange_depth"],
    ["JawThroatHeight", Sketcher.Constraint("DistanceY", 1, 1, 5, 1, channel_web_thickness), P + "channel_web_thickness"],
    ["JawThroatTaperAngle", Sketcher.Constraint("Angle", 4, 3, math.radians(channel_sidewall_taper_angle)), P + "channel_sidewall_taper_angle"],
]
for item in jaw_named:
    cidx = sk_jaw.addConstraint(item[1])
    sk_jaw.renameConstraint(cidx, item[0])
    bindings.append([sk_jaw, item[0], item[2]])
pad_jaw = body.newObject("PartDesign::Pad", "JawPlatePad")
pad_jaw.Profile = sk_jaw
pad_jaw.Length = jaw_plate_thickness
if "Refine" in pad_jaw.PropertiesList:
    pad_jaw.Refine = True

# 3 jaw arm cross holes along X
sk_ah = body.newObject("Sketcher::SketchObject", "JawArmHoleSketch")
sk_ah.MapMode = "Deactivated"
sk_ah.Placement = FreeCAD.Placement(V(half_outer, 0, 0), rot_side)
ga = sk_ah.addGeometry(Part.Circle(V(jaw_mid_station, open_hole_z, 0), V(0, 0, 1), 0.5 * small_hole_diameter), False)
gb = sk_ah.addGeometry(Part.Circle(V(jaw_mid_station, throat_hole_z, 0), V(0, 0, 1), 0.5 * small_hole_diameter), False)
sk_ah.addConstraint(Sketcher.Constraint("Equal", ga, gb))
expr_mid = P + "opposite_channel_end_longitudinal_station + " + P + "channel_length - " + P + "jaw_plate_thickness * 0.5"
expr_tip = P + "channel_flange_depth + " + P + "jaw_arm_inner_edge_length"
ah_named = [
    ["ArmHoleDiameter", Sketcher.Constraint("Diameter", ga, small_hole_diameter), P + "small_hole_diameter"],
    ["OpenEndHoleStation", Sketcher.Constraint("DistanceX", -1, 1, ga, 3, jaw_mid_station), expr_mid],
    ["ThroatHoleStation", Sketcher.Constraint("DistanceX", -1, 1, gb, 3, jaw_mid_station), expr_mid],
    ["OpenEndHoleHeight", Sketcher.Constraint("DistanceY", -1, 1, ga, 3, open_hole_z), expr_tip + " - " + P + "jaw_open_end_hole_center_distance_from_inner_tip"],
    ["ThroatHoleHeight", Sketcher.Constraint("DistanceY", -1, 1, gb, 3, throat_hole_z), expr_tip + " - " + P + "jaw_throat_hole_center_distance_from_inner_tip"],
]
for item in ah_named:
    cidx = sk_ah.addConstraint(item[1])
    sk_ah.renameConstraint(cidx, item[0])
    bindings.append([sk_ah, item[0], item[2]])
pk_ah = body.newObject("PartDesign::Pocket", "JawArmHoles")
pk_ah.Profile = sk_ah
pk_ah.Type = "ThroughAll"

# 4 five-hole pivot pattern through the web
sk_ph = body.newObject("Sketcher::SketchObject", "PivotHoleSketch")
sk_ph.MapMode = "Deactivated"
sk_ph.Placement = FreeCAD.Placement(V(0, 0, channel_web_thickness), FreeCAD.Rotation())
g_ring = sk_ph.addGeometry(Part.Circle(V(0, 0, 0), V(0, 0, 1), cross_pivot_hole_pattern_radius), True)
g_pin = sk_ph.addGeometry(Part.Circle(V(0, 0, 0), V(0, 0, 1), 0.5 * small_hole_diameter), False)
rr = cross_pivot_hole_pattern_radius
cross_centers = [[rr, 0.0], [-rr, 0.0], [0.0, rr], [0.0, -rr]]
cross_ids = []
for cc in cross_centers:
    cross_ids.append(sk_ph.addGeometry(Part.Circle(V(cc[0], cc[1], 0), V(0, 0, 1), 0.5 * cross_pivot_hole_diameter), False))
sk_ph.addConstraint(Sketcher.Constraint("Coincident", g_ring, 3, -1, 1))
sk_ph.addConstraint(Sketcher.Constraint("Coincident", g_pin, 3, -1, 1))
for k in range(4):
    gid = cross_ids[k]
    sk_ph.addConstraint(Sketcher.Constraint("PointOnObject", gid, 3, g_ring))
    if k < 2:
        sk_ph.addConstraint(Sketcher.Constraint("PointOnObject", gid, 3, -1))
    else:
        sk_ph.addConstraint(Sketcher.Constraint("PointOnObject", gid, 3, -2))
    if k > 0:
        sk_ph.addConstraint(Sketcher.Constraint("Equal", cross_ids[0], gid))
ph_named = [
    ["PivotPatternRadius", Sketcher.Constraint("Radius", g_ring, cross_pivot_hole_pattern_radius), P + "cross_pivot_hole_pattern_radius"],
    ["PinHoleDiameter", Sketcher.Constraint("Diameter", g_pin, small_hole_diameter), P + "small_hole_diameter"],
    ["CrossHoleDiameter", Sketcher.Constraint("Diameter", cross_ids[0], cross_pivot_hole_diameter), P + "cross_pivot_hole_diameter"],
]
for item in ph_named:
    cidx = sk_ph.addConstraint(item[1])
    sk_ph.renameConstraint(cidx, item[0])
    bindings.append([sk_ph, item[0], item[2]])
pk_ph = body.newObject("PartDesign::Pocket", "PivotHoles")
pk_ph.Profile = sk_ph
pk_ph.Type = "ThroughAll"

# expressions from the spreadsheet
pad_ch.setExpression("Length", P + "channel_length")
pad_jaw.setExpression("Length", P + "jaw_plate_thickness")
sk_ch.setExpression("Placement.Base.y", P + "opposite_channel_end_longitudinal_station")
sk_jaw.setExpression("Placement.Base.y", P + "opposite_channel_end_longitudinal_station + " + P + "channel_length - " + P + "jaw_plate_thickness")
sk_ah.setExpression("Placement.Base.x", P + "channel_clear_width * 0.5 + " + P + "channel_flange_thickness")
sk_ph.setExpression("Placement.Base.z", P + "channel_web_thickness")
for bd in bindings:
    bd[0].setExpression("Constraints." + bd[1], bd[2])

doc.recompute()

# direction self-checks
shp = pad_ch.Shape
if shp.isNull() or abs(shp.BoundBox.YMax - jaw_end_station) > 0.01:
    pad_ch.Reversed = True
    doc.recompute()
probe = V(half_clear + 0.5 * channel_flange_thickness, jaw_mid_station, 0.5 * (channel_flange_depth + outer_top_z))
shp = pad_jaw.Shape
if shp.isNull() or (not shp.isInside(probe, 0.001, True)):
    pad_jaw.Reversed = True
    doc.recompute()
vol_before = 0.0
if not pad_jaw.Shape.isNull():
    vol_before = pad_jaw.Shape.Volume
shp = pk_ah.Shape
if shp.isNull() or (vol_before - shp.Volume) < 1.0:
    pk_ah.Reversed = True
    doc.recompute()
vol_before = 0.0
if not pk_ah.Shape.isNull():
    vol_before = pk_ah.Shape.Volume
shp = pk_ph.Shape
if shp.isNull() or (vol_before - shp.Volume) < 1.0:
    pk_ph.Reversed = True
    doc.recompute()

# diagnostics
print("REVERSED", pad_ch.Reversed, pad_jaw.Reversed, pk_ah.Reversed, pk_ph.Reversed)
for o in doc.Objects:
    print("OBJ", o.Name, o.TypeId, "valid" if o.isValid() else "INVALID")
for sk in [sk_ch, sk_jaw, sk_ah, sk_ph]:
    fc = "na"
    if "FullyConstrained" in sk.PropertiesList:
        fc = str(sk.FullyConstrained)
    print("SKETCH", sk.Name, "solve", sk.solve(), "ncons", len(sk.Constraints), "full", fc)
area_channel = 2.0 * half_outer * channel_flange_depth - (half_clear + half_throat) * (channel_flange_depth - channel_web_thickness)
area_arm = 0.5 * ((outer_top_z - channel_flange_depth) + (inner_tip_z - channel_flange_depth)) * channel_flange_thickness
web_holes = math.pi * (0.25 * small_hole_diameter ** 2 + cross_pivot_hole_diameter ** 2) * channel_web_thickness
arm_holes = math.pi * small_hole_diameter ** 2 * channel_flange_thickness
expected_volume = area_channel * channel_length + 2.0 * area_arm * jaw_plate_thickness - web_holes - arm_holes
print("EXPECTED_VOLUME", round(expected_volume, 3))
final = body.Shape
if final.isNull():
    print("FINAL SHAPE NULL")
else:
    bb = final.BoundBox
    print("FINAL_VOLUME", round(final.Volume, 3), "SOLIDS", len(final.Solids), "FACES", len(final.Faces), "VALID", final.isValid())
    print("FINAL_BBOX", round(bb.XMin, 3), round(bb.XMax, 3), round(bb.YMin, 3), round(bb.YMax, 3), round(bb.ZMin, 3), round(bb.ZMax, 3))

doc.recompute()
doc.saveAs("/app/answer.FCStd")
print("SAVED")
