import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
doc = FreeCAD.newDocument('FlangedHubMotor')
body = doc.addObject('PartDesign::Body', 'Body')

xy_plane = None
for feat in body.Origin.OriginFeatures:
    if feat.Role == 'XY_Plane':
        xy_plane = feat

# ---------------- parameters (mm, degrees) ----------------
left_axial_tip = -11.75
right_axial_tip = 188.25
shaft_radius = 6.0
shaft_shoulder_radius = 10.0
left_shaft_shoulder_axial_station = 28.25
left_collar_inner_axial_station = 30.75
left_collar_base_radius = 26.58
left_collar_lip_radius = 27.08
left_collar_lip_end_axial_station = 34.25
left_collar_outer_axial_station = 35.25
left_collar_outer_radius = 36.15
left_taper_start_axial_station = 35.40
left_taper_start_radius = 36.50
left_taper_end_axial_station = 46.75
left_taper_end_radius = 47.85
left_housing_neck_radius = 57.0
left_flange_outer_face_axial_station = 54.75
left_flange_inner_face_axial_station = 59.75
housing_left_axial_station = 60.75
housing_right_axial_station = 101.75
right_flange_inner_face_axial_station = 102.75
right_flange_outer_face_axial_station = 107.75
housing_outer_radius = 60.0
flange_outer_radius = 69.5
housing_end_transition_fillet_radius = 3.0
flange_shoulder_fillet_radius = 1.0
flange_outer_corner_fillet_radius = 2.0
flange_inner_corner_fillet_radius = 0.5
right_housing_neck_axial_station = 115.75
right_housing_neck_inner_radius = 22.0
right_housing_neck_outer_radius = 57.0
right_taper_end_axial_station = 117.27
right_taper_end_radius = 20.0
right_land_start_axial_station = 118.75
right_bearing_shoulder_axial_station = 127.75
right_bearing_shoulder_radius = 17.0
right_shaft_shoulder_axial_station = 155.75
number_of_mounting_holes = 18
mounting_hole_diameter = 2.6
mounting_bolt_circle_radius = 63.25
right_cutout_width = 2.0
right_cutout_height = 10.28
right_cutout_lower_transverse_coordinate = -5.14
right_cutout_depth = 32.5
left_cutout_width = 2.0
left_cutout_height = 20.0
left_cutout_depth = 40.0
left_flange_outer_rim_axial_station = 56.75
flange_outer_rim_radial_station = 67.5
left_flange_inner_rim_axial_station = 59.25
flange_inner_rim_radial_station = 69.0
flange_shoulder_transition_radial_station = 61.0
left_housing_neck_transition_axial_station = 49.75
left_flange_shoulder_transition_axial_station = 53.75
right_flange_inner_rim_axial_station = 103.25
right_flange_outer_rim_axial_station = 105.75
right_flange_shoulder_transition_axial_station = 108.75
right_housing_neck_transition_axial_station = 112.75
left_collar_lip_transition_radial_station = 28.08
left_collar_outer_transition_axial_station = 35.75
left_collar_outer_transition_angle = 135.0
left_collar_base_transition_axial_station = 31.25
mounting_pattern_axis_offset = 0.0
cutout_pair_negative_edge_offset = -7.0

r_cb = left_collar_base_transition_axial_station - left_collar_inner_axial_station
r_cl = left_collar_outer_axial_station - left_collar_lip_end_axial_station
r_co = left_collar_outer_transition_axial_station - left_collar_outer_axial_station
R3 = housing_end_transition_fillet_radius
R1 = flange_shoulder_fillet_radius
R2 = flange_outer_corner_fillet_radius
R05 = flange_inner_corner_fillet_radius

# profile in (axial z, radial r); arcs: center z, center r, radius, entry angle, exit angle (angles in z-r frame)
prof = [
    ['p', left_axial_tip, 0.0],
    ['p', left_axial_tip, shaft_radius],
    ['p', left_shaft_shoulder_axial_station, shaft_radius],
    ['p', left_shaft_shoulder_axial_station, shaft_shoulder_radius],
    ['p', left_collar_inner_axial_station, shaft_shoulder_radius],
    ['a', left_collar_base_transition_axial_station, left_collar_base_radius, r_cb, 180.0, 90.0],
    ['a', left_collar_lip_end_axial_station, left_collar_lip_transition_radial_station, r_cl, 270.0, 0.0],
    ['a', left_collar_outer_transition_axial_station, left_collar_outer_radius, r_co, 180.0, left_collar_outer_transition_angle],
    ['p', left_taper_end_axial_station, left_taper_end_radius],
    ['a', left_housing_neck_transition_axial_station, left_housing_neck_radius - R3, R3, 180.0, 90.0],
    ['a', left_flange_shoulder_transition_axial_station, left_housing_neck_radius + R1, R1, 270.0, 0.0],
    ['a', left_flange_outer_rim_axial_station, flange_outer_rim_radial_station, R2, 180.0, 90.0],
    ['a', left_flange_inner_rim_axial_station, flange_inner_rim_radial_station, R05, 90.0, 0.0],
    ['a', housing_left_axial_station, flange_shoulder_transition_radial_station, R1, 180.0, 270.0],
    ['a', housing_right_axial_station, flange_shoulder_transition_radial_station, R1, 270.0, 0.0],
    ['a', right_flange_inner_rim_axial_station, flange_inner_rim_radial_station, R05, 180.0, 90.0],
    ['a', right_flange_outer_rim_axial_station, flange_outer_rim_radial_station, R2, 90.0, 0.0],
    ['a', right_flange_shoulder_transition_axial_station, right_housing_neck_outer_radius + R1, R1, 180.0, 270.0],
    ['a', right_housing_neck_transition_axial_station, right_housing_neck_outer_radius - R3, R3, 90.0, 0.0],
    ['p', right_housing_neck_axial_station, right_housing_neck_inner_radius],
    ['p', right_taper_end_axial_station, right_taper_end_radius],
    ['p', right_land_start_axial_station, right_taper_end_radius],
    ['p', right_land_start_axial_station, right_bearing_shoulder_radius],
    ['p', right_bearing_shoulder_axial_station, right_bearing_shoulder_radius],
    ['p', right_bearing_shoulder_axial_station, shaft_shoulder_radius],
    ['p', right_shaft_shoulder_axial_station, shaft_shoulder_radius],
    ['p', right_shaft_shoulder_axial_station, shaft_radius],
    ['p', right_axial_tip, shaft_radius],
    ['p', right_axial_tip, 0.0],
]

# profile sketch: local x = radial (global X), local y = axial (global Z)
sk = body.newObject('Sketcher::SketchObject', 'HubProfileSketch')
sk.AttachmentSupport = [(xy_plane, '')]
sk.MapMode = 'FlatFace'
sk.AttachmentOffset = FreeCAD.Placement(V(0, 0, 0), FreeCAD.Rotation(V(1, 0, 0), 90))

geo = []
ends = []
kinds = []
rads = []
cur = None
first = None
for e in prof:
    if e[0] == 'p':
        pt = V(e[2], e[1], 0)
        if first is None:
            first = pt
        if cur is not None:
            geo.append(Part.LineSegment(cur, pt))
            ends.append([1, 2])
            kinds.append('L')
            rads.append(0.0)
        cur = pt
    else:
        cz = e[1]
        cr = e[2]
        rad = e[3]
        phin = math.radians(90.0 - e[4])
        phout = math.radians(90.0 - e[5])
        d = phout - phin
        while d > math.pi:
            d = d - 2.0 * math.pi
        while d <= -math.pi:
            d = d + 2.0 * math.pi
        circ = Part.Circle(V(cr, cz, 0), V(0, 0, 1), rad)
        if d > 0:
            arc = Part.ArcOfCircle(circ, phin, phin + d)
            pin = arc.StartPoint
            pout = arc.EndPoint
            ent = [1, 2]
        else:
            arc = Part.ArcOfCircle(circ, phout, phout - d)
            pin = arc.EndPoint
            pout = arc.StartPoint
            ent = [2, 1]
        if cur is not None:
            geo.append(Part.LineSegment(cur, pin))
            ends.append([1, 2])
            kinds.append('L')
            rads.append(0.0)
        geo.append(arc)
        ends.append(ent)
        kinds.append('A')
        rads.append(rad)
        cur = pout
geo.append(Part.LineSegment(cur, first))
ends.append([1, 2])
kinds.append('L')
rads.append(0.0)

for g in geo:
    sk.addGeometry(g, False)
n = len(geo)
cl = []
for i in range(n):
    j = (i + 1) % n
    cl.append(Sketcher.Constraint('Coincident', i, ends[i][1], j, ends[j][0]))
for i in range(n):
    if kinds[i] == 'L':
        a = geo[i].StartPoint
        b = geo[i].EndPoint
        if abs(a.y - b.y) < 1e-9:
            cl.append(Sketcher.Constraint('Horizontal', i))
        elif abs(a.x - b.x) < 1e-9:
            cl.append(Sketcher.Constraint('Vertical', i))
    else:
        cl.append(Sketcher.Constraint('Radius', i, rads[i]))
sk.addConstraint(cl)

rev = body.newObject('PartDesign::Revolution', 'HubRevolution')
rev.Profile = sk
rev.ReferenceAxis = (sk, ['V_Axis'])
rev.Angle = 360.0
doc.recompute()
print('SKETCH wires', len(sk.Shape.Wires), 'closed', sk.Shape.Wires[0].isClosed(), 'edges', len(sk.Shape.Edges))
print('REV state', rev.State, 'vol', rev.Shape.Volume, 'bbox', rev.Shape.BoundBox)

# mounting holes through both flanges
hs = body.newObject('Sketcher::SketchObject', 'MountingHoleSketch')
hs.AttachmentSupport = [(xy_plane, '')]
hs.MapMode = 'FlatFace'
hs.AttachmentOffset = FreeCAD.Placement(V(0, 0, right_flange_outer_face_axial_station), FreeCAD.Rotation())
for k in range(number_of_mounting_holes):
    ang = math.radians(mounting_pattern_axis_offset + 360.0 * k / number_of_mounting_holes)
    cx = mounting_bolt_circle_radius * math.cos(ang)
    cy = mounting_bolt_circle_radius * math.sin(ang)
    gi = hs.addGeometry(Part.Circle(V(cx, cy, 0), V(0, 0, 1), mounting_hole_diameter * 0.5), False)
    hs.addConstraint(Sketcher.Constraint('Diameter', gi, mounting_hole_diameter))
hp = body.newObject('PartDesign::Pocket', 'MountingHoles')
hp.Profile = hs
hp.Type = 'ThroughAll'
doc.recompute()
print('HOLES state', hp.State, 'vol', hp.Shape.Volume)

# rectangular end cutouts (flats)
cut_cfg = [
    ['RightCutoutSketch', 'RightCutouts', right_axial_tip, 0.0, right_cutout_width, right_cutout_height, right_cutout_lower_transverse_coordinate, right_cutout_depth],
    ['LeftCutoutSketch', 'LeftCutouts', left_axial_tip, 180.0, left_cutout_width, left_cutout_height, -0.5 * left_cutout_height, left_cutout_depth],
]
for c in cut_cfg:
    cs = body.newObject('Sketcher::SketchObject', c[0])
    cs.AttachmentSupport = [(xy_plane, '')]
    cs.MapMode = 'FlatFace'
    cs.AttachmentOffset = FreeCAD.Placement(V(0, 0, c[2]), FreeCAD.Rotation(V(1, 0, 0), c[3]))
    w = c[4]
    h = c[5]
    y0 = c[6]
    xs = [[cutout_pair_negative_edge_offset, cutout_pair_negative_edge_offset + w],
          [-(cutout_pair_negative_edge_offset + w), -cutout_pair_negative_edge_offset]]
    for xr in xs:
        pts = [V(xr[0], y0, 0), V(xr[1], y0, 0), V(xr[1], y0 + h, 0), V(xr[0], y0 + h, 0)]
        ids = []
        for q in range(4):
            ids.append(cs.addGeometry(Part.LineSegment(pts[q], pts[(q + 1) % 4]), False))
        for q in range(4):
            cs.addConstraint(Sketcher.Constraint('Coincident', ids[q], 2, ids[(q + 1) % 4], 1))
        cs.addConstraint(Sketcher.Constraint('Horizontal', ids[0]))
        cs.addConstraint(Sketcher.Constraint('Horizontal', ids[2]))
        cs.addConstraint(Sketcher.Constraint('Vertical', ids[1]))
        cs.addConstraint(Sketcher.Constraint('Vertical', ids[3]))
    pk = body.newObject('PartDesign::Pocket', c[1])
    pk.Profile = cs
    pk.Type = 'Length'
    pk.Length = c[7]
    doc.recompute()
    print('POCKET', c[1], 'state', pk.State, 'vol', pk.Shape.Volume)

doc.recompute()
s = body.Shape
print('RESULT valid', s.isValid(), 'solids', len(s.Solids), 'volume', s.Volume)
print('BBOX', s.BoundBox)
for o in body.Group:
    print('OBJ', o.Name, o.TypeId, o.State)
a10 = math.radians(10.0)
tests = [[63.25, 0.0, 57.25], [63.25 * math.cos(a10), 63.25 * math.sin(a10), 57.25], [63.25, 0.0, 105.25],
         [5.5, 0.0, 0.0], [-5.5, 0.0, 170.0], [0.0, 5.5, 0.0], [0.0, 5.5, 170.0], [0.0, 8.0, 20.0],
         [0.0, 8.0, 140.0], [0.0, 40.0, 45.0], [0.0, 68.0, 57.0], [0.0, 59.0, 80.0]]
for t in tests:
    print('INSIDE', t, s.isInside(V(t[0], t[1], t[2]), 1e-6, True))
doc.saveAs('/app/answer.FCStd')
