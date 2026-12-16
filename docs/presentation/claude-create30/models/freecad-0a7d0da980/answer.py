import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
D2R = math.pi / 180.0
ZN = V(0, 0, 1)

# ===== base plate =====
block_length = 34.75
block_width = 98.6
block_thickness = 3.2
base_x_min = -17.38
base_y_min = -96.79

# ===== outer wall =====
block_extrude_depth = 17.46
profile_overall_length = 94.99
outer_profile_top_y = -0.05
outer_profile_bottom_y = -95.04
outer_profile_left_side_x = -15.92
outer_profile_right_side_x = 15.9
top_edge_width = 19.87
top_edge_left_x = -9.99
top_edge_right_x = 9.88
transition_seed_left_elbow_x = -11.91
transition_seed_left_elbow_y = -25.85
transition_seed_right_elbow_x = 11.97
transition_seed_right_elbow_y = -26.0
number_of_inter_socket_transitions = 3
# arcs: name, center x, center y, radius, start deg, end deg (shorter sweep used)
# TL TR top terminal, BL BR bottom connecting, UL UR LL LR transition seed
ow_arcs = [
    ("TL", -10.05, -8.36, 5.85, 140.1317284, -179.9020586),
    ("TR", 9.95, -8.56, 5.94, 2.217415716, 41.38540326),
    ("BL", -10.87, -89.98, 5.05, -180.0, -90.0),
    ("BR", 10.74, -89.88, 5.16, -90.0, 0.0),
    ("UL", -10.14, -17.59, 5.74, -179.7005474, -107.6458007),
    ("UR", 10.08, -17.74, 5.81, -71.1286391, -3.748504046),
    ("LL", -10.05, -32.23, 5.82, 134.2342454, -180.0984463),
    ("LR", 10.41, -32.12, 5.46, 0.2098737116, 46.18730732)]

# ===== stepped inner wall =====
stepped_profile_extrude_depth = 3.73
top_right_corner_arc_radius = 2.43
top_right_corner_arc_angle = 45.7064486
top_center_right_arc_radius = 1.7
top_center_left_arc_radius = 2.04
top_center_left_arc_angle = 44.6468796
top_left_corner_arc_radius = 2.08
upper_step_right_arc_radius = 1.49
upper_step_right_arc_angle = 85.4445613
upper_step_left_arc_radius = 1.42
middle_step_left_arc_radius = 1.24
middle_step_right_arc_radius = 1.48
lower_step_left_arc_radius = 1.3
lower_step_right_arc_radius = 1.55
stepped_top_flat_width = 11.23
upper_transition_right_diagonal_angle = 45.1223816
upper_transition_left_diagonal_angle = 45.8308042
middle_transition_right_diagonal_angle = 44.1045136
middle_transition_left_diagonal_angle = 51.9153345
lower_transition_right_diagonal_angle = 50.3628164
lower_transition_left_diagonal_angle = 50.2924765
bottom_right_bevel_angle = 36.6341139
bottom_left_bevel_angle = 42.4362298
top_right_shoulder_length = 5.6
top_left_shoulder_length = 5.59
upper_outer_vertical_right_length = 8.12
upper_outer_vertical_left_length = 8.21
upper_horizontal_ledge_right_length = 0.78
upper_horizontal_ledge_left_length = 0.79
upper_inner_vertical_right_length = 11.33
upper_inner_vertical_left_length = 11.27
upper_transition_right_diagonal_length = 3.2
upper_transition_left_diagonal_length = 3.27
middle_outer_vertical_right_length = 8.96
middle_outer_vertical_left_length = 9.18
middle_horizontal_ledge_right_length = 0.72
middle_horizontal_ledge_left_length = 1.05
middle_inner_vertical_right_length = 11.39
middle_inner_vertical_left_length = 10.9
middle_transition_right_diagonal_length = 3.06
middle_transition_left_diagonal_length = 3.7
lower_outer_vertical_right_length = 8.98
lower_outer_vertical_left_length = 8.91
lower_horizontal_ledge_right_length = 0.68
lower_horizontal_ledge_left_length = 0.99
lower_inner_vertical_right_length = 11.07
lower_inner_vertical_left_length = 11.01
lower_transition_right_diagonal_length = 3.49
lower_transition_left_diagonal_length = 3.59
bottom_outer_vertical_right_length = 10.31
bottom_outer_vertical_left_length = 10.31
bottom_outer_ledge_right_length = 4.9
bottom_outer_ledge_left_length = 4.98
bottom_right_bevel_length = 0.48
bottom_left_bevel_length = 0.48
cavity_profile_overall_width = 23.19
cavity_profile_overall_height = 87.78
bottom_flat_width = 12.5
stepped_profile_center_x = 0.0
stepped_profile_top_y = -3.58
stepped_profile_bottom_y = -91.36

# ===== ribs =====
stepped_rib_width = 1.6
stepped_rib_length = 86.7
stepped_rib_height = 3.2
gap_between_ribs = 7.0
number_of_ribs = 2
rib_left_x_min = -4.31
rib_right_x_min = 2.69
rib_y_min = -90.88

# ===== socket openings and contact recesses, seed module patterned along +Y =====
stepped_cavity_cut_depth = 18.5
socket_profile_cut_start_z = 0.0
number_of_socket_modules = 4
socket_module_pitch = 24.0
outer_profile_top_width = 12.87
inner_profile_top_width = 10.15
seed_socket_outer_top_right_x = 6.54
seed_socket_inner_top_right_x = 5.12
outer_right_straight_length = 7.62
outer_left_straight_length = 7.63
inner_right_straight_length = 6.06
inner_left_straight_length = 5.81
outer_top_right_arc_radius = 6.29
outer_upper_right_arc_radius = 6.59
outer_lower_right_arc_radius = 5.91
outer_lower_left_arc_radius = 5.99
outer_upper_left_arc_radius = 6.42
outer_top_left_arc_radius = 6.77
inner_top_right_arc_radius = 2.99
inner_top_left_arc_radius = 3.26
inner_upper_left_arc_radius = 3.76
inner_lower_left_arc_radius = 3.46
inner_lower_right_arc_radius = 3.3
inner_upper_right_arc_radius = 3.02
seed_socket_outer_left_x = -14.93
seed_socket_outer_right_x = 14.93
seed_socket_outer_top_y = -72.6
seed_socket_outer_bottom_y = -94.68
seed_socket_inner_left_x = -11.14
seed_socket_inner_right_x = 11.28
seed_socket_inner_top_y = -75.9
seed_socket_inner_bottom_y = -91.27
# per boundary: top y, top right x, top width, right x, left x, bottom y,
# right and left straight lengths, radii TR UR LR TL UL LL
socket_bounds = [
    (seed_socket_outer_top_y, seed_socket_outer_top_right_x, outer_profile_top_width,
     seed_socket_outer_right_x, seed_socket_outer_left_x, seed_socket_outer_bottom_y,
     outer_right_straight_length, outer_left_straight_length,
     outer_top_right_arc_radius, outer_upper_right_arc_radius, outer_lower_right_arc_radius,
     outer_top_left_arc_radius, outer_upper_left_arc_radius, outer_lower_left_arc_radius),
    (seed_socket_inner_top_y, seed_socket_inner_top_right_x, inner_profile_top_width,
     seed_socket_inner_right_x, seed_socket_inner_left_x, seed_socket_inner_bottom_y,
     inner_right_straight_length, inner_left_straight_length,
     inner_top_right_arc_radius, inner_upper_right_arc_radius, inner_lower_right_arc_radius,
     inner_top_left_arc_radius, inner_upper_left_arc_radius, inner_lower_left_arc_radius)]
small_cavity_length = 2.47
small_cavity_width = 5.0
cavity_cutout_depth = 8.0
small_cavity_cut_start_z = 0.0
number_of_small_cavities = 3
right_cavity_x_min = 5.79
right_cavity_y_min = -88.15
center_cavity_x_min = -1.19
center_cavity_y_min = -84.04
left_cavity_x_min = -8.2
left_cavity_y_min = -88.15
cavity_seeds = [(right_cavity_x_min, right_cavity_y_min), (center_cavity_x_min, center_cavity_y_min),
                (left_cavity_x_min, left_cavity_y_min)]

# ===== outer wall contour =====
A = {}
for nm, cx, cy, r, s, e in ow_arcs:
    sw = (e - s) % 360.0
    if sw > 180.0:
        A[nm] = (cx, cy, r, e, e + 360.0 - sw)
    else:
        A[nm] = (cx, cy, r, s, s + sw)
nt = number_of_inter_socket_transitions
ow_geo = []
P = {}
arc_keys = [("TL", 0.0, ""), ("TR", 0.0, ""), ("BL", 0.0, ""), ("BR", 0.0, "")]
for k in range(nt):
    for nm in ["UL", "UR", "LL", "LR"]:
        arc_keys.append((nm, -socket_module_pitch * k, str(k)))
for nm, dy, sfx in arc_keys:
    cx, cy, r, a1, a2 = A[nm]
    cy = cy + dy
    ow_geo.append(Part.ArcOfCircle(Part.Circle(V(cx, cy, 0), ZN, r), a1 * D2R, a2 * D2R))
    P[nm + "s" + sfx] = (cx + r * math.cos(a1 * D2R), cy + r * math.sin(a1 * D2R))
    P[nm + "e" + sfx] = (cx + r * math.cos(a2 * D2R), cy + r * math.sin(a2 * D2R))
tlp = (top_edge_left_x, outer_profile_top_y)
trp = (top_edge_right_x, outer_profile_top_y)
lines = [(tlp, trp), (trp, P["TRe"]), (P["TRs"], P["URe0"]), (P["BRs"], P["BLe"]),
         (P["BLs"], P["LLe" + str(nt - 1)]), (P["TLs"], tlp), (P["ULs0"], P["TLe"])]
for k in range(nt):
    ks = str(k)
    dy = -socket_module_pitch * k
    er = (transition_seed_right_elbow_x, transition_seed_right_elbow_y + dy)
    el = (transition_seed_left_elbow_x, transition_seed_left_elbow_y + dy)
    lines.append((P["URs" + ks], er))
    lines.append((er, P["LRe" + ks]))
    lines.append((P["LLs" + ks], el))
    lines.append((el, P["ULe" + ks]))
    if k < nt - 1:
        lines.append((P["LRs" + ks], P["URe" + str(k + 1)]))
        lines.append((P["ULs" + str(k + 1)], P["LLe" + ks]))
    else:
        lines.append((P["LRs" + ks], P["BRe"]))
for p, q in lines:
    ow_geo.append(Part.LineSegment(V(p[0], p[1], 0), V(q[0], q[1], 0)))

# ===== stepped inner wall profile (independent right and left turtle paths) =====
opsR = [
    ("A", top_center_right_arc_radius, 90.0 - top_right_corner_arc_angle, -1.0),
    ("L", top_right_shoulder_length, 0),
    ("A", top_right_corner_arc_radius, top_right_corner_arc_angle, -1.0),
    ("L", upper_outer_vertical_right_length, 0),
    ("H", -180.0 + upper_step_right_arc_angle),
    ("A", upper_step_right_arc_radius, upper_step_right_arc_angle, -1.0),
    ("L", upper_horizontal_ledge_right_length, 0),
    ("H", -90.0),
    ("L", upper_inner_vertical_right_length, 0),
    ("H", -upper_transition_right_diagonal_angle),
    ("L", upper_transition_right_diagonal_length, 0),
    ("H", -90.0),
    ("L", middle_outer_vertical_right_length, 0),
    ("A", middle_step_right_arc_radius, 90.0, -1.0),
    ("L", middle_horizontal_ledge_right_length, 0),
    ("H", -90.0),
    ("L", middle_inner_vertical_right_length, 0),
    ("H", -middle_transition_right_diagonal_angle),
    ("L", middle_transition_right_diagonal_length, 0),
    ("H", -90.0),
    ("L", lower_outer_vertical_right_length, 0),
    ("A", lower_step_right_arc_radius, 90.0, -1.0),
    ("L", lower_horizontal_ledge_right_length, 0),
    ("H", -90.0),
    ("L", lower_inner_vertical_right_length, 0),
    ("H", -lower_transition_right_diagonal_angle),
    ("L", lower_transition_right_diagonal_length, 0),
    ("H", -90.0),
    ("L", bottom_outer_vertical_right_length, 1),
    ("H", 180.0),
    ("L", bottom_outer_ledge_right_length, 0),
    ("H", 180.0 - bottom_right_bevel_angle),
    ("L", bottom_right_bevel_length, 0)]
opsL = [
    ("A", top_center_left_arc_radius, top_center_left_arc_angle, 1.0),
    ("L", top_left_shoulder_length, 0),
    ("A", top_left_corner_arc_radius, 90.0 - top_center_left_arc_angle, 1.0),
    ("L", upper_outer_vertical_left_length, 0),
    ("A", upper_step_left_arc_radius, 90.0, 1.0),
    ("L", upper_horizontal_ledge_left_length, 0),
    ("H", -90.0),
    ("L", upper_inner_vertical_left_length, 0),
    ("H", -180.0 + upper_transition_left_diagonal_angle),
    ("L", upper_transition_left_diagonal_length, 0),
    ("H", -90.0),
    ("L", middle_outer_vertical_left_length, 0),
    ("A", middle_step_left_arc_radius, 90.0, 1.0),
    ("L", middle_horizontal_ledge_left_length, 0),
    ("H", -90.0),
    ("L", middle_inner_vertical_left_length, 0),
    ("H", -180.0 + middle_transition_left_diagonal_angle),
    ("L", middle_transition_left_diagonal_length, 0),
    ("H", -90.0),
    ("L", lower_outer_vertical_left_length, 0),
    ("A", lower_step_left_arc_radius, 90.0, 1.0),
    ("L", lower_horizontal_ledge_left_length, 0),
    ("H", -90.0),
    ("L", lower_inner_vertical_left_length, 0),
    ("H", -180.0 + lower_transition_left_diagonal_angle),
    ("L", lower_transition_left_diagonal_length, 0),
    ("H", -90.0),
    ("L", bottom_outer_vertical_left_length, 1),
    ("H", 0.0),
    ("L", bottom_outer_ledge_left_length, 0),
    ("H", bottom_left_bevel_angle),
    ("L", bottom_left_bevel_length, 0)]
xs0 = {"R": 0.0, "L": 0.0}
ext = {"R": 0.0, "L": 0.0}
bvs = {"R": 0.0, "L": 0.0}
endp = {}
sp_geo = []
for passno in range(2):
    for side in ["R", "L"]:
        if side == "R":
            ops = opsR
            h = 0.0
        else:
            ops = opsL
            h = 180.0
        x = xs0[side]
        y = stepped_profile_top_y
        ex = 0.0
        for op in ops:
            if op[0] == "H":
                h = op[1]
            elif op[0] == "L":
                ln = op[1]
                if op[2] == 1:
                    # bottom outer vertical lands exactly on stepped_profile_bottom_y
                    ln = y - stepped_profile_bottom_y
                    bvs[side] = ln
                nx = x + ln * math.cos(h * D2R)
                ny = y + ln * math.sin(h * D2R)
                if passno == 1 and ln > 1e-9:
                    sp_geo.append(Part.LineSegment(V(x, y, 0), V(nx, ny, 0)))
                x = nx
                y = ny
            else:
                r = op[1]
                sw = op[2]
                sg = op[3]
                cx = x + r * math.cos((h + sg * 90.0) * D2R)
                cy = y + r * math.sin((h + sg * 90.0) * D2R)
                t0 = h - sg * 90.0
                t1 = t0 + sg * sw
                if passno == 1:
                    if sg > 0:
                        sp_geo.append(Part.ArcOfCircle(Part.Circle(V(cx, cy, 0), ZN, r), t0 * D2R, t1 * D2R))
                    else:
                        sp_geo.append(Part.ArcOfCircle(Part.Circle(V(cx, cy, 0), ZN, r), t1 * D2R, t0 * D2R))
                x = cx + r * math.cos(t1 * D2R)
                y = cy + r * math.sin(t1 * D2R)
                h = h + sg * sw
            if side == "R":
                ex = max(ex, x - xs0[side])
            else:
                ex = min(ex, x - xs0[side])
        endp[side] = (x, y)
        ext[side] = ex
    if passno == 0:
        xl0 = (2.0 * stepped_profile_center_x - stepped_top_flat_width - ext["R"] - ext["L"]) * 0.5
        xs0["L"] = xl0
        xs0["R"] = xl0 + stepped_top_flat_width
sp_geo.append(Part.LineSegment(V(xs0["L"], stepped_profile_top_y, 0), V(xs0["R"], stepped_profile_top_y, 0)))
sp_geo.append(Part.LineSegment(V(endp["L"][0], endp["L"][1], 0), V(endp["R"][0], endp["R"][1], 0)))
print("stepped flat x", round(xs0["L"], 4), round(xs0["R"], 4), "bottom verticals R L", round(bvs["R"], 4), round(bvs["L"], 4), "envelope width", round(ext["R"] - ext["L"] + stepped_top_flat_width, 4), "given", cavity_profile_overall_width)

# ===== seed socket outer and inner boundaries =====
sock_geo = []
for yT, xTR, wT, xR, xL, yB, lenR, lenL, rTR, rUR, rLR, rTL, rUL, rLL in socket_bounds:
    xTL = xTR - wT
    c1x = xTR
    c1y = yT - rTR
    c3x = xR - rLR
    c3y = yB + rLR
    c2x = xR - rUR
    c2y = c3y + lenR
    dd = math.hypot(c1x - c2x, c1y - c2y)
    phR = math.atan2(c1y - c2y, c1x - c2x) - math.acos((rUR - rTR) / dd)
    d1x = xTL
    d1y = yT - rTL
    d3x = xL + rLL
    d3y = yB + rLL
    d2x = xL + rUL
    d2y = d3y + lenL
    ee = math.hypot(d1x - d2x, d1y - d2y)
    phL = math.atan2(d1y - d2y, d1x - d2x) + math.acos((rUL - rTL) / ee)
    cR = math.cos(phR)
    sR = math.sin(phR)
    cL = math.cos(phL)
    sL = math.sin(phL)
    sock_geo.append(Part.LineSegment(V(xTL, yT, 0), V(xTR, yT, 0)))
    sock_geo.append(Part.ArcOfCircle(Part.Circle(V(c1x, c1y, 0), ZN, rTR), phR, math.pi * 0.5))
    sock_geo.append(Part.LineSegment(V(c1x + rTR * cR, c1y + rTR * sR, 0), V(c2x + rUR * cR, c2y + rUR * sR, 0)))
    sock_geo.append(Part.ArcOfCircle(Part.Circle(V(c2x, c2y, 0), ZN, rUR), 0.0, phR))
    sock_geo.append(Part.LineSegment(V(xR, c3y, 0), V(xR, c2y, 0)))
    sock_geo.append(Part.ArcOfCircle(Part.Circle(V(c3x, c3y, 0), ZN, rLR), -math.pi * 0.5, 0.0))
    sock_geo.append(Part.LineSegment(V(d3x, yB, 0), V(c3x, yB, 0)))
    sock_geo.append(Part.ArcOfCircle(Part.Circle(V(d3x, d3y, 0), ZN, rLL), math.pi, math.pi * 1.5))
    sock_geo.append(Part.LineSegment(V(xL, d3y, 0), V(xL, d2y, 0)))
    sock_geo.append(Part.ArcOfCircle(Part.Circle(V(d2x, d2y, 0), ZN, rUL), phL, math.pi))
    sock_geo.append(Part.LineSegment(V(d1x + rTL * cL, d1y + rTL * sL, 0), V(d2x + rUL * cL, d2y + rUL * sL, 0)))
    sock_geo.append(Part.ArcOfCircle(Part.Circle(V(d1x, d1y, 0), ZN, rTL), math.pi * 0.5, phL))

# ===== constrained rectangles: base, seed rib, seed contact recesses =====
rect_sets = {"base": [(base_x_min, base_y_min, block_length, block_width)],
             "rib": [(rib_left_x_min, rib_y_min, stepped_rib_width, stepped_rib_length)],
             "cav": []}
for qx, qy in cavity_seeds:
    rect_sets["cav"].append((qx, qy, small_cavity_length, small_cavity_width))
rect_geo = {}
rect_cons = {}
for key in rect_sets:
    g = []
    cs = []
    k = 0
    for rx, ry, rw, rh in rect_sets[key]:
        p0 = V(rx, ry, 0)
        p1 = V(rx + rw, ry, 0)
        p2 = V(rx + rw, ry + rh, 0)
        p3 = V(rx, ry + rh, 0)
        g.append(Part.LineSegment(p0, p1))
        g.append(Part.LineSegment(p1, p2))
        g.append(Part.LineSegment(p2, p3))
        g.append(Part.LineSegment(p3, p0))
        g0 = 4 * k
        cs.append(Sketcher.Constraint("Coincident", g0, 2, g0 + 1, 1))
        cs.append(Sketcher.Constraint("Coincident", g0 + 1, 2, g0 + 2, 1))
        cs.append(Sketcher.Constraint("Coincident", g0 + 2, 2, g0 + 3, 1))
        cs.append(Sketcher.Constraint("Coincident", g0 + 3, 2, g0, 1))
        cs.append(Sketcher.Constraint("Horizontal", g0))
        cs.append(Sketcher.Constraint("Horizontal", g0 + 2))
        cs.append(Sketcher.Constraint("Vertical", g0 + 1))
        cs.append(Sketcher.Constraint("Vertical", g0 + 3))
        cs.append(Sketcher.Constraint("DistanceX", g0, 1, g0, 2, rw))
        cs.append(Sketcher.Constraint("DistanceY", g0 + 1, 1, g0 + 1, 2, rh))
        if rx >= 0:
            cs.append(Sketcher.Constraint("DistanceX", -1, 1, g0, 1, rx))
        else:
            cs.append(Sketcher.Constraint("DistanceX", g0, 1, -1, 1, -rx))
        if ry >= 0:
            cs.append(Sketcher.Constraint("DistanceY", -1, 1, g0, 1, ry))
        else:
            cs.append(Sketcher.Constraint("DistanceY", g0, 1, -1, 1, -ry))
        k = k + 1
    rect_geo[key] = g
    rect_cons[key] = cs
print("rib right x via pattern", rib_left_x_min + gap_between_ribs, "given", rib_right_x_min, "recesses", len(cavity_seeds), "given", number_of_small_cavities)

# ===== document and PartDesign body =====
doc = FreeCAD.newDocument("PowerStripSocketBlock")
body = doc.addObject("PartDesign::Body", "Body")
xy_plane = None
for o in doc.Objects:
    ok = o.Name.startswith("XY_Plane")
    if "Role" in o.PropertiesList:
        if o.Role == "XY_Plane":
            ok = True
    if ok and xy_plane is None:
        xy_plane = o

z_wall = block_thickness
z_step = block_thickness + block_extrude_depth
z_rib = z_step + stepped_profile_extrude_depth
geo_map = {"base": rect_geo["base"], "ow": ow_geo, "sp": sp_geo, "rib": rect_geo["rib"],
           "sock": sock_geo, "cav": rect_geo["cav"]}
specs = [
    ("feat", "BaseSketch", 0.0, "base", "PartDesign::Pad", "BasePlate", block_thickness),
    ("feat", "OuterWallSketch", z_wall, "ow", "PartDesign::Pad", "OuterWall", block_extrude_depth),
    ("feat", "SteppedWallSketch", z_step, "sp", "PartDesign::Pad", "SteppedInnerWall", stepped_profile_extrude_depth),
    ("feat", "RibSketch", z_rib, "rib", "PartDesign::Pad", "ReinforcingRib", stepped_rib_height),
    ("pat", "RibPattern", ["ReinforcingRib"], "RibSketch", "H_Axis", gap_between_ribs * (number_of_ribs - 1), number_of_ribs),
    ("feat", "SocketSketch", socket_profile_cut_start_z + stepped_cavity_cut_depth, "sock", "PartDesign::Pocket", "SocketOpening", stepped_cavity_cut_depth),
    ("feat", "ContactSketch", small_cavity_cut_start_z + cavity_cutout_depth, "cav", "PartDesign::Pocket", "ContactRecesses", cavity_cutout_depth),
    ("pat", "SocketModulePattern", ["SocketOpening", "ContactRecesses"], "SocketSketch", "V_Axis", socket_module_pitch * (number_of_socket_modules - 1), number_of_socket_modules)]
feats = {}
sketches = {}
order = []
for s in specs:
    if s[0] == "feat":
        fname = s[5]
        sk = body.newObject("Sketcher::SketchObject", s[1])
        pz = FreeCAD.Placement(V(0, 0, s[2]), FreeCAD.Rotation())
        if xy_plane is not None:
            if "AttachmentSupport" in sk.PropertiesList:
                sk.AttachmentSupport = [(xy_plane, "")]
            else:
                sk.Support = [(xy_plane, "")]
            sk.MapMode = "FlatFace"
            sk.AttachmentOffset = pz
        else:
            sk.Placement = pz
        sk.addGeometry(geo_map[s[3]], False)
        if s[3] in rect_cons:
            sk.addConstraint(rect_cons[s[3]])
        f = body.newObject(s[4], fname)
        f.Profile = sk
        f.Type = "Length"
        f.Length = s[6]
        sk.Visibility = False
        sketches[s[1]] = sk
    else:
        # a pattern is created before its Originals are set, so FreeCAD neither
        # chains it nor moves the tip: link the base feature and set the tip explicitly
        fname = s[1]
        prev_solid = order[-1]
        f = body.newObject("PartDesign::LinearPattern", fname)
        origs = []
        for n in s[2]:
            origs.append(feats[n])
        f.Originals = origs
        f.Direction = (sketches[s[3]], [s[4]])
        if "Mode" in f.PropertiesList:
            f.Mode = "Extent"
        f.Length = s[5]
        f.Occurrences = s[6]
        f.BaseFeature = prev_solid
        body.Tip = f
    feats[fname] = f
    order.append(f)
    doc.recompute()

if body.Tip.Name != order[-1].Name:
    print("tip mismatch, resetting", body.Tip.Name)
    body.Tip = order[-1]
doc.recompute()

grp = []
for o in body.Group:
    grp.append(o.Name)
print("group", grp)
for nm in sketches:
    skx = sketches[nm]
    ws = skx.Shape.Wires
    nc = 0
    for w in ws:
        if w.isClosed():
            nc = nc + 1
    print("sketch", nm, skx.State, "geo", len(skx.Geometry), "cons", len(skx.Constraints), "wires", len(ws), "closed", nc, "z", round(skx.Placement.Base.z, 3))
prev = 0.0
for f in order:
    vol = f.Shape.Volume
    bn = "none"
    if f.BaseFeature is not None:
        bn = f.BaseFeature.Name
    print("feature", f.Name, f.State, "base", bn, "valid", f.Shape.isValid(), "vol", round(vol, 2), "dv", round(vol - prev, 2))
    prev = vol
owb = sketches["OuterWallSketch"].Shape.BoundBox
print("outer wall sketch x", round(owb.XMin, 3), round(owb.XMax, 3), "given", outer_profile_left_side_x, outer_profile_right_side_x, "y", round(owb.YMin, 3), round(owb.YMax, 3), "given", outer_profile_bottom_y, outer_profile_top_y)
shp = body.Shape
bb = shp.BoundBox
print("tip", body.Tip.Name, "body valid", shp.isValid(), "solids", len(shp.Solids), "volume", round(shp.Volume, 2), "faces", len(shp.Faces), "expected about 45220")
print("bbox", round(bb.XMin, 3), round(bb.XMax, 3), round(bb.YMin, 3), round(bb.YMax, 3), round(bb.ZMin, 3), round(bb.ZMax, 3))
doc.saveAs("/app/answer.FCStd")
for zz in [1.6, 5.0, 10.0, 19.5, z_step + 0.5 * stepped_profile_extrude_depth, z_rib + 0.5 * stepped_rib_height]:
    ws = shp.slice(V(0, 0, 1), zz)
    if len(ws) > 0:
        cb = Part.Compound(ws).BoundBox
        print("slice z", round(zz, 3), "wires", len(ws), "x", round(cb.XMin, 3), round(cb.XMax, 3), "y", round(cb.YMin, 3), round(cb.YMax, 3))
    else:
        print("slice z", round(zz, 3), "no wires")
