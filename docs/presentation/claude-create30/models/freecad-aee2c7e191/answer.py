import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
Pl = FreeCAD.Placement
Rot = FreeCAD.Rotation

doc = FreeCAD.newDocument("RoutingClamp")

T = 12.0
H = 11.1
W = 31.0
RC = 2.22
CHD = 3.2
CHS = 18.0
CHZ = -1.95
BFT = 2.14
BIN = 2.0
TABE = 2.0
TABH = 4.0
TABO = 0.14
RL = 0.89
SWA = 9.2068962
RBD = 6.8
RBL = 9.1
FBD = 7.0
CDEP = 4.22
COFF = 3.55
CSPAN = 8.02
CEW = 2.02
CEH = 1.9
CROW = 16.06
CR = 7.36
AIN = 74.2714907
AOUT = 59.3285489
TRIW = 0.47
DIVW = 0.46
HGW = 0.93
HGIN = 0.46
WALL = 2.14

sheet = doc.addObject("Spreadsheet::Sheet", "Params")
plist = [["clamp_body_thickness", T], ["side_profile_overall_height", H], ["top_plate_outer_width", W],
         ["top_corner_radius", RC], ["routing_channel_opening_diameter", CHD], ["routing_channel_center_spacing", CHS],
         ["base_flange_thickness", BFT], ["base_inner_surface_height", BIN], ["right_tab_extension", TABE],
         ["right_tab_height", TABH], ["right_tab_inner_wall_offset", TABO], ["rear_routing_bore_diameter", RBD],
         ["rear_routing_bore_blind_depth", RBL], ["front_routing_bore_diameter", FBD], ["side_cutout_depth", CDEP],
         ["side_cutout_start_offset", COFF]]
r = 1
for p in plist:
    sheet.set("A" + str(r), p[0])
    sheet.set("B" + str(r), str(p[1]))
    sheet.setAlias("B" + str(r), p[0])
    r = r + 1
doc.recompute()

body = doc.addObject("PartDesign::Body", "Body")

zb = -H * 0.5
zt = H * 0.5
xl = -W * 0.5
xr = W * 0.5
xt = xr + TABE
xti = xr + TABO
ztt = zb + TABH
zd = zb + BIN
sw = math.radians(SWA)
fz = zd + RL * math.sin(sw)
xin = xl + WALL
xc = xin + RL
rch = CHD * 0.5
xch = CHS * 0.5

sk = body.newObject("Sketcher::SketchObject", "SideProfileSketch")
sk.Placement = Pl(V(0, T * 0.5, 0), Rot(V(1, 0, 0), 90))
geo = [
    ["L", xl, zb, xt, zb],
    ["L", xt, zb, xt, ztt],
    ["L", xt, ztt, xti, ztt],
    ["L", xti, ztt, xti, fz],
    ["L", xti, fz, xc + RL * math.cos(sw), fz],
    ["A", xc, zd, RL, 0.0, sw],
    ["A", xc, zd, RL, math.pi, 2 * math.pi],
    ["L", xin, zd, xin, CHZ],
    ["L", xin, CHZ, -xch - rch, CHZ],
    ["A", -xch, CHZ, rch, 0.0, math.pi],
    ["L", -xch + rch, CHZ, xch - rch, CHZ],
    ["A", xch, CHZ, rch, 0.0, math.pi],
    ["L", xch + rch, CHZ, xr, CHZ],
    ["L", xr, CHZ, xr, zt - RC],
    ["A", xr - RC, zt - RC, RC, 0.0, math.pi * 0.5],
    ["L", xr - RC, zt, xl + RC, zt],
    ["A", xl + RC, zt - RC, RC, math.pi * 0.5, math.pi],
    ["L", xl, zt - RC, xl, zb]]
for g in geo:
    if g[0] == "L":
        sk.addGeometry(Part.LineSegment(V(g[1], g[2], 0), V(g[3], g[4], 0)), False)
    else:
        sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(g[1], g[2], 0), V(0, 0, 1), g[3]), g[4], g[5]), False)
sk.setExpression("Placement.Base.y", "Params.clamp_body_thickness * 0.5")

pad = body.newObject("PartDesign::Pad", "ClampBodyPad")
pad.Profile = sk
pad.Length = T
pad.setExpression("Length", "Params.clamp_body_thickness")

skr = body.newObject("Sketcher::SketchObject", "RearBoreSketch")
skr.Placement = Pl(V(0, T * 0.5, 0), Rot(V(1, 0, 0), -90))
skr.addGeometry(Part.Circle(V(0, 0, 0), V(0, 0, 1), RBD * 0.5), False)
skr.addConstraint(Sketcher.Constraint("Coincident", 0, 3, -1, 1))
skr.addConstraint(Sketcher.Constraint("Diameter", 0, RBD))
skr.setExpression("Constraints[1]", "Params.rear_routing_bore_diameter")
skr.setExpression("Placement.Base.y", "Params.clamp_body_thickness * 0.5")
prb = body.newObject("PartDesign::Pocket", "RearRoutingBore")
prb.Profile = skr
prb.Length = RBL
prb.setExpression("Length", "Params.rear_routing_bore_blind_depth")

skf = body.newObject("Sketcher::SketchObject", "FrontBoreSketch")
skf.Placement = Pl(V(0, -T * 0.5, 0), Rot(V(1, 0, 0), 90))
skf.addGeometry(Part.Circle(V(0, 0, 0), V(0, 0, 1), FBD * 0.5), False)
skf.addConstraint(Sketcher.Constraint("Coincident", 0, 3, -1, 1))
skf.addConstraint(Sketcher.Constraint("Diameter", 0, FBD))
skf.setExpression("Constraints[1]", "Params.front_routing_bore_diameter")
skf.setExpression("Placement.Base.y", "-Params.clamp_body_thickness * 0.5")
pfb = body.newObject("PartDesign::Pocket", "FrontRoutingBore")
pfb.Profile = skf
pfb.Length = T - RBL
pfb.setExpression("Length", "Params.clamp_body_thickness - Params.rear_routing_bore_blind_depth")

skc = body.newObject("Sketcher::SketchObject", "SideCutoutSketch")
skc.Placement = Pl(V(0, COFF, 0), Rot(V(1, 0, 0), 90))
ai = math.radians(AIN)
ao = math.radians(AOUT)
ur = CROW * 0.5 + CEH * 0.5
ui = CROW * 0.5 - CEH * 0.5
vo = CSPAN * 0.5
for s in [[1, 1], [-1, 1], [-1, -1], [1, -1]]:
    su = s[0]
    sv = s[1]
    e = V(su * CR * math.sin(ai), sv * CR * math.cos(ai), 0)
    d = V(su * CR * math.sin(ao), sv * CR * math.cos(ao), 0)
    a = V(su * ur, e.y, 0)
    b = V(su * ur, sv * vo, 0)
    c = V(su * ui, sv * vo, 0)
    skc.addGeometry(Part.LineSegment(e, a), False)
    skc.addGeometry(Part.LineSegment(a, b), False)
    skc.addGeometry(Part.LineSegment(b, c), False)
    skc.addGeometry(Part.LineSegment(c, d), False)
    te = math.atan2(e.y, e.x)
    td = math.atan2(d.y, d.x)
    skc.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), CR), min(te, td), max(te, td)), False)
skc.setExpression("Placement.Base.y", "Params.side_cutout_start_offset")
pcut = body.newObject("PartDesign::Pocket", "SideCutouts")
pcut.Profile = skc
pcut.Length = CDEP
pcut.setExpression("Length", "Params.side_cutout_depth")

sks = body.newObject("Sketcher::SketchObject", "TabAccessSlotSketch")
sks.Placement = Pl(V(0, -T * 0.5 - 1.0, 0), Rot(V(1, 0, 0), 90))
hx0 = xti + TRIW + DIVW
tri = [[xti, zd], [xti + TRIW, ztt], [xti + TRIW, ztt + 0.25], [xti - 0.06, ztt + 0.25], [xti - 0.06, zd + 0.25]]
hg = [[hx0, ztt], [hx0, ztt + 0.25], [xt + 0.3, ztt + 0.25], [xt + 0.3, zb - 0.25], [hx0, zb - 0.25], [hx0, zb], [xt - HGIN, zd]]
for poly in [tri, hg]:
    n = len(poly)
    for k in range(n):
        p1 = poly[k]
        p2 = poly[(k + 1) % n]
        sks.addGeometry(Part.LineSegment(V(p1[0], p1[1], 0), V(p2[0], p2[1], 0)), False)
sks.setExpression("Placement.Base.y", "-Params.clamp_body_thickness * 0.5 - 1")
pslot = body.newObject("PartDesign::Pocket", "TabAccessSlots")
pslot.Profile = sks
pslot.Length = T + 2.0
pslot.setExpression("Length", "Params.clamp_body_thickness + 2")

doc.recompute()

for o in body.Group:
    if o.TypeId.startswith("PartDesign"):
        print(o.Name, o.isValid(), o.Shape.Volume)
    else:
        print(o.Name, o.isValid())
shp = body.Shape
print("VOL", shp.Volume, "SOLIDS", len(shp.Solids), "VALID", shp.isValid())
print("BB", shp.BoundBox)

doc.saveAs("/app/answer.FCStd")
