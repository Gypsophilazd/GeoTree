import FreeCAD, Part, Sketcher, math

print('FC', FreeCAD.Version()[0], FreeCAD.Version()[1])

doc = FreeCAD.newDocument('SlottedExtrusion')

# ---------------- public parameters ----------------
extrusion_length = 1040.0
extrusion_axis_start_offset = -520.0
cross_section_half_width = 15.0
cross_section_half_height = 30.0
number_of_t_slots = 6
t_slot_opening_width = 9.0
t_slot_lobed_arc_angle_1 = 54.1331978
t_slot_lobed_arc_angle_2 = 125.8668022
t_slot_lobed_arc_angle_3 = 144.1331978
t_slot_lobed_arc_angle_4 = -144.1331978
t_slot_lobed_arc_angle_5 = -125.8668022
t_slot_lobed_arc_angle_6 = -54.1331978
t_slot_lobed_arc_angle_7 = -35.8668022
t_slot_lobed_arc_angle_8 = 35.8668022
t_slot_lobed_arc_center_offset_1 = -3.43
t_slot_lobed_arc_center_offset_2 = 18.43
t_slot_lobed_arc_center_offset_3 = 11.57
t_slot_lobed_arc_center_offset_4 = 3.43
t_slot_lobed_arc_center_offset_5 = -18.43
t_slot_lobed_arc_center_offset_6 = -11.57
t_slot_primary_arc_radius = 3.15
t_slot_fillet_radius = 1.0
profile_wall_step = 0.5
t_slot_fillet_angle_increment = 15.0
t_slot_boundary_step_value_4 = 4.59
t_slot_boundary_step_value_5 = 9.91
t_slot_boundary_step_value_8 = 9.77
t_slot_boundary_step_value_9 = 10.27
t_slot_boundary_step_value_10 = 19.59
t_slot_boundary_step_value_11 = 29.5
t_slot_boundary_step_value_12 = 24.91
central_channel_half_width = 13.0
central_channel_half_height = 9.0
central_channel_transition_x_offset_1 = -9.23
central_channel_transition_x_offset_2 = -4.73
central_channel_transition_x_offset_3 = 4.73
central_channel_transition_x_offset_4 = 9.23
corner_screw_port_diameter = 4.2
number_of_corner_screw_ports = 4
corner_screw_port_center_x_offset = 11.5
corner_screw_port_center_y_offset = 26.5
perimeter_corner_fillet_arc_radius = 1.5
perimeter_corner_fillet_central_angle = 90.0

# ---------------- derived values ----------------
W = cross_section_half_width
H = cross_section_half_height
s = profile_wall_step
m = 0.5 * t_slot_opening_width
lip = 4.0 * s
chamber_half = central_channel_half_width - m
ext = 1.5
z_top = extrusion_axis_start_offset + extrusion_length

# Envelope: rounded rectangle, quarter-round tangent corners
rc = perimeter_corner_fillet_arc_radius
ca = perimeter_corner_fillet_central_angle
env_loop = [
    ('A', W - rc, -H + rc, rc, -ca, 0.0),
    ('A', W - rc, H - rc, rc, 0.0, ca),
    ('A', -W + rc, H - rc, rc, ca, 2.0 * ca),
    ('A', -W + rc, -H + rc, rc, 2.0 * ca, 3.0 * ca),
]

# Top seed T-slot: right half chain (mouth chamfer, lip, chamber, diagonal return, V neck), mirrored about Y
top_neck_y = H - central_channel_half_height
top_right = [
    (m - s + ext, t_slot_boundary_step_value_11 + ext),
    (m - s, t_slot_boundary_step_value_11),
    (m - s, H - lip),
    (chamber_half, H - lip),
    (chamber_half, t_slot_boundary_step_value_12),
    (t_slot_boundary_step_value_4, top_neck_y),
    (s, top_neck_y),
]
top_loop = []
for p in top_right:
    top_loop.append(p)
top_loop.append((0.0, top_neck_y - s))
for p in top_right[::-1]:
    top_loop.append((-p[0], p[1]))

# Upper-right seed T-slot on the long side, centred at y = cross_section_half_width
yc = W
side_y_top = H - 0.5 * central_channel_half_width
side_y_bot = 0.5 * central_channel_half_width
neck_x = 0.5 * central_channel_half_width - s
side_loop = [
    (W - s + ext, yc + m - s + ext),
    (W - s, yc + m - s),
    (W - lip, yc + m - s),
    (central_channel_half_width, side_y_top),
    (t_slot_boundary_step_value_5, side_y_top),
    (neck_x, t_slot_boundary_step_value_10),
    (neck_x, yc + s),
    (neck_x - s, yc),
    (neck_x, yc - s),
    (neck_x, t_slot_boundary_step_value_9),
    (t_slot_boundary_step_value_8, side_y_bot),
    (central_channel_half_width, side_y_bot),
    (W - lip, yc - m + s),
    (W - s, yc - m + s),
    (W - s + ext, yc - m + s - ext),
]

slot_loops = []
for ms in [(top_loop, 1.0, 1.0), (top_loop, 1.0, -1.0), (side_loop, 1.0, 1.0), (side_loop, 1.0, -1.0), (side_loop, -1.0, 1.0), (side_loop, -1.0, -1.0)]:
    lp = []
    for p in ms[0]:
        lp.append(('P', ms[1] * p[0], ms[2] * p[1]))
    slot_loops.append(lp)

# Central polygonal channel
cw = central_channel_half_width
chh = central_channel_half_height
cc_pts = [
    (cw, -m), (cw, m),
    (central_channel_transition_x_offset_4, m),
    (central_channel_transition_x_offset_3, chh),
    (central_channel_transition_x_offset_2, chh),
    (central_channel_transition_x_offset_1, m),
    (-cw, m), (-cw, -m),
    (central_channel_transition_x_offset_1, -m),
    (central_channel_transition_x_offset_2, -chh),
    (central_channel_transition_x_offset_3, -chh),
    (central_channel_transition_x_offset_4, -m),
]
cc_loop = []
for p in cc_pts:
    cc_loop.append(('P', p[0], p[1]))

# Corner screw ports
port_r = 0.5 * corner_screw_port_diameter
port_circles = []
for sx in [1.0, -1.0]:
    for sy in [1.0, -1.0]:
        port_circles.append((sx * corner_screw_port_center_x_offset, sy * corner_screw_port_center_y_offset, port_r))

# Lobed relief channels: right, top, left, bottom lobes with diagonal corner arcs
lobe_spans = [
    (t_slot_lobed_arc_angle_7, t_slot_lobed_arc_angle_8),
    (t_slot_lobed_arc_angle_1, t_slot_lobed_arc_angle_2),
    (t_slot_lobed_arc_angle_3, t_slot_lobed_arc_angle_4 + 360.0),
    (t_slot_lobed_arc_angle_5, t_slot_lobed_arc_angle_6),
]
relief_specs = [
    (W, [(t_slot_lobed_arc_center_offset_4, t_slot_lobed_arc_center_offset_2),
         (t_slot_lobed_arc_center_offset_1, t_slot_lobed_arc_center_offset_2),
         (t_slot_lobed_arc_center_offset_1, t_slot_lobed_arc_center_offset_3),
         (t_slot_lobed_arc_center_offset_4, t_slot_lobed_arc_center_offset_3)]),
    (-W, [(t_slot_lobed_arc_center_offset_4, t_slot_lobed_arc_center_offset_6),
          (t_slot_lobed_arc_center_offset_1, t_slot_lobed_arc_center_offset_6),
          (t_slot_lobed_arc_center_offset_1, t_slot_lobed_arc_center_offset_5),
          (t_slot_lobed_arc_center_offset_4, t_slot_lobed_arc_center_offset_5)]),
]
relief_loops = []
for rs in relief_specs:
    lp = []
    for q in range(4):
        lp.append(('A', 0.0, rs[0], t_slot_primary_arc_radius, lobe_spans[q][0], lobe_spans[q][1]))
        fc = rs[1][q]
        lp.append(('A', fc[0], fc[1], t_slot_fillet_radius, 90.0 * q + t_slot_fillet_angle_increment, 90.0 * q + 90.0 - t_slot_fillet_angle_increment))
    relief_loops.append(lp)

# ---------------- PartDesign body ----------------
body = doc.addObject('PartDesign::Body', 'SlottedExtrusionBody')
xy_plane = None
for f in body.Origin.OriginFeatures:
    role = ''
    if 'Role' in f.PropertiesList:
        role = f.Role
    if xy_plane is None and (role == 'XY_Plane' or f.Name.startswith('XY_Plane') or f.Label.startswith('XY_Plane')):
        xy_plane = f
print('XY plane found', xy_plane is not None)

specs = [
    {'sk': 'ProfileEnvelopeSketch', 'ft': 'ProfileEnvelopePad', 'kind': 'Pad', 'z': extrusion_axis_start_offset, 'loops': [env_loop], 'circles': []},
    {'sk': 'TSlotSketch', 'ft': 'TSlotPocket', 'kind': 'Pocket', 'z': z_top, 'loops': slot_loops, 'circles': []},
    {'sk': 'CornerScrewPortSketch', 'ft': 'CornerScrewPortPocket', 'kind': 'Pocket', 'z': z_top, 'loops': [], 'circles': port_circles},
    {'sk': 'CentralChannelSketch', 'ft': 'CentralChannelPocket', 'kind': 'Pocket', 'z': z_top, 'loops': [cc_loop], 'circles': []},
    {'sk': 'LobedReliefChannelSketch', 'ft': 'LobedReliefChannelPocket', 'kind': 'Pocket', 'z': z_top, 'loops': relief_loops, 'circles': []},
]

made = []
for spec in specs:
    sk = body.newObject('Sketcher::SketchObject', spec['sk'])
    pl = FreeCAD.Placement(FreeCAD.Vector(0, 0, spec['z']), FreeCAD.Rotation())
    if xy_plane is not None:
        if 'AttachmentSupport' in sk.PropertiesList:
            sk.AttachmentSupport = [(xy_plane, '')]
        else:
            sk.Support = [(xy_plane, '')]
        sk.MapMode = 'FlatFace'
        sk.AttachmentOffset = pl
    else:
        sk.Placement = pl
    cons = []
    for loop in spec['loops']:
        nodes = []
        for nd in loop:
            if nd[0] == 'A':
                arc = Part.ArcOfCircle(Part.Circle(FreeCAD.Vector(nd[1], nd[2], 0), FreeCAD.Vector(0, 0, 1), nd[3]), math.radians(nd[4]), math.radians(nd[5]))
                gi = sk.addGeometry(arc, False)
                cons.append(Sketcher.Constraint('Radius', gi, nd[3]))
                nodes.append({'arc': True, 'gi': gi, 'pin': arc.StartPoint, 'pout': arc.EndPoint})
            else:
                pv = FreeCAD.Vector(nd[1], nd[2], 0)
                nodes.append({'arc': False, 'gi': -1, 'pin': pv, 'pout': pv})
        n = len(nodes)
        lines = []
        for i in range(n):
            pa = nodes[i]['pout']
            pb = nodes[(i + 1) % n]['pin']
            li = sk.addGeometry(Part.LineSegment(pa, pb), False)
            lines.append(li)
            if abs(pa.y - pb.y) < 1e-9:
                cons.append(Sketcher.Constraint('Horizontal', li))
            elif abs(pa.x - pb.x) < 1e-9:
                cons.append(Sketcher.Constraint('Vertical', li))
        for i in range(n):
            li = lines[i]
            if nodes[i]['arc']:
                cons.append(Sketcher.Constraint('Coincident', nodes[i]['gi'], 2, li, 1))
            else:
                cons.append(Sketcher.Constraint('Coincident', lines[(i - 1) % n], 2, li, 1))
            nx = nodes[(i + 1) % n]
            if nx['arc']:
                cons.append(Sketcher.Constraint('Coincident', li, 2, nx['gi'], 1))
    for c in spec['circles']:
        gi = sk.addGeometry(Part.Circle(FreeCAD.Vector(c[0], c[1], 0), FreeCAD.Vector(0, 0, 1), c[2]), False)
        cons.append(Sketcher.Constraint('Diameter', gi, 2.0 * c[2]))
        if c[0] >= 0:
            cons.append(Sketcher.Constraint('DistanceX', -1, 1, gi, 3, c[0]))
        else:
            cons.append(Sketcher.Constraint('DistanceX', gi, 3, -1, 1, -c[0]))
        if c[1] >= 0:
            cons.append(Sketcher.Constraint('DistanceY', -1, 1, gi, 3, c[1]))
        else:
            cons.append(Sketcher.Constraint('DistanceY', gi, 3, -1, 1, -c[1]))
    if len(cons) > 0:
        sk.addConstraint(cons)
    if spec['kind'] == 'Pad':
        ft = body.newObject('PartDesign::Pad', spec['ft'])
        ft.Profile = sk
        ft.Length = extrusion_length
    else:
        ft = body.newObject('PartDesign::Pocket', spec['ft'])
        ft.Profile = sk
        if 'ThroughAll' in ft.getEnumerationsOfProperty('Type'):
            ft.Type = 'ThroughAll'
        else:
            ft.Length = extrusion_length + 10.0
    made.append((sk, ft))

doc.recompute()
doc.saveAs("/app/answer.FCStd")

# ---------------- diagnostics ----------------
for o in doc.Objects:
    if 'Invalid' in o.State or 'Error' in o.State:
        print('PROBLEM', o.Name, o.State)
for pr in made:
    fv = -1.0
    if not pr[1].Shape.isNull():
        fv = pr[1].Shape.Volume
    print('FEATURE', pr[0].Name, 'sketch_ok', pr[0].isValid(), 'wires', len(pr[0].Shape.Wires), 'geo', len(pr[0].Geometry), 'cons', len(pr[0].Constraints), pr[1].Name, 'ok', pr[1].isValid(), 'vol', round(fv, 3))
shp = body.Shape
if shp.isNull():
    print('BODY SHAPE NULL')
else:
    bb = shp.BoundBox
    print('SOLIDS', len(shp.Solids), 'VALID', shp.isValid(), 'VOLUME', round(shp.Volume, 3), 'XSEC_AREA', round(shp.Volume / extrusion_length, 4), 'FACES', len(shp.Faces))
    print('BBOX', round(bb.XMin, 4), round(bb.XMax, 4), round(bb.YMin, 4), round(bb.YMax, 4), round(bb.ZMin, 4), round(bb.ZMax, 4))
print('EXPECTED_XSEC_AREA approx 575.879 EXPECTED_VOLUME approx 598914')
print('TIP', body.Tip.Name)
