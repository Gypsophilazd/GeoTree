import FreeCAD, Part, Sketcher, math

# ---------------- Public task parameters (mm, deg) ----------------
bridge_outer_radius = 6.50
bridge_wall_thickness = 2.60
bridge_to_tip_fillet_center_length = 26.00
tip_fillet_radius = 1.10
lobe_to_inner_connector_transition_radius = 1.95
bridge_to_retention_lobe_center_distance = 19.20
retention_lobe_arc_sweep_angle = 82.145694714
clip_width = 2.20
bridge_inner_arc_half_sweep_angle = 86.0
tip_fillet_exit_radius_angle_from_negative_x = 45.0

V = FreeCAD.Vector
ZDIR = V(0, 0, 1)
TWO_PI = 2.0 * math.pi

Ro = bridge_outer_radius
Ri = bridge_outer_radius - bridge_wall_thickness
rt = tip_fillet_radius
rtr = lobe_to_inner_connector_transition_radius
Rs = Ri + rtr
Bx = 0.5 * bridge_to_retention_lobe_center_distance
Lx = -0.5 * bridge_to_retention_lobe_center_distance

# Upper tip fillet: tangent to outer leg, terminal radius 45 deg below the -x direction
Fx = Bx - bridge_to_tip_fillet_center_length
Fy = Ro - rt
phi_e = math.pi + math.radians(tip_fillet_exit_radius_angle_from_negative_x)
Ex = Fx + rt * math.cos(phi_e)
Ey = Fy + rt * math.sin(phi_e)
dx = -math.sin(phi_e)
dy = math.cos(phi_e)

# Straight connector leaves the fillet tangentially and meets the retention lobe circle
qx = Ex - Lx
qy = Ey
bq = qx * dx + qy * dy
cq = qx * qx + qy * qy - Ri * Ri
tq = -bq - math.sqrt(bq * bq - cq)
P1x = Ex + tq * dx
P1y = Ey + tq * dy
alpha = math.atan2(P1y, P1x - Lx)
thT = alpha - math.radians(retention_lobe_arc_sweep_angle)

# Transition center, externally tangent to the lobe circle
Tx = Lx + Rs * math.cos(thT)
Ty = Rs * math.sin(thT)
P2x = Lx + Ri * math.cos(thT)
P2y = Ri * math.sin(thT)

# Sloped inner wall tangent to the inner bridge at its endpoint
beta = math.radians(bridge_inner_arc_half_sweep_angle)
wx = -math.sin(beta)
wy = math.cos(beta)
nx = math.cos(beta)
ny = math.sin(beta)
P5x = Bx + Ri * nx
P5y = Ri * ny

# Inner connector center on the wall offset line, externally tangent to the transition
Dx = Tx - Bx
Dy = Ty
tau = Dx * wx + Dy * wy
nu = Dx * nx + Dy * ny
s = tau - math.sqrt(Rs * Rs - nu * nu)
Cx = Bx + s * wx
Cy = s * wy
gTC = math.atan2(Cy - Ty, Cx - Tx)
gCT = math.atan2(Ty - Cy, Tx - Cx)
P3x = Cx + Ri * math.cos(gCT)
P3y = Cy + Ri * math.sin(gCT)
P4x = Cx + Ri * nx
P4y = Cy + Ri * ny

sw_tip = phi_e - 0.5 * math.pi
sw_lobe = alpha - thT
sw_tr = gTC - (thT + math.pi)
while sw_tr <= 0.0:
    sw_tr = sw_tr + TWO_PI
while sw_tr > TWO_PI:
    sw_tr = sw_tr - TWO_PI
sw_ic = gCT - beta
while sw_ic <= 0.0:
    sw_ic = sw_ic + TWO_PI

print("alpha_deg", math.degrees(alpha), "thetaT_deg", math.degrees(thT))
print("T", Tx, Ty, "C", Cx, Cy, "s", s, "TCdist", math.hypot(Tx - Cx, Ty - Cy))
print("E", Ex, Ey, "P1", P1x, P1y, "P2", P2x, P2y)
print("P3", P3x, P3y, "P4", P4x, P4y, "P5", P5x, P5y)
print("sweeps tip lobe tr ic", math.degrees(sw_tip), math.degrees(sw_lobe), math.degrees(sw_tr), math.degrees(sw_ic))

# ---------------- Document, body, sketch ----------------
doc = FreeCAD.newDocument("SpringClip")
body = doc.addObject("PartDesign::Body", "Body")
sk = body.newObject("Sketcher::SketchObject", "ClipProfileSketch")
xyp = None
if "Origin" in body.PropertiesList:
    org = body.Origin
    if org is not None:
        if "OriginFeatures" in org.PropertiesList:
            for f in org.OriginFeatures:
                if "XY_Plane" in f.Name:
                    xyp = f
if xyp is not None:
    if "AttachmentSupport" in sk.PropertiesList:
        sk.AttachmentSupport = [(xyp, "")]
        sk.MapMode = "FlatFace"

# Closed profile loop: arcs (cx, cy, r, start, sweep) CCW, lines (x1, y1, x2, y2)
loop = [
    ["arc", "outer_bridge", Bx, 0.0, Ro, -0.5 * math.pi, math.pi],
    ["line", "upper_outer_leg", Bx, Ro, Fx, Ro],
    ["arc", "upper_tip_fillet", Fx, Fy, rt, 0.5 * math.pi, sw_tip],
    ["line", "upper_connector", Ex, Ey, P1x, P1y],
    ["arc", "upper_retention_lobe", Lx, 0.0, Ri, thT, sw_lobe],
    ["arc", "upper_transition", Tx, Ty, rtr, thT + math.pi, sw_tr],
    ["arc", "upper_inner_connector", Cx, Cy, Ri, beta, sw_ic],
    ["line", "upper_inner_wall", P4x, P4y, P5x, P5y],
    ["arc", "inner_bridge", Bx, 0.0, Ri, -beta, 2.0 * beta],
    ["line", "lower_inner_wall", P5x, -P5y, P4x, -P4y],
    ["arc", "lower_inner_connector", Cx, -Cy, Ri, -(beta + sw_ic), sw_ic],
    ["arc", "lower_transition", Tx, -Ty, rtr, -(thT + math.pi + sw_tr), sw_tr],
    ["arc", "lower_retention_lobe", Lx, 0.0, Ri, -alpha, sw_lobe],
    ["line", "lower_connector", P1x, -P1y, Ex, -Ey],
    ["arc", "lower_tip_fillet", Fx, -Fy, rt, -phi_e, sw_tip],
    ["line", "lower_outer_leg", Fx, -Ro, Bx, -Ro],
]

gids = []
for e in loop:
    if e[0] == "arc":
        a0 = e[5] - TWO_PI * math.floor(e[5] / TWO_PI)
        g = Part.ArcOfCircle(Part.Circle(V(e[2], e[3], 0), ZDIR, e[4]), a0, a0 + e[6])
    else:
        g = Part.LineSegment(V(e[2], e[3], 0), V(e[4], e[5], 0))
    gids.append(sk.addGeometry(g, False))

# Coincident constraints at every junction (matched by coordinates)
ends = []
for gi in gids:
    ends.append([gi, 1, sk.getPoint(gi, 1)])
    ends.append([gi, 2, sk.getPoint(gi, 2)])
used = [False] * len(ends)
ncoin = 0
for i in range(len(ends)):
    if used[i]:
        continue
    for j in range(i + 1, len(ends)):
        if used[j] or ends[j][0] == ends[i][0]:
            continue
        if (ends[i][2] - ends[j][2]).Length < 1e-6:
            sk.addConstraint(Sketcher.Constraint("Coincident", ends[i][0], ends[i][1], ends[j][0], ends[j][1]))
            used[i] = True
            used[j] = True
            ncoin = ncoin + 1
            break
print("coincident", ncoin, "unmatched", used.count(False))

# Named radius constraints
for k in range(len(loop)):
    e = loop[k]
    if e[0] == "arc":
        ci = sk.addConstraint(Sketcher.Constraint("Radius", gids[k], e[4]))
        sk.renameConstraint(ci, e[1] + "Radius")

# ---------------- Pad by clip width ----------------
pad = body.newObject("PartDesign::Pad", "ClipWidthPad")
pad.Profile = sk
pad.Length = clip_width
doc.recompute()

doc.saveAs("/app/answer.FCStd")

print("sketch state", sk.State, "pad state", pad.State)
shp = body.Shape
if not shp.isNull():
    print("valid", shp.isValid(), "solids", len(shp.Solids), "volume", shp.Volume)
    bb = shp.BoundBox
    print("bbox", bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)
    print("profile area", shp.Volume / clip_width)
else:
    print("body shape is null")
