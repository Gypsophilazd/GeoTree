import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
doc = FreeCAD.newDocument("TrussedUpperPlate")

# key parameters (mm, deg)
plate_thickness = 8.0
base_sketch_plane_rotation_angle = 90.0
large_w = 280.0
large_h = 447.0
large_cy = -51.0
middle_w = 144.0
middle_h = 64.0
middle_cy = 204.5
small_w = 52.0
small_h = 38.0
small_cy = 255.5
corner_r = 10.0
lower_flat_w = 200.0
upper_setback = 17.0
recess_depth = 17.0
recess_specs = [[-149.5, 98.28, 47.72], [25.5, 148.28, 97.72]]
axis_x = 0.0
tr = 3.0
fam1 = 27.3777028
fam2 = 63.4349488
fam3 = 28.8386275
fam4 = 46.1233027
hole_d = 4.3
bore_d = 7.0
bore_y = 264.5
center_pair_dx = 18.0
upper_inner_dx = 62.0
lower_inner_dx = 61.76
upper_inner_y = 226.5
lower_inner_y = 165.5
side_x = 136.0
side_rows = [137.5, 113.5, -62.5, -86.5, -216.32, -240.32]

# outer profile vertices [x, y, fillet radius]
xl = large_w / 2.0
yb = large_cy - large_h / 2.0
yt = large_cy + large_h / 2.0
xm = middle_w / 2.0
ymt = middle_cy + middle_h / 2.0
xsm = small_w / 2.0
ysmt = small_cy + small_h / 2.0
lower_rise = (xl - lower_flat_w / 2.0) / math.tan(math.radians(fam2))
right = [[axis_x + lower_flat_w / 2.0, yb, corner_r], [axis_x + xl, yb + lower_rise, corner_r]]
for rs in recess_specs:
    hm = (rs[1] + rs[2]) / 4.0
    ho = hm + recess_depth / 2.0
    hi = hm - recess_depth / 2.0
    right.append([axis_x + xl, rs[0] - ho, corner_r])
    right.append([axis_x + xl - recess_depth, rs[0] - hi, corner_r])
    right.append([axis_x + xl - recess_depth, rs[0] + hi, corner_r])
    right.append([axis_x + xl, rs[0] + ho, corner_r])
right.append([axis_x + xl, yt - upper_setback, corner_r])
right.append([axis_x + xl - upper_setback, yt, corner_r])
right.append([axis_x + xm, yt, 0.0])
right.append([axis_x + xm, ymt, corner_r])
right.append([axis_x + xsm, ymt, 0.0])
right.append([axis_x + xsm, ysmt, corner_r])
outer = []
for p in right:
    outer.append(p)
for i in range(len(right) - 1, -1, -1):
    outer.append([2.0 * axis_x - right[i][0], right[i][1], right[i][2]])

# isosceles triangular openings [cx, cy, base, base_angle, base side, mirrored pair]
tri_specs = [
    [86.75, -170.5, 141.90, 27.3777028, "R", True],
    [24.25, -170.5, 141.90, 27.3777028, "L", True],
    [86.78, 16.5, 133.12, 28.8386275, "R", True],
    [55.50, -230.85, 73.49, 62.6222972, "B", True],
    [55.50, -110.15, 73.49, 62.6222972, "T", True],
    [55.50, -40.31, 73.30, 61.1613725, "B", False],
    [-55.50, -40.31, 73.30, 61.1613725, "B", False],
    [0.0, 186.39, 86.69, 43.8766972, "B", False],
]
tri_loops = []
for s in tri_specs:
    cx = s[0]
    cy = s[1]
    b = s[2]
    h = 0.5 * b * math.tan(math.radians(s[3]))
    side = s[4]
    if side == "B":
        pts = [[cx - b / 2.0, cy - h / 3.0], [cx + b / 2.0, cy - h / 3.0], [cx, cy + 2.0 * h / 3.0]]
    elif side == "T":
        pts = [[cx - b / 2.0, cy + h / 3.0], [cx, cy - 2.0 * h / 3.0], [cx + b / 2.0, cy + h / 3.0]]
    elif side == "R":
        pts = [[cx + h / 3.0, cy - b / 2.0], [cx + h / 3.0, cy + b / 2.0], [cx - 2.0 * h / 3.0, cy]]
    else:
        pts = [[cx - h / 3.0, cy - b / 2.0], [cx + 2.0 * h / 3.0, cy], [cx - h / 3.0, cy + b / 2.0]]
    lp = []
    for p in pts:
        lp.append([axis_x + p[0], p[1], tr])
    tri_loops.append(lp)
    if s[5]:
        lpm = []
        for p in pts:
            lpm.append([axis_x - p[0], p[1], tr])
        tri_loops.append(lpm)

# medium pair 03: truncated isosceles opening, interior vertical base
m3_cx = 30.11
m3_cy = -7.95
m3_w = 36.23
m3_h = 66.89
m3_apex_y = 16.5
half_apex = math.radians(90.0 - fam3)
k3 = math.tan(math.radians(90.0 - fam3))
m3_base_x = m3_cx - m3_w / 2.0
m3_top_y = m3_cy + m3_h / 2.0
m3_apex_x = m3_cx + m3_w / 2.0 + tr / math.sin(half_apex) - tr
m3_low_y = m3_apex_y - (m3_apex_x - m3_base_x) * k3
m3_top_x = m3_apex_x - (m3_top_y - m3_apex_y) / k3
m3_pts = [[m3_base_x, m3_low_y], [m3_apex_x, m3_apex_y], [m3_top_x, m3_top_y], [m3_base_x, m3_top_y]]
for sg in [1.0, -1.0]:
    lp = []
    for p in m3_pts:
        lp.append([axis_x + sg * p[0], p[1], tr])
    tri_loops.append(lp)

# chamfer-cut right triangular openings
cc_specs = [[-32.55, 203.69, 38.90, 37.63], [32.55, 203.69, 38.90, 37.63]]
a4 = math.radians(90.0 - fam4)
for c in cc_specs:
    sg = 1.0
    if c[0] < axis_x:
        sg = -1.0
    ax0 = abs(c[0] - axis_x)
    x_out = ax0 + c[2] / 2.0
    x_in = ax0 - c[2] / 2.0
    y_top = c[1] + c[3] / 2.0
    cl = math.sin(a4) * (x_in + tr) + math.cos(a4) * (y_top - tr) - tr
    x_tl = (cl - math.cos(a4) * y_top) / math.sin(a4)
    y_bot = (cl - math.sin(a4) * x_out) / math.cos(a4)
    pts = [[x_tl, y_top], [x_out, y_top], [x_out, y_bot]]
    lp = []
    for p in pts:
        lp.append([axis_x + sg * p[0], p[1], tr])
    tri_loops.append(lp)

# central trapezoidal opening
tz_cy = 96.5
tz_w = 184.3
tz_h = 118.0
tz_flat = 108.61
tz_r = 10.0
tzx = tz_w / 2.0
tzb = tz_cy - tz_h / 2.0
tzt = tz_cy + tz_h / 2.0
tz_defl = math.radians(90.0 - fam3)
tzxb = tz_flat / 2.0 + tz_r * math.tan(tz_defl / 2.0)
tzys = tzb + (tzx - tzxb) / math.tan(math.radians(fam3))
tz_loop = [[axis_x - tzxb, tzb, tz_r], [axis_x + tzxb, tzb, tz_r], [axis_x + tzx, tzys, tz_r],
           [axis_x + tzx, tzt, tz_r], [axis_x - tzx, tzt, tz_r], [axis_x - tzx, tzys, tz_r]]

# holes [x, y, d]
holes = [[axis_x, bore_y, bore_d]]
for sg in [1.0, -1.0]:
    holes.append([axis_x + sg * center_pair_dx, bore_y, hole_d])
    holes.append([axis_x + sg * upper_inner_dx, upper_inner_y, hole_d])
    holes.append([axis_x + sg * lower_inner_dx, lower_inner_y, hole_d])
    for ry in side_rows:
        holes.append([axis_x + sg * side_x, ry, hole_d])

# feature tree
body = doc.addObject("PartDesign::Body", "Body")
rot = FreeCAD.Rotation(V(1, 0, 0), -base_sketch_plane_rotation_angle)
base_pl = FreeCAD.Placement(V(0, 0, 0), rot)
top_pl = FreeCAD.Placement(V(0, plate_thickness, 0), rot)

sk_outer = body.newObject("Sketcher::SketchObject", "OuterProfileSketch")
sk_outer.MapMode = "Deactivated"
sk_outer.Placement = base_pl
pad = body.newObject("PartDesign::Pad", "PlatePad")
pad.Profile = sk_outer
pad.Length = plate_thickness

sk_tri = body.newObject("Sketcher::SketchObject", "TriangularOpeningsSketch")
sk_tri.MapMode = "Deactivated"
sk_tri.Placement = top_pl
pk_tri = body.newObject("PartDesign::Pocket", "TriangularOpeningsPocket")
pk_tri.Profile = sk_tri
pk_tri.Type = "ThroughAll"

sk_tz = body.newObject("Sketcher::SketchObject", "CentralTrapezoidSketch")
sk_tz.MapMode = "Deactivated"
sk_tz.Placement = top_pl
pk_tz = body.newObject("PartDesign::Pocket", "CentralTrapezoidPocket")
pk_tz.Profile = sk_tz
pk_tz.Type = "ThroughAll"

sk_holes = body.newObject("Sketcher::SketchObject", "MountingHolesSketch")
sk_holes.MapMode = "Deactivated"
sk_holes.Placement = top_pl
pk_holes = body.newObject("PartDesign::Pocket", "MountingHolesPocket")
pk_holes.Profile = sk_holes
pk_holes.Type = "ThroughAll"

# rounded polygon geometry
jobs = [[sk_outer, [outer]], [sk_tri, tri_loops], [sk_tz, [tz_loop]]]
for job in jobs:
    skx = job[0]
    geo = []
    for poly in job[1]:
        n = len(poly)
        tin = []
        tout = []
        for i in range(n):
            pv = poly[i - 1]
            cv = poly[i]
            nv = poly[(i + 1) % n]
            r = cv[2]
            if r <= 0.0:
                tin.append([cv[0], cv[1]])
                tout.append([cv[0], cv[1]])
                continue
            ux = pv[0] - cv[0]
            uy = pv[1] - cv[1]
            lu = math.hypot(ux, uy)
            ux = ux / lu
            uy = uy / lu
            wx = nv[0] - cv[0]
            wy = nv[1] - cv[1]
            lw = math.hypot(wx, wy)
            wx = wx / lw
            wy = wy / lw
            cs = max(-1.0, min(1.0, ux * wx + uy * wy))
            th = math.acos(cs)
            dt = r / math.tan(th / 2.0)
            mx = ux + wx
            my = uy + wy
            lm = math.hypot(mx, my)
            dc = r / math.sin(th / 2.0)
            ccx = cv[0] + mx / lm * dc
            ccy = cv[1] + my / lm * dc
            t1 = [cv[0] + ux * dt, cv[1] + uy * dt]
            t2 = [cv[0] + wx * dt, cv[1] + wy * dt]
            a1 = math.atan2(t1[1] - ccy, t1[0] - ccx)
            a2 = math.atan2(t2[1] - ccy, t2[0] - ccx)
            da = a2 - a1
            while da > math.pi:
                da = da - 2.0 * math.pi
            while da < -math.pi:
                da = da + 2.0 * math.pi
            if da > 0:
                sa = a1
                ea = a1 + da
            else:
                sa = a2
                ea = a2 - da
            geo.append(Part.ArcOfCircle(Part.Circle(V(ccx, ccy, 0), V(0, 0, 1), r), sa, ea))
            tin.append(t1)
            tout.append(t2)
        for i in range(n):
            p = tout[i]
            q = tin[(i + 1) % n]
            geo.append(Part.LineSegment(V(p[0], p[1], 0), V(q[0], q[1], 0)))
    skx.addGeometry(geo, False)

hgeo = []
for hh in holes:
    hgeo.append(Part.Circle(V(hh[0], hh[1], 0), V(0, 0, 1), hh[2] / 2.0))
sk_holes.addGeometry(hgeo, False)

doc.recompute()

if (not pad.Shape.isNull()) and pad.Shape.BoundBox.YMax < plate_thickness * 0.5:
    pad.Reversed = True
    doc.recompute()

feats = [pad, pk_tri, pk_tz, pk_holes]
for i in range(1, len(feats)):
    f = feats[i]
    bf = feats[i - 1]
    bad = f.Shape.isNull()
    if (not bad) and (not bf.Shape.isNull()):
        bad = f.Shape.Volume > bf.Shape.Volume - 1.0
    if bad:
        f.Reversed = True
        doc.recompute()

for o in [sk_outer, sk_tri, sk_tz, sk_holes]:
    print(o.Name, "wires", len(o.Shape.Wires))
for f in feats:
    print(f.Name, "valid", f.isValid(), "null", f.Shape.isNull())
shp = body.Shape
if not shp.isNull():
    print("solids", len(shp.Solids), "shape valid", shp.isValid(), "volume", shp.Volume)
    print("bbox", shp.BoundBox)

doc.saveAs("/app/answer.FCStd")
