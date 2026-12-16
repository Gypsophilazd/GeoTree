import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
doc = FreeCAD.newDocument("CurvedSpokeWheel")
body = doc.addObject("PartDesign::Body", "Body")

# key parameters (mm, degrees)
rim_profile_fillet_radius = 10.0
rim_well_transition_arc_span = 53.18152443071139
hub_bore_diameter = 50.0
hub_outer_diameter = 90.0
hub_axial_width = 140.0
spoke_web_axial_width = 100.0
rim_axial_width = 160.0
rim_end_width = 2.99
rim_outer_diameter = 504.0
rim_inner_shoulder_radius = 220.0
rim_well_floor_diameter = 471.93
rim_well_floor_width = 109.99

curved_spoke_cutout_count = 8
curved_spoke_side_arc_radius = 143.28
curved_spoke_hub_arc_radius = 34.38
curved_spoke_rim_arc_radius = 210.0
opening_hub_arc_center_radius = 100.0
opening_side_arc_center_radius = 170.17
opening_side_arc_center_offset_angle = 37.229172353940534
opening_rim_arc_span = 10.933863699266055

lead_edge_arc_radius = 65.48
trail_edge_arc_radius = 87.46
spoke_end_arc_radius = 5.0
det_rim_arc_start = 12.272454253038745
det_rim_arc_span = 19.28518904899144
det_end_center = [162.32, 21.6948128]
det_lead_edge_center = [154.42, 47.2519169565992]
det_trail_edge_center = [151.85, -12.32880601664715]
det_tip_center_radius = 205.03
det_lead_tip_angle = 31.406630862972946
det_trail_tip_angle = 12.423466698621468

outer_arc_radius = 314.10
inner_arc_radius = 255.24
outer_arc_center = [199.28, 13.496204762634408]
inner_arc_center = [205.91, 27.27419351807198]
rim_trim_inner_radius = 60.75
rim_trim_outer_radius = 210.11
rim_trim_arc_top_radius = 209.05
left_trim_offset = -87.93
right_trim_offset = 53.29

number_of_mounting_holes = 6
bolt_circle_diameter = 105.0
mounting_hole_diameter = 10.2
counterbore_diameter = 13.5
counterbore_depth = 5.0

# derived base section values, X axial and Y radial
xc = -hub_axial_width * 0.5
rb = hub_bore_diameter * 0.5
rh = hub_outer_diameter * 0.5
xh0 = 0.0
xh1 = -hub_axial_width
wl = xc - spoke_web_axial_width * 0.5
wr = xc + spoke_web_axial_width * 0.5
rl = xc - rim_axial_width * 0.5
rr = xc + rim_axial_width * 0.5
ro = rim_outer_diameter * 0.5
rs = rim_inner_shoulder_radius
f = rim_profile_fillet_radius
rw = rim_well_floor_diameter * 0.5
fl = xc - rim_well_floor_width * 0.5
fr = xc + rim_well_floor_width * 0.5
el = rl + rim_end_width
er = rr - rim_end_width
st = f * math.sin(math.radians(rim_well_transition_arc_span))
ct = f * math.cos(math.radians(rim_well_transition_arc_span))

prof = [
    ["L", [xh0, rb], [xh1, rb]],
    ["L", [xh1, rb], [xh1, rh]],
    ["L", [xh1, rh], [wl, rh]],
    ["L", [wl, rh], [wl, rs - f]],
    ["A", [wl, rs - f], [wl - f, rs], [wl - f, rs - f], f],
    ["L", [wl - f, rs], [rl + f, rs]],
    ["A", [rl + f, rs], [rl, rs + f], [rl + f, rs + f], f],
    ["L", [rl, rs + f], [rl, ro]],
    ["L", [rl, ro], [el, ro]],
    ["A", [el, ro], [el + st, ro - f + ct], [el, ro - f], f],
    ["L", [el + st, ro - f + ct], [fl - st, rw + f - ct]],
    ["A", [fl - st, rw + f - ct], [fl, rw], [fl, rw + f], f],
    ["L", [fl, rw], [fr, rw]],
    ["A", [fr, rw], [fr + st, rw + f - ct], [fr, rw + f], f],
    ["L", [fr + st, rw + f - ct], [er - st, ro - f + ct]],
    ["A", [er - st, ro - f + ct], [er, ro], [er, ro - f], f],
    ["L", [er, ro], [rr, ro]],
    ["L", [rr, ro], [rr, rs + f]],
    ["A", [rr, rs + f], [rr - f, rs], [rr - f, rs + f], f],
    ["L", [rr - f, rs], [wr + f, rs]],
    ["A", [wr + f, rs], [wr, rs - f], [wr + f, rs - f], f],
    ["L", [wr, rs - f], [wr, rh]],
    ["L", [wr, rh], [xh0, rh]],
    ["L", [xh0, rh], [xh0, rb]],
]

# rim trim loops
oca = math.radians(outer_arc_center[1])
oc = [outer_arc_center[0] * math.cos(oca), outer_arc_center[0] * math.sin(oca)]
ica = math.radians(inner_arc_center[1])
ic = [inner_arc_center[0] * math.cos(ica), inner_arc_center[0] * math.sin(ica)]
ti = rim_trim_inner_radius
tt = rim_trim_arc_top_radius
tro = rim_trim_outer_radius
xob = oc[0] - math.sqrt(outer_arc_radius ** 2 - (ti - oc[1]) ** 2)
xot = oc[0] - math.sqrt(outer_arc_radius ** 2 - (tt - oc[1]) ** 2)
xib = ic[0] - math.sqrt(inner_arc_radius ** 2 - (ti - ic[1]) ** 2)
xit = ic[0] - math.sqrt(inner_arc_radius ** 2 - (tt - ic[1]) ** 2)
print("trim arc ends", xob, xot, xib, xit)
if abs(xob - wl) < 0.01:
    xob = wl
sl = xc + left_trim_offset
sr = xc + right_trim_offset
trimL = [
    ["L", [sl, ti], [xob, ti]],
    ["A", [xob, ti], [xot, tt], oc, outer_arc_radius],
    ["L", [xot, tt], [xot, tro]],
    ["L", [xot, tro], [sl, tro]],
    ["L", [sl, tro], [sl, ti]],
]
trimR = [
    ["L", [sr, ti], [xib, ti]],
    ["A", [xib, ti], [xit, tt], ic, inner_arc_radius],
    ["L", [xit, tt], [xit, tro]],
    ["L", [xit, tro], [sr, tro]],
    ["L", [sr, tro], [sr, ti]],
]

# origin planes
xy_plane = None
yz_plane = None
for of in body.Origin.OriginFeatures:
    tag = of.Name + " " + of.Label
    if "Role" in of.PropertiesList:
        tag = tag + " " + str(of.Role)
    if "XY_Plane" in tag:
        xy_plane = of
    if "YZ_Plane" in tag:
        yz_plane = of
if xy_plane is None:
    xy_plane = doc.getObject("XY_Plane")
if yz_plane is None:
    yz_plane = doc.getObject("YZ_Plane")

sk_specs = [["BaseSectionSketch", xy_plane, 0.0], ["LeftRimTrimSketch", xy_plane, 0.0],
            ["RightRimTrimSketch", xy_plane, 0.0], ["SpokeOpeningSketch", yz_plane, 0.0],
            ["MountingHoleSketch", yz_plane, 0.0], ["CounterboreSketch", yz_plane, wl]]
sks = {}
for spec in sk_specs:
    s = body.newObject("Sketcher::SketchObject", spec[0])
    if "AttachmentSupport" in s.PropertiesList:
        s.AttachmentSupport = (spec[1], [""])
    else:
        s.Support = (spec[1], [""])
    s.MapMode = "FlatFace"
    s.AttachmentOffset = FreeCAD.Placement(V(0, 0, spec[2]), FreeCAD.Rotation())
    sks[spec[0]] = s
doc.recompute()
skc = sks["CounterboreSketch"]
if abs(skc.Placement.Base.x - wl) > 1e-6:
    skc.AttachmentOffset = FreeCAD.Placement(V(0, 0, -wl), FreeCAD.Rotation())
    doc.recompute()
sko = sks["SpokeOpeningSketch"]
skh = sks["MountingHoleSketch"]
print("opening sketch placement", sko.Placement)
print("counterbore sketch placement", skc.Placement)

jobs = []
for pair in [[sks["BaseSectionSketch"], prof], [sks["LeftRimTrimSketch"], trimL], [sks["RightRimTrimSketch"], trimR]]:
    for sg in pair[1]:
        p1 = sg[1]
        p2 = sg[2]
        if sg[0] == "L":
            jobs.append([pair[0], "L", V(p1[0], p1[1], 0), V(p2[0], p2[1], 0)])
        else:
            c = sg[3]
            R = sg[4]
            ax = p1[0] - c[0]; ay = p1[1] - c[1]; la = math.hypot(ax, ay)
            bx = p2[0] - c[0]; by = p2[1] - c[1]; lb = math.hypot(bx, by)
            mx = ax / la + bx / lb; my = ay / la + by / lb; lm = math.hypot(mx, my)
            jobs.append([pair[0], "A", V(p1[0], p1[1], 0), V(c[0] + R * mx / lm, c[1] + R * my / lm, 0), V(p2[0], p2[1], 0)])

# opening geometry in local (u lateral toward positive offset, v radial along centerline)
Rh = curved_spoke_hub_arc_radius
Rs = curved_spoke_side_arc_radius
Rrim = curved_spoke_rim_arc_radius
Rt = spoke_end_arc_radius
ncut = curved_spoke_cutout_count
pol = {}
for spec in [["PL", det_tip_center_radius, det_lead_tip_angle],
             ["PT", det_tip_center_radius, det_trail_tip_angle],
             ["EL", det_lead_edge_center[0], det_lead_edge_center[1]],
             ["ET", det_trail_edge_center[0], det_trail_edge_center[1]],
             ["NE", det_end_center[0], det_end_center[1]],
             ["QT", Rrim, det_rim_arc_start],
             ["QL", Rrim, det_rim_arc_start + det_rim_arc_span],
             ["SP", opening_side_arc_center_radius, opening_side_arc_center_offset_angle],
             ["QR", Rrim, opening_rim_arc_span * 0.5]]:
    ang = math.radians(spec[2])
    pol[spec[0]] = [spec[1] * math.sin(ang), spec[1] * math.cos(ang)]
for spec in [["J2", "PL", "EL"], ["J3", "NE", "EL"], ["J4", "NE", "ET"], ["J5", "PT", "ET"]]:
    pa = pol[spec[1]]
    pb = pol[spec[2]]
    d = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
    pol[spec[0]] = [pa[0] + Rt * (pb[0] - pa[0]) / d, pa[1] + Rt * (pb[1] - pa[1]) / d]
H = [0.0, opening_hub_arc_center_radius]
SP = pol["SP"]
SM = [-SP[0], SP[1]]
d = math.hypot(H[0] - SP[0], H[1] - SP[1])
TL = [H[0] + Rh * (H[0] - SP[0]) / d, H[1] + Rh * (H[1] - SP[1]) / d]
TR = [-TL[0], TL[1]]
QR = pol["QR"]
QLP = [-QR[0], QR[1]]
O = [0.0, 0.0]
prim = [[TL, TR, H, Rh], [TR, QR, SM, Rs], [QR, QLP, O, Rrim], [QLP, TL, SP, Rs]]
det = [[pol["QT"], pol["QL"], O, Rrim], [pol["QL"], pol["J2"], pol["PL"], Rt],
       [pol["J2"], pol["J3"], pol["EL"], lead_edge_arc_radius], [pol["J3"], pol["J4"], pol["NE"], Rt],
       [pol["J4"], pol["J5"], pol["ET"], trail_edge_arc_radius], [pol["J5"], pol["QT"], pol["PT"], Rt]]
for k in range(ncut):
    be = 2.0 * math.pi * k / ncut
    cbe = math.cos(be)
    sbe = math.sin(be)
    for loop in [prim, det]:
        for arc in loop:
            p1 = arc[0]; p2 = arc[1]; c = arc[2]; R = arc[3]
            ax = p1[0] - c[0]; ay = p1[1] - c[1]; la = math.hypot(ax, ay)
            bx = p2[0] - c[0]; by = p2[1] - c[1]; lb = math.hypot(bx, by)
            mx = ax / la + bx / lb; my = ay / la + by / lb; lm = math.hypot(mx, my)
            pm = [c[0] + R * mx / lm, c[1] + R * my / lm]
            gp = []
            for p in [p1, pm, p2]:
                uu = p[0] * cbe + p[1] * sbe
                vv = p[1] * cbe - p[0] * sbe
                gp.append(V(0.0, vv, -uu))
            jobs.append([sko, "A", gp[0], gp[1], gp[2]])

rbc = bolt_circle_diameter * 0.5
for k in range(number_of_mounting_holes):
    a = 2.0 * math.pi * k / number_of_mounting_holes
    uu = rbc * math.sin(a)
    vv = rbc * math.cos(a)
    jobs.append([skh, "C", V(0.0, vv, -uu), mounting_hole_diameter * 0.5])
    jobs.append([skc, "C", V(wl, vv, -uu), counterbore_diameter * 0.5])

for jb in jobs:
    s = jb[0]
    inv = s.Placement.inverse()
    if jb[1] == "L":
        a = inv.multVec(jb[2])
        b = inv.multVec(jb[3])
        s.addGeometry(Part.LineSegment(V(a.x, a.y, 0), V(b.x, b.y, 0)), False)
    elif jb[1] == "A":
        a = inv.multVec(jb[2])
        m = inv.multVec(jb[3])
        b = inv.multVec(jb[4])
        if (m.x - a.x) * (b.y - m.y) - (m.y - a.y) * (b.x - m.x) < 0:
            t = a
            a = b
            b = t
        s.addGeometry(Part.ArcOfCircle(V(a.x, a.y, 0), V(m.x, m.y, 0), V(b.x, b.y, 0)), False)
    else:
        c = inv.multVec(jb[2])
        s.addGeometry(Part.Circle(V(c.x, c.y, 0), V(0, 0, 1), jb[3]), False)
doc.recompute()
for s in sks.values():
    if not s.Shape.isNull():
        print(s.Name, "wires", len(s.Shape.Wires))

bs = sks["BaseSectionSketch"]
rev = body.newObject("PartDesign::Revolution", "BaseSectionRevolution")
rev.Profile = bs
rev.ReferenceAxis = (bs, ["H_Axis"])
rev.Angle = 360.0
doc.recompute()

lt = sks["LeftRimTrimSketch"]
gl = body.newObject("PartDesign::Groove", "LeftRimTrim")
gl.Profile = lt
gl.ReferenceAxis = (lt, ["H_Axis"])
gl.Angle = 360.0
doc.recompute()
rt = sks["RightRimTrimSketch"]
gr = body.newObject("PartDesign::Groove", "RightRimTrim")
gr.Profile = rt
gr.ReferenceAxis = (rt, ["H_Axis"])
gr.Angle = 360.0
doc.recompute()

po = body.newObject("PartDesign::Pocket", "CurvedSpokeOpenings")
po.Profile = sko
po.Length = 200.0
doc.recompute()
v0 = 0.0
if not gr.Shape.isNull():
    v0 = gr.Shape.Volume
if po.Shape.isNull() or abs(po.Shape.Volume - v0) < 1.0:
    po.Reversed = True
    doc.recompute()

ph = body.newObject("PartDesign::Pocket", "MountingHoles")
ph.Profile = skh
ph.Length = 200.0
doc.recompute()
v1 = 0.0
if not po.Shape.isNull():
    v1 = po.Shape.Volume
if ph.Shape.isNull() or abs(ph.Shape.Volume - v1) < 0.01:
    ph.Reversed = True
    doc.recompute()

pc = body.newObject("PartDesign::Pocket", "MountingHoleCounterbores")
pc.Profile = skc
pc.Length = counterbore_depth
pc.Reversed = True
doc.recompute()
v2 = 0.0
if not ph.Shape.isNull():
    v2 = ph.Shape.Volume
if pc.Shape.isNull() or abs(pc.Shape.Volume - v2) < 0.01:
    pc.Reversed = False
    doc.recompute()

doc.recompute()
for o in body.Group:
    vol = -1.0
    if o.isDerivedFrom("PartDesign::Feature") and not o.Shape.isNull():
        vol = o.Shape.Volume
    print(o.Name, o.TypeId, "valid", o.isValid(), "vol", vol)
shp = body.Shape
if not shp.isNull():
    bb = shp.BoundBox
    print("volume", shp.Volume, "solids", len(shp.Solids), "shapeValid", shp.isValid())
    print("bbox", bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)
doc.saveAs("/app/answer.FCStd")
