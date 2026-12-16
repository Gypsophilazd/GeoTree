import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector

# Key parameters in mm
L_total = 19.05   # set_screw_cross_section_length (overall axial length)
R_large = 2.79    # set_screw_cross_section_width (radius of larger section)
L_large = 9.65    # large_diameter_section_length (from slotted end)
R_tip = 1.78      # rounded_tip_arc_radius (small section radius and tip arc)
W_slot = 1.27     # screwdriver_slot_length (slot width on flat end)
D_slot = 0.76     # screwdriver_slot_recess_depth (axial slot depth)

doc = FreeCAD.newDocument('SetScrew')

# Parameter spreadsheet driving the features through expressions
sheet = doc.addObject('Spreadsheet::Sheet', 'Params')
param_rows = [
    ['set_screw_cross_section_length', L_total],
    ['set_screw_cross_section_width', R_large],
    ['large_diameter_section_length', L_large],
    ['rounded_tip_arc_radius', R_tip],
    ['screwdriver_slot_length', W_slot],
    ['screwdriver_slot_recess_depth', D_slot],
]
row = 1
for pr in param_rows:
    sheet.set('A' + str(row), pr[0])
    sheet.set('B' + str(row), str(pr[1]))
    sheet.setAlias('B' + str(row), pr[0])
    row = row + 1
doc.recompute()

body = doc.addObject('PartDesign::Body', 'Body')
doc.recompute()

# Locate the body origin planes
xy_plane = None
xz_plane = None
for o in doc.Objects:
    role = ''
    if 'Role' in o.PropertiesList:
        role = str(o.Role)
    nm = str(o.Name)
    if xy_plane is None and (role == 'XY_Plane' or nm.startswith('XY_Plane')):
        xy_plane = o
    if xz_plane is None and (role == 'XZ_Plane' or nm.startswith('XZ_Plane')):
        xz_plane = o
if xy_plane is not None:
    print('XY plane object:', xy_plane.Name)
if xz_plane is not None:
    print('XZ plane object:', xz_plane.Name)

# Half cross-section of the screw: sketch X is radial, sketch Y is the screw axis
prof = body.newObject('Sketcher::SketchObject', 'ScrewProfileSketch')
if xz_plane is not None:
    if 'AttachmentSupport' in prof.PropertiesList:
        prof.AttachmentSupport = (xz_plane, [''])
    else:
        prof.Support = (xz_plane, [''])
    prof.MapMode = 'FlatFace'
else:
    prof.MapMode = 'Deactivated'
    prof.Placement = FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation(V(1, 0, 0), 90))

p0 = V(0, 0, 0)
p1 = V(R_large, 0, 0)
p2 = V(R_large, L_large, 0)
p3 = V(R_tip, L_large, 0)
p4 = V(R_tip, L_total - R_tip, 0)
p5 = V(0, L_total, 0)
tip_center = V(0, L_total - R_tip, 0)

geo = []
geo.append(Part.LineSegment(p0, p1))   # 0 slotted flat end
geo.append(Part.LineSegment(p1, p2))   # 1 large cylinder side
geo.append(Part.LineSegment(p2, p3))   # 2 shoulder step
geo.append(Part.LineSegment(p3, p4))   # 3 small cylinder side
geo.append(Part.ArcOfCircle(Part.Circle(tip_center, V(0, 0, 1), R_tip), 0.0, math.pi * 0.5))  # 4 quarter-round tip
geo.append(Part.LineSegment(p5, p0))   # 5 axis line
prof.addGeometry(geo, False)

cons = []
cons.append(Sketcher.Constraint('Coincident', 0, 1, -1, 1))
cons.append(Sketcher.Constraint('Coincident', 0, 2, 1, 1))
cons.append(Sketcher.Constraint('Coincident', 1, 2, 2, 1))
cons.append(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
cons.append(Sketcher.Constraint('Tangent', 3, 2, 4, 1))
cons.append(Sketcher.Constraint('Coincident', 4, 2, 5, 1))
cons.append(Sketcher.Constraint('Coincident', 5, 2, 0, 1))
cons.append(Sketcher.Constraint('Horizontal', 0))
cons.append(Sketcher.Constraint('Vertical', 1))
cons.append(Sketcher.Constraint('Horizontal', 2))
cons.append(Sketcher.Constraint('Vertical', 3))
cons.append(Sketcher.Constraint('Vertical', 5))
cons.append(Sketcher.Constraint('PointOnObject', 4, 3, -2))
prof.addConstraint(cons)

ci = prof.addConstraint(Sketcher.Constraint('DistanceX', 0, 1, 0, 2, R_large))
prof.renameConstraint(ci, 'large_radius')
ci = prof.addConstraint(Sketcher.Constraint('DistanceY', 1, 1, 1, 2, L_large))
prof.renameConstraint(ci, 'large_section_length')
ci = prof.addConstraint(Sketcher.Constraint('DistanceY', 0, 1, 4, 2, L_total))
prof.renameConstraint(ci, 'total_length')
ci = prof.addConstraint(Sketcher.Constraint('Radius', 4, R_tip))
prof.renameConstraint(ci, 'tip_radius')

prof.setExpression('Constraints.large_radius', 'Params.set_screw_cross_section_width')
prof.setExpression('Constraints.large_section_length', 'Params.large_diameter_section_length')
prof.setExpression('Constraints.total_length', 'Params.set_screw_cross_section_length')
prof.setExpression('Constraints.tip_radius', 'Params.rounded_tip_arc_radius')

rev = body.newObject('PartDesign::Revolution', 'ScrewRevolution')
rev.Profile = prof
rev.ReferenceAxis = (prof, ['V_Axis'])
rev.Angle = 360.0
doc.recompute()

# Make sure the screw runs from the slotted end at z = 0 toward +Z
if xz_plane is not None and (not rev.Shape.isNull()):
    if rev.Shape.BoundBox.ZMax < 1.0:
        prof.AttachmentOffset = FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation(V(1, 0, 0), 180))
        doc.recompute()

rev_vol = 0.0
if not rev.Shape.isNull():
    rev_vol = rev.Shape.Volume
    rb = rev.Shape.BoundBox
    print('Revolution volume', rev_vol, 'Z range', rb.ZMin, rb.ZMax)

# Screwdriver slot sketch on the flat slotted end (XY plane at z = 0)
slot_sk = body.newObject('Sketcher::SketchObject', 'SlotSketch')
if xy_plane is not None:
    if 'AttachmentSupport' in slot_sk.PropertiesList:
        slot_sk.AttachmentSupport = (xy_plane, [''])
    else:
        slot_sk.Support = (xy_plane, [''])
    slot_sk.MapMode = 'FlatFace'
else:
    slot_sk.MapMode = 'Deactivated'
    slot_sk.Placement = FreeCAD.Placement()

hw = W_slot * 0.5
hh = R_large + 1.0
qa = V(-hw, -hh, 0)
qb = V(hw, -hh, 0)
qc = V(hw, hh, 0)
qd = V(-hw, hh, 0)
slot_sk.addGeometry([Part.LineSegment(qa, qb), Part.LineSegment(qb, qc), Part.LineSegment(qc, qd), Part.LineSegment(qd, qa)], False)
sc = []
sc.append(Sketcher.Constraint('Coincident', 0, 2, 1, 1))
sc.append(Sketcher.Constraint('Coincident', 1, 2, 2, 1))
sc.append(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
sc.append(Sketcher.Constraint('Coincident', 3, 2, 0, 1))
sc.append(Sketcher.Constraint('Horizontal', 0))
sc.append(Sketcher.Constraint('Horizontal', 2))
sc.append(Sketcher.Constraint('Vertical', 1))
sc.append(Sketcher.Constraint('Vertical', 3))
sc.append(Sketcher.Constraint('Symmetric', 0, 1, 1, 2, -1, 1))
slot_sk.addConstraint(sc)
ci = slot_sk.addConstraint(Sketcher.Constraint('DistanceX', 0, 1, 0, 2, W_slot))
slot_sk.renameConstraint(ci, 'slot_width')
ci = slot_sk.addConstraint(Sketcher.Constraint('DistanceY', 1, 1, 1, 2, 2.0 * hh))
slot_sk.renameConstraint(ci, 'slot_span')
slot_sk.setExpression('Constraints.slot_width', 'Params.screwdriver_slot_length')
slot_sk.setExpression('Constraints.slot_span', '2 * Params.set_screw_cross_section_width + 2')

slot = body.newObject('PartDesign::Pocket', 'ScrewdriverSlot')
slot.Profile = slot_sk
slot.Length = D_slot
slot.setExpression('Length', 'Params.screwdriver_slot_recess_depth')
screw_up = True
if not rev.Shape.isNull():
    if rev.Shape.BoundBox.ZMax < 1.0:
        screw_up = False
slot.Reversed = screw_up
doc.recompute()

cut_ok = False
if not slot.Shape.isNull():
    if slot.Shape.Volume < rev_vol - 1.0 and slot.Shape.Volume > 1.0:
        cut_ok = True
if not cut_ok:
    print('Slot pocket direction flipped')
    slot.Reversed = not slot.Reversed
    doc.recompute()

if body.Tip is None or body.Tip.Name != slot.Name:
    body.Tip = slot
    doc.recompute()

doc.saveAs('/app/answer.FCStd')

for o in doc.Objects:
    print(o.Name, o.State)
for sko in [prof, slot_sk]:
    if 'FullyConstrained' in sko.PropertiesList:
        print(sko.Name, 'fully constrained', sko.FullyConstrained)
shp = body.Shape
if not shp.isNull():
    bb = shp.BoundBox
    print('valid', shp.isValid(), 'solids', len(shp.Solids), 'volume', shp.Volume)
    print('bbox', bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)
else:
    print('Body shape is null')
print('Expected unslotted volume', math.pi * R_large ** 2 * L_large + math.pi * R_tip ** 2 * (L_total - L_large - R_tip) + 2.0 * math.pi * R_tip ** 3 / 3.0)
