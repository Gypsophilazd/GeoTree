import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
Pl = FreeCAD.Placement
Rot = FreeCAD.Rotation

doc = FreeCAD.newDocument("ClevisJointConnector")
body = doc.addObject("PartDesign::Body", "Body")

# ---------------- parameters ----------------
connector_body_length = 75.0
connector_body_width = 45.0
connector_body_thickness = 12.0

clevis_end_outer_diameter = 45.0
pin_hole_diameter = 25.0
clevis_slot_width_gap = 5.0
clevis_arc_center_x_offset = 37.5
clevis_body_depth = 50.0
clevis_body_depth_offset = -20.0
pin_hole_depth = 34.5
pin_hole_center_offset_x = 37.5

clevis_fork_outer_arc_radius = 17.5
clevis_fork_inner_arc_radius = 7.5
clevis_fork_prong_straight_length = 15.0
clevis_fork_prong_thickness = 8.0

clevis_slot_arc_radius = 7.5
clevis_slot_straight_length = 15.0
clevis_slot_profile_width = 15.0
clevis_slot_depth = 34.5

clevis_pin_hole_diameter = 15.0
clevis_end_arc_radius = 20.0
clevis_arm_length = 46.7196386
clevis_arm_width = 40.0
clevis_arm_depth = 45.0
clevis_arm_profile_start_x = 52.9513389
clevis_arm_end_center_x = clevis_arm_profile_start_x + clevis_arm_length
clevis_arm_end_center_z_offset = 9.0

slot_depth = 73.6
relief_slots = [
    ["CentralReliefSlot", 74.88, 5.21, -2.71],
    ["UpperReliefSlot", 72.25, 6.96, 16.3556146],
    ["LowerReliefSlot", 73.8, 10.06, -26.4156146],
]

hx = connector_body_length * 0.5
hy = connector_body_width * 0.5
z_top = connector_body_thickness * 0.5
z_bot = -connector_body_thickness * 0.5
NZ = V(0, 0, 1)

# ---------------- central connector body ----------------
sk = body.newObject("Sketcher::SketchObject", "ConnectorBodySketch")
sk.MapMode = "Deactivated"
sk.Placement = Pl(V(0, 0, z_bot), Rot())
pts = [V(-hx, -hy, 0), V(hx, -hy, 0), V(hx, hy, 0), V(-hx, hy, 0)]
for i in range(4):
    sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]), False)
for i in range(4):
    sk.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % 4, 1))
pad_body = body.newObject("PartDesign::Pad", "ConnectorBody")
pad_body.Profile = sk
pad_body.Length = connector_body_thickness

# ---------------- large split-ring clevis (+X end) ----------------
Ro = clevis_end_outer_diameter * 0.5
Ri = pin_hole_diameter * 0.5
hg = clevis_slot_width_gap * 0.5
thO = math.asin(hg / Ro)
thI = math.asin(hg / Ri)
cc = V(clevis_arc_center_x_offset, 0, 0)
skR = body.newObject("Sketcher::SketchObject", "ClevisRingSketch")
skR.MapMode = "Deactivated"
skR.Placement = Pl(V(0, 0, z_top + clevis_body_depth_offset), Rot())
g0 = skR.addGeometry(Part.ArcOfCircle(Part.Circle(cc, NZ, Ro), thO, 2 * math.pi - thO), False)
g1 = skR.addGeometry(Part.ArcOfCircle(Part.Circle(cc, NZ, Ri), thI, 2 * math.pi - thI), False)
pOs = V(cc.x + Ro * math.cos(thO), Ro * math.sin(thO), 0)
pOe = V(cc.x + Ro * math.cos(thO), -Ro * math.sin(thO), 0)
pIs = V(cc.x + Ri * math.cos(thI), Ri * math.sin(thI), 0)
pIe = V(cc.x + Ri * math.cos(thI), -Ri * math.sin(thI), 0)
g2 = skR.addGeometry(Part.LineSegment(pOs, pIs), False)
g3 = skR.addGeometry(Part.LineSegment(pOe, pIe), False)
skR.addConstraint(Sketcher.Constraint("Coincident", g0, 1, g2, 1))
skR.addConstraint(Sketcher.Constraint("Coincident", g2, 2, g1, 1))
skR.addConstraint(Sketcher.Constraint("Coincident", g0, 2, g3, 1))
skR.addConstraint(Sketcher.Constraint("Coincident", g3, 2, g1, 2))
pad_ring = body.newObject("PartDesign::Pad", "ClevisRing")
pad_ring.Profile = skR
pad_ring.Length = clevis_body_depth

# pin hole through the body material inside the ring bore
skP = body.newObject("Sketcher::SketchObject", "PinHoleSketch")
skP.MapMode = "Deactivated"
skP.Placement = Pl(V(0, 0, z_top), Rot())
skP.addGeometry(Part.Circle(V(pin_hole_center_offset_x, 0, 0), NZ, pin_hole_diameter * 0.5), False)
pk_pin = body.newObject("PartDesign::Pocket", "PinHole")
pk_pin.Profile = skP
pk_pin.Length = pin_hole_depth

# ---------------- small fork (-X end) ----------------
xe = -hx
fc = V(xe + clevis_fork_prong_straight_length, 0, 0)
fRo = clevis_fork_outer_arc_radius
fRi = clevis_fork_inner_arc_radius
skF = body.newObject("Sketcher::SketchObject", "ForkSketch")
skF.MapMode = "Deactivated"
skF.Placement = Pl(V(0, 0, z_top), Rot())
a0 = skF.addGeometry(Part.ArcOfCircle(Part.Circle(fc, NZ, fRo), -math.pi * 0.5, math.pi * 0.5), False)
a1 = skF.addGeometry(Part.ArcOfCircle(Part.Circle(fc, NZ, fRi), -math.pi * 0.5, math.pi * 0.5), False)
l0 = skF.addGeometry(Part.LineSegment(V(fc.x, fRo, 0), V(xe, fRo, 0)), False)
l1 = skF.addGeometry(Part.LineSegment(V(xe, fRo, 0), V(xe, fRi, 0)), False)
l2 = skF.addGeometry(Part.LineSegment(V(xe, fRi, 0), V(fc.x, fRi, 0)), False)
l3 = skF.addGeometry(Part.LineSegment(V(fc.x, -fRi, 0), V(xe, -fRi, 0)), False)
l4 = skF.addGeometry(Part.LineSegment(V(xe, -fRi, 0), V(xe, -fRo, 0)), False)
l5 = skF.addGeometry(Part.LineSegment(V(xe, -fRo, 0), V(fc.x, -fRo, 0)), False)
skF.addConstraint(Sketcher.Constraint("Coincident", a0, 2, l0, 1))
skF.addConstraint(Sketcher.Constraint("Coincident", l0, 2, l1, 1))
skF.addConstraint(Sketcher.Constraint("Coincident", l1, 2, l2, 1))
skF.addConstraint(Sketcher.Constraint("Coincident", l2, 2, a1, 2))
skF.addConstraint(Sketcher.Constraint("Coincident", a1, 1, l3, 1))
skF.addConstraint(Sketcher.Constraint("Coincident", l3, 2, l4, 1))
skF.addConstraint(Sketcher.Constraint("Coincident", l4, 2, l5, 1))
skF.addConstraint(Sketcher.Constraint("Coincident", l5, 2, a0, 1))
pad_fork = body.newObject("PartDesign::Pad", "ClevisFork")
pad_fork.Profile = skF
pad_fork.Length = clevis_fork_prong_thickness

# U-shaped opening cut from the top of the fork downward
sR = clevis_slot_arc_radius
sx = fc.x - clevis_slot_straight_length
skU = body.newObject("Sketcher::SketchObject", "ForkSlotSketch")
skU.MapMode = "Deactivated"
skU.Placement = Pl(V(0, 0, z_top + clevis_fork_prong_thickness), Rot())
u0 = skU.addGeometry(Part.ArcOfCircle(Part.Circle(fc, NZ, sR), -math.pi * 0.5, math.pi * 0.5), False)
u1 = skU.addGeometry(Part.LineSegment(V(fc.x, sR, 0), V(sx, sR, 0)), False)
u2 = skU.addGeometry(Part.LineSegment(V(sx, sR, 0), V(sx, -sR, 0)), False)
u3 = skU.addGeometry(Part.LineSegment(V(sx, -sR, 0), V(fc.x, -sR, 0)), False)
skU.addConstraint(Sketcher.Constraint("Coincident", u0, 2, u1, 1))
skU.addConstraint(Sketcher.Constraint("Coincident", u1, 2, u2, 1))
skU.addConstraint(Sketcher.Constraint("Coincident", u2, 2, u3, 1))
skU.addConstraint(Sketcher.Constraint("Coincident", u3, 2, u0, 1))
pk_fork = body.newObject("PartDesign::Pocket", "ForkSlot")
pk_fork.Profile = skU
pk_fork.Length = clevis_slot_depth

# ---------------- long rounded side arm (XZ profile, extruded along Y) ----------------
x0 = clevis_arm_profile_start_x
xc = clevis_arm_end_center_x
zc = clevis_arm_end_center_z_offset
hw = clevis_arm_width * 0.5
skA = body.newObject("Sketcher::SketchObject", "ClevisArmSketch")
skA.MapMode = "Deactivated"
skA.Placement = Pl(V(0, hy, 0), Rot(V(1, 0, 0), 90))
b0 = skA.addGeometry(Part.LineSegment(V(x0, zc - hw, 0), V(xc, zc - hw, 0)), False)
b1 = skA.addGeometry(Part.ArcOfCircle(Part.Circle(V(xc, zc, 0), NZ, clevis_end_arc_radius), -math.pi * 0.5, math.pi * 0.5), False)
b2 = skA.addGeometry(Part.LineSegment(V(xc, zc + hw, 0), V(x0, zc + hw, 0)), False)
b3 = skA.addGeometry(Part.LineSegment(V(x0, zc + hw, 0), V(x0, zc - hw, 0)), False)
b4 = skA.addGeometry(Part.Circle(V(xc, zc, 0), NZ, clevis_pin_hole_diameter * 0.5), False)
skA.addConstraint(Sketcher.Constraint("Coincident", b0, 2, b1, 1))
skA.addConstraint(Sketcher.Constraint("Coincident", b1, 2, b2, 1))
skA.addConstraint(Sketcher.Constraint("Coincident", b2, 2, b3, 1))
skA.addConstraint(Sketcher.Constraint("Coincident", b3, 2, b0, 1))
pad_arm = body.newObject("PartDesign::Pad", "ClevisArm")
pad_arm.Profile = skA
pad_arm.Length = clevis_arm_depth

# ---------------- relief slots in the arm ----------------
z_arm_top = zc + hw
for rs in relief_slots:
    nm = rs[0]
    sl = rs[1]
    sw = rs[2]
    y0 = rs[3]
    skS = body.newObject("Sketcher::SketchObject", nm + "Sketch")
    skS.MapMode = "Deactivated"
    skS.Placement = Pl(V(0, 0, z_arm_top), Rot())
    rp = [V(x0, y0, 0), V(x0 + sl, y0, 0), V(x0 + sl, y0 + sw, 0), V(x0, y0 + sw, 0)]
    for i in range(4):
        skS.addGeometry(Part.LineSegment(rp[i], rp[(i + 1) % 4]), False)
    for i in range(4):
        skS.addConstraint(Sketcher.Constraint("Coincident", i, 2, (i + 1) % 4, 1))
    pk = body.newObject("PartDesign::Pocket", nm)
    pk.Profile = skS
    pk.Length = slot_depth

doc.recompute()

for o in body.Group:
    print(o.Name, o.State)
shp = body.Shape
print("valid", shp.isValid(), "solids", len(shp.Solids), "volume", shp.Volume)
bb = shp.BoundBox
print("bbox", bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)

doc.saveAs("/app/answer.FCStd")
