import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector

# Key parameters in mm (task statement)
connector_plate_width = 3.5
connector_plate_length = 6.0
connector_plate_thickness = 2.0
connector_stem_width = 0.5
connector_stem_length = 2.5
connector_stem_thickness = 5.0
connector_stem_center_offset_across_plate = 1.3
mounting_slot_center_depth_below_plate = 3.2
mounting_slot_end_arc_radius = 0.5

# Frame: plate length along X, plate width along Y, plate underside on the XY plane (z = 0),
# plate thickness grows toward +Z and the stem projects toward -Z.
# The stem is centred on the plate length; its centre sits at +offset across the width (Y).

doc = FreeCAD.newDocument("TConnector")

sheet = doc.addObject("Spreadsheet::Sheet", "Params")
sheet.Label = "Parameters"
param_rows = [
    ["connector_plate_width", connector_plate_width],
    ["connector_plate_length", connector_plate_length],
    ["connector_plate_thickness", connector_plate_thickness],
    ["connector_stem_width", connector_stem_width],
    ["connector_stem_length", connector_stem_length],
    ["connector_stem_thickness", connector_stem_thickness],
    ["connector_stem_center_offset_across_plate", connector_stem_center_offset_across_plate],
    ["mounting_slot_center_depth_below_plate", mounting_slot_center_depth_below_plate],
    ["mounting_slot_end_arc_radius", mounting_slot_end_arc_radius],
]
row = 1
for pr in param_rows:
    cell = "B" + str(row)
    sheet.set("A" + str(row), pr[0])
    sheet.set(cell, str(pr[1]))
    sheet.setAlias(cell, pr[0])
    row = row + 1
doc.recompute()

body = doc.addObject("PartDesign::Body", "Body")
body.Label = "TConnector"

xy_plane = None
xz_plane = None
for feat in body.Origin.OriginFeatures:
    if feat.Name.startswith("XY_Plane"):
        xy_plane = feat
    if feat.Name.startswith("XZ_Plane"):
        xz_plane = feat
xz_normal = xz_plane.Placement.Rotation.multVec(V(0, 0, 1))
print("ORIGIN", xy_plane.Name, xz_plane.Name, xz_normal)

# 1. Cross plate: centred rectangle on the XY plane, padded up by the plate thickness
hl = connector_plate_length * 0.5
hw = connector_plate_width * 0.5
sk_plate = body.newObject("Sketcher::SketchObject", "CrossPlateSketch")
sk_plate.AttachmentSupport = [(xy_plane, "")]
sk_plate.MapMode = "FlatFace"
sk_plate.addGeometry([
    Part.LineSegment(V(-hl, -hw, 0), V(hl, -hw, 0)),
    Part.LineSegment(V(hl, -hw, 0), V(hl, hw, 0)),
    Part.LineSegment(V(hl, hw, 0), V(-hl, hw, 0)),
    Part.LineSegment(V(-hl, hw, 0), V(-hl, -hw, 0)),
], False)
sk_plate.addConstraint([
    Sketcher.Constraint("Coincident", 0, 2, 1, 1),
    Sketcher.Constraint("Coincident", 1, 2, 2, 1),
    Sketcher.Constraint("Coincident", 2, 2, 3, 1),
    Sketcher.Constraint("Coincident", 3, 2, 0, 1),
    Sketcher.Constraint("Horizontal", 0),
    Sketcher.Constraint("Horizontal", 2),
    Sketcher.Constraint("Vertical", 1),
    Sketcher.Constraint("Vertical", 3),
    Sketcher.Constraint("Symmetric", 0, 1, 1, 2, -1, 1),
])
ci = sk_plate.addConstraint(Sketcher.Constraint("DistanceX", 0, 1, 0, 2, connector_plate_length))
sk_plate.renameConstraint(ci, "PlateLength")
ci = sk_plate.addConstraint(Sketcher.Constraint("DistanceY", 1, 1, 1, 2, connector_plate_width))
sk_plate.renameConstraint(ci, "PlateWidth")
sk_plate.setExpression("Constraints.PlateLength", "Params.connector_plate_length")
sk_plate.setExpression("Constraints.PlateWidth", "Params.connector_plate_width")

pad_plate = body.newObject("PartDesign::Pad", "CrossPlate")
pad_plate.Profile = sk_plate
pad_plate.Length = connector_plate_thickness
pad_plate.setExpression("Length", "Params.connector_plate_thickness")

# 2. Stem: rectangle on the plate underside plane, padded downward (reversed)
sl = connector_stem_length * 0.5
sw = connector_stem_width * 0.5
oy = connector_stem_center_offset_across_plate
sk_stem = body.newObject("Sketcher::SketchObject", "StemSketch")
sk_stem.AttachmentSupport = [(xy_plane, "")]
sk_stem.MapMode = "FlatFace"
sk_stem.addGeometry([
    Part.LineSegment(V(-sl, oy - sw, 0), V(sl, oy - sw, 0)),
    Part.LineSegment(V(sl, oy - sw, 0), V(sl, oy + sw, 0)),
    Part.LineSegment(V(sl, oy + sw, 0), V(-sl, oy + sw, 0)),
    Part.LineSegment(V(-sl, oy + sw, 0), V(-sl, oy - sw, 0)),
], False)
sk_stem.addGeometry(Part.Point(V(0, oy, 0)), True)
sk_stem.addConstraint([
    Sketcher.Constraint("Coincident", 0, 2, 1, 1),
    Sketcher.Constraint("Coincident", 1, 2, 2, 1),
    Sketcher.Constraint("Coincident", 2, 2, 3, 1),
    Sketcher.Constraint("Coincident", 3, 2, 0, 1),
    Sketcher.Constraint("Horizontal", 0),
    Sketcher.Constraint("Horizontal", 2),
    Sketcher.Constraint("Vertical", 1),
    Sketcher.Constraint("Vertical", 3),
    Sketcher.Constraint("Symmetric", 0, 1, 1, 2, 4, 1),
    Sketcher.Constraint("PointOnObject", 4, 1, -2),
])
ci = sk_stem.addConstraint(Sketcher.Constraint("DistanceX", 0, 1, 0, 2, connector_stem_length))
sk_stem.renameConstraint(ci, "StemLength")
ci = sk_stem.addConstraint(Sketcher.Constraint("DistanceY", 1, 1, 1, 2, connector_stem_width))
sk_stem.renameConstraint(ci, "StemWidth")
ci = sk_stem.addConstraint(Sketcher.Constraint("DistanceY", -1, 1, 4, 1, oy))
sk_stem.renameConstraint(ci, "StemCenterOffsetAcrossPlate")
sk_stem.setExpression("Constraints.StemLength", "Params.connector_stem_length")
sk_stem.setExpression("Constraints.StemWidth", "Params.connector_stem_width")
sk_stem.setExpression("Constraints.StemCenterOffsetAcrossPlate", "Params.connector_stem_center_offset_across_plate")

pad_stem = body.newObject("PartDesign::Pad", "Stem")
pad_stem.Profile = sk_stem
pad_stem.Length = connector_stem_thickness
pad_stem.Reversed = True
pad_stem.setExpression("Length", "Params.connector_stem_thickness")

# 3. Obround mounting slot on the XZ plane, long axis vertical, cut through the stem along Y
r = mounting_slot_end_arc_radius
sep = 2.0 * r
d = mounting_slot_center_depth_below_plate
z_up = -d + 0.5 * sep
z_dn = -d - 0.5 * sep
sk_slot = body.newObject("Sketcher::SketchObject", "MountingSlotSketch")
sk_slot.AttachmentSupport = [(xz_plane, "")]
sk_slot.MapMode = "FlatFace"
sk_slot.addGeometry([
    Part.ArcOfCircle(Part.Circle(V(0, z_up, 0), V(0, 0, 1), r), 0.0, math.pi),
    Part.ArcOfCircle(Part.Circle(V(0, z_dn, 0), V(0, 0, 1), r), math.pi, 2.0 * math.pi),
    Part.LineSegment(V(r, z_dn, 0), V(r, z_up, 0)),
    Part.LineSegment(V(-r, z_up, 0), V(-r, z_dn, 0)),
], False)
sk_slot.addGeometry(Part.Point(V(0, -d, 0)), True)
sk_slot.addConstraint([
    Sketcher.Constraint("Tangent", 0, 1, 2, 2),
    Sketcher.Constraint("Tangent", 0, 2, 3, 1),
    Sketcher.Constraint("Tangent", 1, 1, 3, 2),
    Sketcher.Constraint("Tangent", 1, 2, 2, 1),
    Sketcher.Constraint("Equal", 0, 1),
    Sketcher.Constraint("Vertical", 2),
    Sketcher.Constraint("Symmetric", 0, 3, 1, 3, 4, 1),
    Sketcher.Constraint("PointOnObject", 4, 1, -2),
])
ci = sk_slot.addConstraint(Sketcher.Constraint("Radius", 0, r))
sk_slot.renameConstraint(ci, "SlotEndArcRadius")
ci = sk_slot.addConstraint(Sketcher.Constraint("DistanceY", 1, 3, 0, 3, sep))
sk_slot.renameConstraint(ci, "SlotEndCenterSpacing")
ci = sk_slot.addConstraint(Sketcher.Constraint("DistanceY", 4, 1, -1, 1, d))
sk_slot.renameConstraint(ci, "SlotCenterDepthBelowPlate")
sk_slot.setExpression("Constraints.SlotEndArcRadius", "Params.mounting_slot_end_arc_radius")
sk_slot.setExpression("Constraints.SlotEndCenterSpacing", "Params.mounting_slot_end_arc_radius * 2")
sk_slot.setExpression("Constraints.SlotCenterDepthBelowPlate", "Params.mounting_slot_center_depth_below_plate")

pocket = body.newObject("PartDesign::Pocket", "MountingSlot")
pocket.Profile = sk_slot
pocket.Type = "ThroughAll"
# pocket cuts opposite to the sketch normal by default; the stem lies on the +Y side
pocket.Reversed = xz_normal.y > 0

for o in [sk_plate, pad_plate, sk_stem, pad_stem, sk_slot]:
    o.Visibility = False

rc = doc.recompute()
print("RECOMPUTED", rc)
print("SOLVE", sk_plate.solve(), sk_stem.solve(), sk_slot.solve())
print("TIP", body.Tip.Name, "pocket reversed", pocket.Reversed)
for o in doc.Objects:
    print("OBJ", o.Name, o.State)

shp = body.Shape
print("RESULT valid", shp.isValid(), "solids", len(shp.Solids))
expected = (connector_plate_width * connector_plate_length * connector_plate_thickness
            + connector_stem_width * connector_stem_length * connector_stem_thickness
            - connector_stem_width * (sep * 2.0 * r + math.pi * r * r))
print("RESULT volume", shp.Volume, "expected", expected)
bb = shp.BoundBox
print("RESULT bbox", bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)
print("RESULT slot centre empty", not shp.isInside(V(0, oy, -d), 1e-7, True))
print("RESULT stem beside slot solid", shp.isInside(V(0.9, oy, -d), 1e-7, True))
print("RESULT stem above slot solid", shp.isInside(V(0, oy, -2.0), 1e-7, True))
print("RESULT stem below slot solid", shp.isInside(V(0, oy, -4.6), 1e-7, True))
doc.saveAs("/app/answer.FCStd")
print("SAVED")
