import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector

doc = FreeCAD.newDocument('FrameBracket')
body = doc.addObject('PartDesign::Body', 'Body')

# ---------------- key parameters in mm ----------------
main_body_thickness = 28.0
main_body_upper_edge_height = 70.5
main_body_upper_shoulder_height = 28.5
main_body_lower_shoulder_height = -43.5
main_body_lower_edge_height = -70.5

main_body_cutout_cross_section_length = 32.0
rectangular_cutout_length = 50.8
main_body_cross_section_length = 26.0
main_body_cross_section_width = 5.0
secondary_body_thickness = 12.0

lug_cross_section_width = 11.0
upper_lug_cross_section_length = 31.8
lower_lug_cross_section_length = 14.4
upper_lug_lower_edge_height = 28.5
lower_lug_lower_edge_height = -57.9

main_body_cutout_cross_section_width = 105.0
main_body_cutout_corner_radius = 3.0
main_body_cutout_depth = 22.0
main_recess_lower_edge_height = -65.5

cutout_depth = 4.0
side_chamfered_cutout_center_x = 1.0
side_chamfered_cutout_center_y = 14.65
side_chamfered_cutout_flat_width = 17.0
side_chamfered_cutout_flat_height = 27.7
side_chamfer_size = 1.0

main_body_extrusion_length = 27.7
small_rectangular_cutout_length = 4.0
cap_baseline_frontward_offset = -10.5
cap_rise = 2.31

rectangular_cutout_width = 6.0
shallow_rectangular_cutout_depth = 1.9
shallow_rectangular_cutout_lower_edge_height = 22.5

cutout_half_width = 8.0
front_window_lower_edge_height = 2.5
front_window_upper_edge_height = 26.5

side_through_hole_diameter = 2.8
side_hole_a_center_x = -7.98
side_hole_a_center_y = -6.5
side_hole_b_center_x = 0.72
side_hole_b_center_y = -41.0

dual_body_through_hole_diameter = 3.0
bottom_hole_pair_center_height = -9.0
bottom_hole_pair_spacing = 15.0

common_cutout_length = 15.0
square_main_body_cutout_depth = 14.0
square_cutout_lower_edge_height = 45.3
short_rectangular_cutout_length = 15.0
short_rectangular_cutout_width = 10.0
short_rectangular_cutout_depth = 14.0
short_cutout_lower_edge_height = -57.9

mounting_hole_diameter = 7.0
hole_cut_depth = 7.5
mounting_hole_column_center_offset = 24.5
mounting_hole_upper_row_center_height = 65.7
mounting_hole_lower_row_center_height = -62.9

triangular_cutout_width = 15.0
triangular_cutout_lower_vertex_height = 60.3

rectangular_cutout_depth = 5.0
repeated_cutout_column_center_offset = 36.0
repeated_cutout_lower_row_center_height = -50.55
repeated_cutout_upper_row_center_height = 39.45

narrow_rectangular_cutout_width = 5.0
top_narrow_cutout_lower_edge_height = 62.5

# Frame: X left to right, Y from front broad face (negative) to rear broad face (positive), Z upward.
T = main_body_thickness
HT = T * 0.5
HW = main_body_cutout_cross_section_length
SW = rectangular_cutout_length * 0.5
LX = HW + lug_cross_section_width
ZT = main_body_upper_edge_height
ZU = main_body_upper_shoulder_height
ZL = main_body_lower_shoulder_height
ZB = main_body_lower_edge_height

# sketch plane orientations: local x, local y, normal
ROT = {
    'front': FreeCAD.Rotation(0.0, 0.0, 90.0),
    'rear': FreeCAD.Rotation(180.0, 0.0, 90.0),
    'right': FreeCAD.Rotation(90.0, 0.0, 90.0),
    'left': FreeCAD.Rotation(-90.0, 0.0, 90.0),
    'bottom': FreeCAD.Rotation(0.0, 0.0, 180.0),
}
EXP = {
    'front': [(1, 0, 0), (0, 0, 1), (0, -1, 0)],
    'rear': [(-1, 0, 0), (0, 0, 1), (0, 1, 0)],
    'right': [(0, 1, 0), (0, 0, 1), (1, 0, 0)],
    'left': [(0, -1, 0), (0, 0, 1), (-1, 0, 0)],
    'bottom': [(1, 0, 0), (0, -1, 0), (0, 0, -1)],
}
# natural in-plane coords: front and rear use (X, Z); right and left use (Y, Z); bottom uses (X, Y)
SGN = {'front': (1.0, 1.0), 'rear': (-1.0, 1.0), 'right': (1.0, 1.0), 'left': (-1.0, 1.0), 'bottom': (1.0, -1.0)}
NAX = {'front': 1, 'rear': 1, 'right': 0, 'left': 0, 'bottom': 2}

for key in ['front', 'rear', 'right', 'left', 'bottom']:
    e = EXP[key]
    ex = V(e[0][0], e[0][1], e[0][2])
    ey = V(e[1][0], e[1][1], e[1][2])
    ez = V(e[2][0], e[2][1], e[2][2])
    r0 = ROT[key]
    err = (r0.multVec(V(1, 0, 0)) - ex).Length + (r0.multVec(V(0, 1, 0)) - ey).Length + (r0.multVec(V(0, 0, 1)) - ez).Length
    if err > 1e-6:
        mtx = FreeCAD.Matrix(ex.x, ey.x, ez.x, 0.0, ex.y, ey.y, ez.y, 0.0, ex.z, ey.z, ez.z, 0.0, 0.0, 0.0, 0.0, 1.0)
        ROT[key] = FreeCAD.Placement(mtx).Rotation
        print('ROTATION_FALLBACK', key, err)

feats = []

# 1 main frame: crosspiece, stem, foot
frame_pts = [(-HW, ZB), (HW, ZB), (HW, ZL), (SW, ZL), (SW, ZU), (HW, ZU), (HW, ZT), (-HW, ZT), (-HW, ZU), (-SW, ZU), (-SW, ZL), (-HW, ZL)]
feats.append({'name': 'MainFrame', 'op': 'pad', 'plane': 'front', 'off': HT, 'mode': 'Length', 'len': T, 'shapes': [['poly', frame_pts]]})

# 2 side lugs
lug_shapes = []
for s in [1.0, -1.0]:
    xa = min(s * HW, s * LX)
    xb = max(s * HW, s * LX)
    lug_shapes.append(['rect', xa, xb, upper_lug_lower_edge_height, round(upper_lug_lower_edge_height + upper_lug_cross_section_length, 6)])
    lug_shapes.append(['rect', xa, xb, lower_lug_lower_edge_height, round(lower_lug_lower_edge_height + lower_lug_cross_section_length, 6)])
feats.append({'name': 'SideLugs', 'op': 'pad', 'plane': 'front', 'off': HT, 'mode': 'Length', 'len': T, 'shapes': lug_shapes})

# 3 rounded rear recess
rhl = main_body_cutout_cross_section_length * 0.5
feats.append({'name': 'RearRoundedRecess', 'op': 'pocket', 'plane': 'rear', 'off': HT, 'mode': 'Length', 'len': main_body_cutout_depth,
              'shapes': [['rrect', -rhl, rhl, main_recess_lower_edge_height, round(main_recess_lower_edge_height + main_body_cutout_cross_section_width, 6), main_body_cutout_corner_radius]]})

# 4 chamfered side openings on stem side faces (Y measured toward rear)
oy0 = round(side_chamfered_cutout_center_x - side_chamfered_cutout_flat_width * 0.5, 6)
oy1 = round(side_chamfered_cutout_center_x + side_chamfered_cutout_flat_width * 0.5, 6)
oz0 = round(side_chamfered_cutout_center_y - side_chamfered_cutout_flat_height * 0.5, 6)
oz1 = round(side_chamfered_cutout_center_y + side_chamfered_cutout_flat_height * 0.5, 6)
feats.append({'name': 'RightSideOpening', 'op': 'pocket', 'plane': 'right', 'off': SW, 'mode': 'Length', 'len': cutout_depth,
              'shapes': [['chrect', oy0, oy1, oz0, oz1, side_chamfer_size]]})
feats.append({'name': 'LeftSideOpening', 'op': 'pocket', 'plane': 'left', 'off': -SW, 'mode': 'Length', 'len': cutout_depth,
              'shapes': [['chrect', oy0, oy1, oz0, oz1, side_chamfer_size]]})

# 5 triangular ribs hanging from the crosspiece underside (frontward offset f maps to Y = -f)
rib_base_y = round(-cap_baseline_frontward_offset, 6)
rib_tip_y = round(-(cap_baseline_frontward_offset + cap_rise), 6)
rib_w = small_rectangular_cutout_length
rib_left = [(-SW, rib_base_y), (round(-SW + rib_w, 6), rib_base_y), (round(-SW + rib_w, 6), rib_tip_y)]
rib_right = [(SW, rib_base_y), (round(SW - rib_w, 6), rib_base_y), (round(SW - rib_w, 6), rib_tip_y)]
feats.append({'name': 'ShoulderRibs', 'op': 'pad', 'plane': 'bottom', 'off': ZU, 'mode': 'Length', 'len': main_body_extrusion_length,
              'shapes': [['poly', rib_left], ['poly', rib_right]]})

# 6 shallow rear recess
feats.append({'name': 'ShallowRearRecess', 'op': 'pocket', 'plane': 'rear', 'off': HT, 'mode': 'Length', 'len': shallow_rectangular_cutout_depth,
              'shapes': [['rect', -SW, SW, shallow_rectangular_cutout_lower_edge_height, round(shallow_rectangular_cutout_lower_edge_height + rectangular_cutout_width, 6)]]})

# 7 front window through the recess front wall
feats.append({'name': 'FrontWindow', 'op': 'pocket', 'plane': 'front', 'off': -HT, 'mode': 'ThroughAll', 'len': 0.0,
              'shapes': [['rect', -cutout_half_width, cutout_half_width, front_window_lower_edge_height, front_window_upper_edge_height]]})

# 8 small through holes from the left stem face (center_x measured toward front)
shr = side_through_hole_diameter * 0.5
feats.append({'name': 'LeftSideHoles', 'op': 'pocket', 'plane': 'left', 'off': -SW, 'mode': 'ThroughAll', 'len': 0.0,
              'shapes': [['circle', -side_hole_a_center_x, side_hole_a_center_y, shr], ['circle', -side_hole_b_center_x, side_hole_b_center_y, shr]]})

# 9 secondary lower pad on the rear face
sphl = main_body_cross_section_length * 0.5
feats.append({'name': 'SecondaryPad', 'op': 'pad', 'plane': 'rear', 'off': HT, 'mode': 'Length', 'len': secondary_body_thickness,
              'shapes': [['rect', -sphl, sphl, ZB, round(ZB + main_body_cross_section_width, 6)]]})

# 10 bottom through holes (offsets measured toward front)
bhr = dual_body_through_hole_diameter * 0.5
bf1 = round(bottom_hole_pair_center_height - bottom_hole_pair_spacing * 0.5, 6)
bf2 = round(bottom_hole_pair_center_height + bottom_hole_pair_spacing * 0.5, 6)
feats.append({'name': 'BottomHoles', 'op': 'pocket', 'plane': 'bottom', 'off': ZB, 'mode': 'ThroughAll', 'len': 0.0,
              'shapes': [['circle', 0.0, -bf1, bhr], ['circle', 0.0, -bf2, bhr]]})

# 11 lug side openings registered to the front edge
sq_rect = ['rect', -HT, round(-HT + common_cutout_length, 6), square_cutout_lower_edge_height, round(square_cutout_lower_edge_height + common_cutout_length, 6)]
lo_rect = ['rect', -HT, round(-HT + short_rectangular_cutout_length, 6), short_cutout_lower_edge_height, round(short_cutout_lower_edge_height + short_rectangular_cutout_width, 6)]
feats.append({'name': 'RightSquareOpening', 'op': 'pocket', 'plane': 'right', 'off': LX, 'mode': 'Length', 'len': square_main_body_cutout_depth, 'shapes': [sq_rect]})
feats.append({'name': 'LeftSquareOpening', 'op': 'pocket', 'plane': 'left', 'off': -LX, 'mode': 'Length', 'len': square_main_body_cutout_depth, 'shapes': [sq_rect]})
feats.append({'name': 'RightLowerOpening', 'op': 'pocket', 'plane': 'right', 'off': LX, 'mode': 'Length', 'len': short_rectangular_cutout_depth, 'shapes': [lo_rect]})
feats.append({'name': 'LeftLowerOpening', 'op': 'pocket', 'plane': 'left', 'off': -LX, 'mode': 'Length', 'len': short_rectangular_cutout_depth, 'shapes': [lo_rect]})

# 12 blind mounting holes from the rear face
mhr = mounting_hole_diameter * 0.5
mh_shapes = []
for zz in [mounting_hole_upper_row_center_height, mounting_hole_lower_row_center_height]:
    for xx in [-mounting_hole_column_center_offset, mounting_hole_column_center_offset]:
        mh_shapes.append(['circle', xx, zz, mhr])
feats.append({'name': 'MountingHoles', 'op': 'pocket', 'plane': 'rear', 'off': HT, 'mode': 'Length', 'len': hole_cut_depth, 'shapes': mh_shapes})

# 13 triangular through cut across the top front edge
tri_pts = [(-HT, ZT), (round(-HT + triangular_cutout_width, 6), ZT), (-HT, triangular_cutout_lower_vertex_height)]
feats.append({'name': 'TopTriangleCut', 'op': 'pocket', 'plane': 'left', 'off': -HW, 'mode': 'ThroughAll', 'len': 0.0, 'shapes': [['poly', tri_pts]]})

# 14 small blind pockets on the rear faces of the lugs
pk_hl = small_rectangular_cutout_length * 0.5
pk_hw = short_rectangular_cutout_width * 0.5
pk_shapes = []
for zc in [repeated_cutout_upper_row_center_height, repeated_cutout_lower_row_center_height]:
    for xc in [-repeated_cutout_column_center_offset, repeated_cutout_column_center_offset]:
        pk_shapes.append(['rect', round(xc - pk_hl, 6), round(xc + pk_hl, 6), round(zc - pk_hw, 6), round(zc + pk_hw, 6)])
feats.append({'name': 'LugRearPockets', 'op': 'pocket', 'plane': 'rear', 'off': HT, 'mode': 'Length', 'len': rectangular_cutout_depth, 'shapes': pk_shapes})

# 15 narrow through slot in the upper crosspiece
ns_hl = common_cutout_length * 0.5
feats.append({'name': 'TopNarrowSlot', 'op': 'pocket', 'plane': 'front', 'off': -HT, 'mode': 'ThroughAll', 'len': 0.0,
              'shapes': [['rect', -ns_hl, ns_hl, top_narrow_cutout_lower_edge_height, round(top_narrow_cutout_lower_edge_height + narrow_rectangular_cutout_width, 6)]]})

made = []
for fs in feats:
    pl = fs['plane']
    su = SGN[pl][0]
    sv = SGN[pl][1]
    if NAX[pl] == 0:
        base = V(fs['off'], 0, 0)
    elif NAX[pl] == 1:
        base = V(0, fs['off'], 0)
    else:
        base = V(0, 0, fs['off'])
    sk = body.newObject('Sketcher::SketchObject', fs['name'] + 'Sketch')
    sk.Placement = FreeCAD.Placement(base, ROT[pl])
    for shp in fs['shapes']:
        kind = shp[0]
        if kind == 'circle':
            gid = sk.addGeometry(Part.Circle(V(su * shp[1], sv * shp[2], 0), V(0, 0, 1), shp[3]), False)
            sk.addConstraint(Sketcher.Constraint('Diameter', gid, 2.0 * shp[3]))
        elif kind == 'rrect':
            ua = su * shp[1]
            ub = su * shp[2]
            va = sv * shp[3]
            vb = sv * shp[4]
            u0 = min(ua, ub)
            u1 = max(ua, ub)
            v0 = min(va, vb)
            v1 = max(va, vb)
            rr = shp[5]
            nz = V(0, 0, 1)
            gl = []
            gl.append(Part.LineSegment(V(u0 + rr, v0, 0), V(u1 - rr, v0, 0)))
            gl.append(Part.ArcOfCircle(Part.Circle(V(u1 - rr, v0 + rr, 0), nz, rr), 1.5 * math.pi, 2.0 * math.pi))
            gl.append(Part.LineSegment(V(u1, v0 + rr, 0), V(u1, v1 - rr, 0)))
            gl.append(Part.ArcOfCircle(Part.Circle(V(u1 - rr, v1 - rr, 0), nz, rr), 0.0, 0.5 * math.pi))
            gl.append(Part.LineSegment(V(u1 - rr, v1, 0), V(u0 + rr, v1, 0)))
            gl.append(Part.ArcOfCircle(Part.Circle(V(u0 + rr, v1 - rr, 0), nz, rr), 0.5 * math.pi, math.pi))
            gl.append(Part.LineSegment(V(u0, v1 - rr, 0), V(u0, v0 + rr, 0)))
            gl.append(Part.ArcOfCircle(Part.Circle(V(u0 + rr, v0 + rr, 0), nz, rr), math.pi, 1.5 * math.pi))
            ids = []
            for gg in gl:
                ids.append(sk.addGeometry(gg, False))
            for i in range(8):
                sk.addConstraint(Sketcher.Constraint('Coincident', ids[i], 2, ids[(i + 1) % 8], 1))
            sk.addConstraint(Sketcher.Constraint('Horizontal', ids[0]))
            sk.addConstraint(Sketcher.Constraint('Vertical', ids[2]))
            sk.addConstraint(Sketcher.Constraint('Horizontal', ids[4]))
            sk.addConstraint(Sketcher.Constraint('Vertical', ids[6]))
            for k in [1, 3, 5, 7]:
                sk.addConstraint(Sketcher.Constraint('Radius', ids[k], rr))
        else:
            pts = []
            if kind == 'poly':
                pts = shp[1]
            elif kind == 'rect':
                pts = [(shp[1], shp[3]), (shp[2], shp[3]), (shp[2], shp[4]), (shp[1], shp[4])]
            else:
                a0 = shp[1]
                a1 = shp[2]
                b0 = shp[3]
                b1 = shp[4]
                c = shp[5]
                pts = [(a0 + c, b0), (a1 - c, b0), (a1, b0 + c), (a1, b1 - c), (a1 - c, b1), (a0 + c, b1), (a0, b1 - c), (a0, b0 + c)]
            loc = []
            for p in pts:
                loc.append((su * p[0], sv * p[1]))
            n = len(loc)
            ids = []
            for i in range(n):
                pa = loc[i]
                pb = loc[(i + 1) % n]
                ids.append(sk.addGeometry(Part.LineSegment(V(pa[0], pa[1], 0), V(pb[0], pb[1], 0)), False))
            for i in range(n):
                sk.addConstraint(Sketcher.Constraint('Coincident', ids[i], 2, ids[(i + 1) % n], 1))
            for i in range(n):
                pa = loc[i]
                pb = loc[(i + 1) % n]
                if abs(pa[1] - pb[1]) < 1e-9:
                    sk.addConstraint(Sketcher.Constraint('Horizontal', ids[i]))
                elif abs(pa[0] - pb[0]) < 1e-9:
                    sk.addConstraint(Sketcher.Constraint('Vertical', ids[i]))
            if kind == 'rect':
                sk.addConstraint(Sketcher.Constraint('Distance', ids[0], abs(shp[2] - shp[1])))
                sk.addConstraint(Sketcher.Constraint('Distance', ids[1], abs(shp[4] - shp[3])))
    if fs['op'] == 'pad':
        ft = body.newObject('PartDesign::Pad', fs['name'])
    else:
        ft = body.newObject('PartDesign::Pocket', fs['name'])
    ft.Profile = sk
    ft.Type = fs['mode']
    if fs['mode'] == 'Length':
        ft.Length = fs['len']
    ft.Refine = True
    made.append(ft)

doc.recompute()
doc.saveAs('/app/answer.FCStd')

# ---------------- diagnostics ----------------
print('VERSION', FreeCAD.Version()[0], FreeCAD.Version()[1])
for ft in made:
    fv = -1.0
    if not ft.Shape.isNull():
        fv = ft.Shape.Volume
    print('FEATURE', ft.Name, ft.State, round(fv, 3))
fin = body.Shape
if not fin.isNull():
    print('FINAL solids', len(fin.Solids), 'valid', fin.isValid(), 'volume', round(fin.Volume, 3), 'faces', len(fin.Faces))
    bb = fin.BoundBox
    print('BBOX', round(bb.XMin, 3), round(bb.XMax, 3), round(bb.YMin, 3), round(bb.YMax, 3), round(bb.ZMin, 3), round(bb.ZMax, 3))
    checks = [
        ['stem_wall_solid', (20.0, 0.0, -20.0), True],
        ['rear_recess_void', (0.0, 5.0, -20.0), False],
        ['recess_front_wall_solid', (0.0, -11.0, -20.0), True],
        ['front_window_void', (0.0, -11.0, 15.0), False],
        ['right_side_opening_void', (24.5, 0.0, 15.0), False],
        ['left_side_opening_void', (-24.5, 0.0, 15.0), False],
        ['right_rib_solid', (21.6, 9.3, 15.0), True],
        ['left_rib_solid', (-21.6, 9.3, 15.0), True],
        ['rib_open_corner_void', (25.0, 9.3, 15.0), False],
        ['shallow_recess_void', (20.0, 13.0, 25.0), False],
        ['below_shallow_solid', (20.0, 11.0, 25.0), True],
        ['stem_side_gap_void', (28.0, 0.0, 0.0), False],
        ['upper_lug_solid', (40.0, 5.0, 50.0), True],
        ['square_opening_void', (40.0, -5.0, 50.0), False],
        ['square_into_crosspiece_void', (30.0, -5.0, 50.0), False],
        ['left_lower_opening_void', (-40.0, -5.0, -52.0), False],
        ['left_lower_lug_solid', (-40.0, 5.0, -52.0), True],
        ['lug_pocket_void', (36.0, 12.0, 39.45), False],
        ['lug_pocket_floor_solid', (36.0, 8.0, 39.45), True],
        ['mount_hole_void', (24.5, 10.0, 65.7), False],
        ['mount_hole_floor_solid', (24.5, 5.0, 65.7), True],
        ['mount_hole_lower_void', (-24.5, 10.0, -62.9), False],
        ['secondary_pad_solid', (8.0, 20.0, -68.0), True],
        ['pad_hole_void', (0.0, 16.5, -68.0), False],
        ['floor_hole_void', (0.0, 1.5, -68.0), False],
        ['floor_solid', (5.0, 1.5, -68.0), True],
        ['top_bevel_void', (0.0, -12.0, 69.0), False],
        ['behind_bevel_solid', (10.0, 8.0, 69.0), True],
        ['narrow_slot_void', (0.0, 8.0, 65.0), False],
        ['side_hole_a_left_void', (-20.0, 7.98, -6.5), False],
        ['side_hole_a_right_void', (20.0, 7.98, -6.5), False],
        ['side_hole_b_left_void', (-20.0, -0.72, -41.0), False],
        ['bottom_hole_top_void', (0.0, 1.5, 50.0), False],
    ]
    nbad = 0
    for ck in checks:
        pt = V(ck[1][0], ck[1][1], ck[1][2])
        ins = fin.isInside(pt, 1e-6, True)
        if ins == ck[2]:
            print('CHECK', ck[0], 'OK')
        else:
            nbad = nbad + 1
            print('CHECK', ck[0], 'MISMATCH inside', ins)
    print('CHECK_MISMATCHES', nbad)
else:
    print('FINAL shape is null')
