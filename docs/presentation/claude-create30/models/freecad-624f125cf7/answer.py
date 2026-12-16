import FreeCAD, Part, Sketcher, math

# Retaining clip: closed thin-wall profile padded symmetrically,
# then a through-all retention slot cut over the lower bridge band.
# All dimensions in mm. Profile in body XY plane, clip length along Z.

lower_horizontal_width = 584.20
clip_wall_thickness = 6.35
upper_horizontal_width = 635.0
outer_upper_vertical_edge_height = 190.50
outer_v_apex_height = 45.99
outer_slant_edge_vertical_height = 101.60
outer_lower_vertical_edge_height = 25.4
retention_slot_corner_radius = 0.0
clip_length = 76.2

print('FreeCAD version', FreeCAD.Version())

doc = FreeCAD.newDocument('RetainingClip')

params = [
    ['lower_horizontal_width', lower_horizontal_width],
    ['clip_wall_thickness', clip_wall_thickness],
    ['upper_horizontal_width', upper_horizontal_width],
    ['outer_upper_vertical_edge_height', outer_upper_vertical_edge_height],
    ['outer_v_apex_height', outer_v_apex_height],
    ['outer_slant_edge_vertical_height', outer_slant_edge_vertical_height],
    ['outer_lower_vertical_edge_height', outer_lower_vertical_edge_height],
    ['retention_slot_corner_radius', retention_slot_corner_radius],
    ['clip_length', clip_length],
]
sheet = doc.addObject('Spreadsheet::Sheet', 'Params')
row = 1
for p in params:
    sheet.set('A' + str(row), p[0])
    sheet.set('B' + str(row), str(p[1]) + ' mm')
    sheet.setAlias('B' + str(row), p[0])
    row += 1
doc.recompute()

body = doc.addObject('PartDesign::Body', 'Body')

xy_plane = None
for f in body.Origin.OriginFeatures:
    if 'Role' in f.PropertiesList:
        if f.Role == 'XY_Plane':
            xy_plane = f
if xy_plane is None:
    for f in body.Origin.OriginFeatures:
        if f.Name.startswith('XY_Plane'):
            xy_plane = f
if xy_plane is None:
    print('XY plane not found, sketches use body origin placement')
else:
    print('Sketch support', xy_plane.Name)

V = FreeCAD.Vector
C = Sketcher.Constraint

hw_lo = lower_horizontal_width * 0.5
hw_up = upper_horizontal_width * 0.5
y_b = outer_lower_vertical_edge_height
y_c = y_b + outer_slant_edge_vertical_height
y_d = y_c + outer_upper_vertical_edge_height
y_e = outer_v_apex_height
t = clip_wall_thickness

# Outer boundary, counter-clockwise, origin at bottom centre of the lower bridge
outer = [
    [-hw_lo, 0.0],
    [hw_lo, 0.0],
    [hw_lo, y_b],
    [hw_up, y_c],
    [hw_up, y_d],
    [0.0, y_e],
    [-hw_up, y_d],
    [-hw_up, y_c],
    [-hw_lo, y_b],
]
n = len(outer)

area2 = 0.0
for i in range(n):
    j = (i + 1) % n
    area2 += outer[i][0] * outer[j][1] - outer[j][0] * outer[i][1]
sgn = 1.0
if area2 < 0.0:
    sgn = -1.0

# Inward offset lines of every outer edge
offs = []
for i in range(n):
    j = (i + 1) % n
    dx = outer[j][0] - outer[i][0]
    dy = outer[j][1] - outer[i][1]
    ln = math.hypot(dx, dy)
    ux = dx / ln
    uy = dy / ln
    offs.append([outer[i][0] - uy * sgn * t, outer[i][1] + ux * sgn * t, ux, uy])

# Inner corners are intersections of adjacent offset lines (closed corners)
inner = []
for i in range(n):
    a = offs[(i - 1) % n]
    b = offs[i]
    den = a[2] * b[3] - a[3] * b[2]
    qx = b[0] - a[0]
    qy = b[1] - a[1]
    s = (qx * b[3] - qy * b[2]) / den
    inner.append([a[0] + s * a[2], a[1] + s * a[3]])

print('outer', outer)
print('inner', inner)

# ---------------- Profile sketch ----------------
sk = body.newObject('Sketcher::SketchObject', 'ClipProfileSketch')
if xy_plane is not None:
    if 'AttachmentSupport' in sk.PropertiesList:
        sk.AttachmentSupport = [(xy_plane, '')]
    else:
        sk.Support = [(xy_plane, '')]
    sk.MapMode = 'FlatFace'

segs = []
for loop in [outer, inner]:
    for i in range(n):
        j = (i + 1) % n
        segs.append(Part.LineSegment(V(loop[i][0], loop[i][1], 0), V(loop[j][0], loop[j][1], 0)))
sk.addGeometry(segs, False)

cons = []
named = []
for base in [0, n]:
    for i in range(n):
        cons.append(C('Coincident', base + i, 2, base + (i + 1) % n, 1))

# Outer boundary: mirror symmetry about the profile centreline
cons.append(C('Symmetric', 0, 1, 0, 2, -2))
cons.append(C('Symmetric', 8, 1, 2, 1, -2))
cons.append(C('Symmetric', 7, 1, 3, 1, -2))
cons.append(C('Symmetric', 6, 1, 4, 1, -2))
cons.append(C('PointOnObject', 5, 1, -2))
cons.append(C('PointOnObject', 1, 1, -1))
cons.append(C('Vertical', 1))
cons.append(C('Vertical', 3))
named.append([len(cons), 'LowerHorizontalWidth', 'Params.lower_horizontal_width'])
cons.append(C('DistanceX', 0, lower_horizontal_width))
named.append([len(cons), 'OuterLowerVerticalHeight', 'Params.outer_lower_vertical_edge_height'])
cons.append(C('DistanceY', 1, outer_lower_vertical_edge_height))
named.append([len(cons), 'OuterSlantVerticalHeight', 'Params.outer_slant_edge_vertical_height'])
cons.append(C('DistanceY', 2, outer_slant_edge_vertical_height))
named.append([len(cons), 'OuterUpperVerticalHeight', 'Params.outer_upper_vertical_edge_height'])
cons.append(C('DistanceY', 3, outer_upper_vertical_edge_height))
named.append([len(cons), 'UpperHorizontalWidth', 'Params.upper_horizontal_width'])
cons.append(C('DistanceX', 6, 1, 4, 1, upper_horizontal_width))
named.append([len(cons), 'OuterVApexHeight', 'Params.outer_v_apex_height'])
cons.append(C('DistanceY', -1, 1, 5, 1, outer_v_apex_height))

# Inner boundary: uniform inward offset, mirrored halves
cons.append(C('Symmetric', 9, 1, 9, 2, -2))
cons.append(C('Symmetric', 17, 1, 11, 1, -2))
cons.append(C('Symmetric', 16, 1, 12, 1, -2))
cons.append(C('Symmetric', 15, 1, 13, 1, -2))
cons.append(C('PointOnObject', 14, 1, -2))
cons.append(C('Vertical', 10))
cons.append(C('Parallel', 11, 2))
cons.append(C('Vertical', 12))
cons.append(C('Parallel', 13, 4))
wall_pairs = [[10, 0], [10, 1], [11, 2], [12, 3], [14, 4]]
k = 1
for wp in wall_pairs:
    named.append([len(cons), 'WallOffset' + str(k), 'Params.clip_wall_thickness'])
    cons.append(C('Distance', wp[0], 1, wp[1], clip_wall_thickness))
    k += 1
sk.addConstraint(cons)
for nm in named:
    sk.renameConstraint(nm[0], nm[1])
for nm in named:
    sk.setExpression('Constraints.' + nm[1], nm[2])

# ---------------- Pad, symmetric about the transverse centre plane ----------------
pad = body.newObject('PartDesign::Pad', 'ClipExtrusion')
pad.Profile = sk
pad.Length = clip_length
pad.setExpression('Length', 'Params.clip_length')

# ---------------- Retention slot sketch ----------------
sk2 = body.newObject('Sketcher::SketchObject', 'RetentionSlotSketch')
if xy_plane is not None:
    if 'AttachmentSupport' in sk2.PropertiesList:
        sk2.AttachmentSupport = [(xy_plane, '')]
    else:
        sk2.Support = [(xy_plane, '')]
    sk2.MapMode = 'FlatFace'

rect = [[-hw_lo, 0.0], [hw_lo, 0.0], [hw_lo, t], [-hw_lo, t]]
segs2 = []
for i in range(4):
    j = (i + 1) % 4
    segs2.append(Part.LineSegment(V(rect[i][0], rect[i][1], 0), V(rect[j][0], rect[j][1], 0)))
sk2.addGeometry(segs2, False)
cons2 = []
for i in range(4):
    cons2.append(C('Coincident', i, 2, (i + 1) % 4, 1))
cons2.append(C('Horizontal', 2))
cons2.append(C('Vertical', 1))
cons2.append(C('Vertical', 3))
cons2.append(C('Symmetric', 0, 1, 0, 2, -2))
cons2.append(C('PointOnObject', 0, 1, -1))
i_span = len(cons2)
cons2.append(C('DistanceX', 0, lower_horizontal_width))
i_width = len(cons2)
cons2.append(C('DistanceY', 1, clip_wall_thickness))
sk2.addConstraint(cons2)
sk2.renameConstraint(i_span, 'SlotSpan')
sk2.renameConstraint(i_width, 'SlotWidth')
sk2.setExpression('Constraints.SlotSpan', 'Params.lower_horizontal_width')
sk2.setExpression('Constraints.SlotWidth', 'Params.clip_wall_thickness')

# ---------------- Pocket through the full clip length ----------------
pocket = body.newObject('PartDesign::Pocket', 'RetentionSlot')
pocket.Profile = sk2
ptypes = pocket.getEnumerationsOfProperty('Type')
print('Pocket Type options', ptypes)
if 'ThroughAll' in ptypes:
    pocket.Type = 'ThroughAll'
else:
    pocket.Length = 3.0 * clip_length

for feat in [pad, pocket]:
    plist = feat.PropertiesList
    if 'SideType' in plist:
        opts = feat.getEnumerationsOfProperty('SideType')
        print(feat.Name, 'SideType options', opts)
        for e in opts:
            if 'ymmetric' in e:
                feat.SideType = e
    elif 'Midplane' in plist:
        feat.Midplane = True
    else:
        print('No symmetric option on', feat.Name, plist)

doc.recompute()

# ---------------- Diagnostics ----------------
for o in doc.Objects:
    print('OBJ', o.Name, o.TypeId, o.State)
print('profile sketch solve', sk.solve(), 'slot sketch solve', sk2.solve())
if 'FullyConstrained' in sk.PropertiesList:
    print('fully constrained', sk.FullyConstrained, sk2.FullyConstrained)

ao = 0.0
ai = 0.0
for i in range(n):
    j = (i + 1) % n
    ao += outer[i][0] * outer[j][1] - outer[j][0] * outer[i][1]
    ai += inner[i][0] * inner[j][1] - inner[j][0] * inner[i][1]
ring_area = 0.5 * (abs(ao) - abs(ai))
expected_pad = ring_area * clip_length
expected_final = (ring_area - lower_horizontal_width * clip_wall_thickness) * clip_length

shp = body.Shape
bb = shp.BoundBox
print('pad volume', pad.Shape.Volume, 'expected', expected_pad)
print('final valid', shp.isValid(), 'solids', len(shp.Solids), 'volume', shp.Volume, 'expected', expected_final)
print('bbox', bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)

doc.saveAs('/app/answer.FCStd')
print('saved')
