import FreeCAD, Part, Sketcher, math

V = FreeCAD.Vector
R = FreeCAD.Rotation
PL = FreeCAD.Placement

doc = FreeCAD.newDocument('ConveyorBaseFrame')

# Key parameters (global X = length, Y = height, Z = depth)
P = {}
P['base_frame_extrusion_depth'] = 80.0
P['number_of_vertical_supports'] = 2
P['number_of_top_rails'] = 1
P['mounting_hole_diameter'] = 10.0
P['number_of_mounting_holes'] = 4
P['mounting_hole_depth'] = 20.0
P['mounting_hole_centerline_y_offset'] = 40.0
P['mounting_hole_left_outer_center_x'] = -815.0
P['mounting_hole_left_inner_center_x'] = -785.0
P['mounting_hole_right_inner_center_x'] = 785.0
P['mounting_hole_right_outer_center_x'] = 815.0
P['number_of_deep_mounting_holes'] = 2
P['mounting_hole_cut_depth'] = 2333.0
P['deep_mounting_hole_primary_center_x'] = -160.0
P['deep_mounting_hole_secondary_center_x'] = -190.0
P['deep_mounting_hole_center_y'] = 25.0
P['support_boss_height'] = 50.0
P['support_boss_diameter'] = 20.0
P['number_of_support_bosses'] = 12
P['spacing_distance_between_support_bosses'] = 263.0
P['end_boss_diameter'] = 20.0
P['number_of_end_bosses'] = 2
P['end_boss_height'] = 10.0
P['end_boss_left_center_x'] = -799.2678421
P['end_boss_right_center_x'] = 799.2678421
P['end_boss_center_y'] = 34.2678421
P['frame_left_end_x'] = -1500.0
P['frame_right_end_x'] = 1500.0
P['frame_top_y'] = 450.0
P['frame_inner_top_y'] = 380.0
P['frame_bottom_y'] = -450.0
P['left_support_outer_x'] = -835.0
P['left_support_inner_x'] = -765.0
P['right_support_inner_x'] = 765.0
P['right_support_outer_x'] = 835.0
P['support_boss_pattern_direction_x'] = -1.0
P['support_boss_seed_center_x'] = 1445.0
P['support_boss_seed_center_y'] = -415.0

# Parameter spreadsheet driving the feature tree
sheet = doc.addObject('Spreadsheet::Sheet', 'Params')
sheet.set('A1', 'Parameter')
sheet.set('B1', 'Value')
row = 2
for key in P:
    sheet.set('A' + str(row), key)
    sheet.set('B' + str(row), str(P[key]))
    sheet.setAlias('B' + str(row), key)
    row = row + 1
doc.recompute()

body = doc.addObject('PartDesign::Body', 'Body')
body.Label = 'ConveyorBaseFrame'

# 1) Rail-and-support closed profile in global XY plane, padded from Z 0 to depth
pts = [
    (P['frame_left_end_x'], P['frame_top_y']),
    (P['frame_left_end_x'], P['frame_inner_top_y']),
    (P['left_support_outer_x'], P['frame_inner_top_y']),
    (P['left_support_outer_x'], P['frame_bottom_y']),
    (P['left_support_inner_x'], P['frame_bottom_y']),
    (P['left_support_inner_x'], P['frame_inner_top_y']),
    (P['right_support_inner_x'], P['frame_inner_top_y']),
    (P['right_support_inner_x'], P['frame_bottom_y']),
    (P['right_support_outer_x'], P['frame_bottom_y']),
    (P['right_support_outer_x'], P['frame_inner_top_y']),
    (P['frame_right_end_x'], P['frame_inner_top_y']),
    (P['frame_right_end_x'], P['frame_top_y']),
]
lp = ['frame_left_end_x', 'frame_inner_top_y', 'left_support_outer_x', 'frame_bottom_y',
      'left_support_inner_x', 'frame_inner_top_y', 'right_support_inner_x', 'frame_bottom_y',
      'right_support_outer_x', 'frame_inner_top_y', 'frame_right_end_x', 'frame_top_y']

sk = body.newObject('Sketcher::SketchObject', 'FrameProfileSketch')
sk.MapMode = 'Deactivated'
sk.Placement = PL(V(0, 0, 0), R())
n = len(pts)
for i in range(n):
    a = pts[i]
    b = pts[(i + 1) % n]
    sk.addGeometry(Part.LineSegment(V(a[0], a[1], 0), V(b[0], b[1], 0)), False)
for i in range(n):
    sk.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % n, 1))
for i in range(n):
    if i % 2 == 0:
        sk.addConstraint(Sketcher.Constraint('Vertical', i))
    else:
        sk.addConstraint(Sketcher.Constraint('Horizontal', i))
for i in range(n):
    if i % 2 == 0:
        ci = sk.addConstraint(Sketcher.Constraint('DistanceX', i, 1, float(pts[i][0])))
    else:
        ci = sk.addConstraint(Sketcher.Constraint('DistanceY', i, 1, float(pts[i][1])))
    sk.setExpression('Constraints[' + str(ci) + ']', 'Params.' + lp[i])

frame_pad = body.newObject('PartDesign::Pad', 'FramePad')
frame_pad.Profile = sk
frame_pad.Length = P['base_frame_extrusion_depth']
frame_pad.setExpression('Length', 'Params.base_frame_extrusion_depth')
body.Tip = frame_pad

# 2) Blind mounting bores along +Y, starting half a diameter below rail underside
hd = P['mounting_hole_diameter']
skm = body.newObject('Sketcher::SketchObject', 'MountingHoleSketch')
skm.MapMode = 'Deactivated'
skm.Placement = PL(V(0, P['frame_inner_top_y'] - 0.5 * hd, 0), R(V(1, 0, 0), 90))
skm.setExpression('Placement.Base.y', 'Params.frame_inner_top_y - 0.5 * Params.mounting_hole_diameter')
mh = ['mounting_hole_left_outer_center_x', 'mounting_hole_left_inner_center_x',
      'mounting_hole_right_inner_center_x', 'mounting_hole_right_outer_center_x']
for nm in mh:
    cx = float(P[nm])
    cy = float(P['mounting_hole_centerline_y_offset'])
    g = skm.addGeometry(Part.Circle(V(cx, cy, 0), V(0, 0, 1), 0.5 * hd), False)
    c1 = skm.addConstraint(Sketcher.Constraint('Diameter', g, float(hd)))
    skm.setExpression('Constraints[' + str(c1) + ']', 'Params.mounting_hole_diameter')
    c2 = skm.addConstraint(Sketcher.Constraint('DistanceX', g, 3, cx))
    skm.setExpression('Constraints[' + str(c2) + ']', 'Params.' + nm)
    c3 = skm.addConstraint(Sketcher.Constraint('DistanceY', g, 3, cy))
    skm.setExpression('Constraints[' + str(c3) + ']', 'Params.mounting_hole_centerline_y_offset')

mh_pocket = body.newObject('PartDesign::Pocket', 'MountingHolePocket')
mh_pocket.Profile = skm
mh_pocket.Length = P['mounting_hole_depth']
mh_pocket.setExpression('Length', 'Params.mounting_hole_depth')
body.Tip = mh_pocket

# 3) Deep transverse bores from the right support outer face toward -X
skd = body.newObject('Sketcher::SketchObject', 'DeepMountingHoleSketch')
skd.MapMode = 'Deactivated'
skd.Placement = PL(V(P['right_support_outer_x'], 0, 0), R(V(1, 1, 1), 120))
skd.setExpression('Placement.Base.x', 'Params.right_support_outer_x')
dh = ['deep_mounting_hole_primary_center_x', 'deep_mounting_hole_secondary_center_x']
for nm in dh:
    cx = float(P[nm])
    cy = float(P['deep_mounting_hole_center_y'])
    g = skd.addGeometry(Part.Circle(V(cx, cy, 0), V(0, 0, 1), 0.5 * hd), False)
    c1 = skd.addConstraint(Sketcher.Constraint('Diameter', g, float(hd)))
    skd.setExpression('Constraints[' + str(c1) + ']', 'Params.mounting_hole_diameter')
    c2 = skd.addConstraint(Sketcher.Constraint('DistanceX', g, 3, cx))
    skd.setExpression('Constraints[' + str(c2) + ']', 'Params.' + nm)
    c3 = skd.addConstraint(Sketcher.Constraint('DistanceY', g, 3, cy))
    skd.setExpression('Constraints[' + str(c3) + ']', 'Params.deep_mounting_hole_center_y')

dh_pocket = body.newObject('PartDesign::Pocket', 'DeepMountingHolePocket')
dh_pocket.Profile = skd
dh_pocket.Length = P['mounting_hole_cut_depth']
dh_pocket.setExpression('Length', 'Params.mounting_hole_cut_depth')
body.Tip = dh_pocket

# 4) Support bosses on the front face Z = 0 toward -Z: seed boss plus linear pattern
bd = P['support_boss_diameter']
skb = body.newObject('Sketcher::SketchObject', 'SupportBossSketch')
skb.MapMode = 'Deactivated'
skb.Placement = PL(V(0, 0, 0), R(V(1, 0, 0), 180))
bx = float(P['support_boss_seed_center_x'])
by = float(P['support_boss_seed_center_y'])
g = skb.addGeometry(Part.Circle(V(bx, by, 0), V(0, 0, 1), 0.5 * bd), False)
c1 = skb.addConstraint(Sketcher.Constraint('Diameter', g, float(bd)))
skb.setExpression('Constraints[' + str(c1) + ']', 'Params.support_boss_diameter')
c2 = skb.addConstraint(Sketcher.Constraint('DistanceX', g, 3, bx))
skb.setExpression('Constraints[' + str(c2) + ']', 'Params.support_boss_seed_center_x')
c3 = skb.addConstraint(Sketcher.Constraint('DistanceY', g, 3, by))
skb.setExpression('Constraints[' + str(c3) + ']', 'Params.support_boss_seed_center_y')

boss_pad = body.newObject('PartDesign::Pad', 'SupportBossPad')
boss_pad.Profile = skb
boss_pad.Length = P['support_boss_height']
boss_pad.setExpression('Length', 'Params.support_boss_height')
body.Tip = boss_pad
doc.recompute()

nb = int(P['number_of_support_bosses'])
sp = float(P['spacing_distance_between_support_bosses'])
pat = body.newObject('PartDesign::LinearPattern', 'SupportBossPattern')
pat.Originals = [boss_pad]
pat.BaseFeature = boss_pad
pat.Direction = (skb, ['H_Axis'])
pat.Reversed = P['support_boss_pattern_direction_x'] < 0
pat.Occurrences = nb
pat.Length = sp * (nb - 1)
pat.setExpression('Occurrences', 'Params.number_of_support_bosses')
pat.setExpression('Length', 'Params.spacing_distance_between_support_bosses * (Params.number_of_support_bosses - 1)')
if 'Offset' in pat.PropertiesList:
    pat.Offset = sp
    pat.setExpression('Offset', 'Params.spacing_distance_between_support_bosses')
body.Tip = pat
doc.recompute()

# 5) End bosses on the bottom face Y = frame_bottom_y toward -Y
ed = P['end_boss_diameter']
ske = body.newObject('Sketcher::SketchObject', 'EndBossSketch')
ske.MapMode = 'Deactivated'
ske.Placement = PL(V(0, P['frame_bottom_y'], 0), R(V(1, 0, 0), 90))
ske.setExpression('Placement.Base.y', 'Params.frame_bottom_y')
eb = ['end_boss_left_center_x', 'end_boss_right_center_x']
for nm in eb:
    cx = float(P[nm])
    cy = float(P['end_boss_center_y'])
    g = ske.addGeometry(Part.Circle(V(cx, cy, 0), V(0, 0, 1), 0.5 * ed), False)
    c1 = ske.addConstraint(Sketcher.Constraint('Diameter', g, float(ed)))
    ske.setExpression('Constraints[' + str(c1) + ']', 'Params.end_boss_diameter')
    c2 = ske.addConstraint(Sketcher.Constraint('DistanceX', g, 3, cx))
    ske.setExpression('Constraints[' + str(c2) + ']', 'Params.' + nm)
    c3 = ske.addConstraint(Sketcher.Constraint('DistanceY', g, 3, cy))
    ske.setExpression('Constraints[' + str(c3) + ']', 'Params.end_boss_center_y')

end_pad = body.newObject('PartDesign::Pad', 'EndBossPad')
end_pad.Profile = ske
end_pad.Length = P['end_boss_height']
end_pad.setExpression('Length', 'Params.end_boss_height')
body.Tip = end_pad

doc.recompute()
doc.saveAs('/app/answer.FCStd')

# Diagnostics
print('TIP', body.Tip.Name)
for o in body.Group:
    bfn = ''
    if 'BaseFeature' in o.PropertiesList:
        if o.BaseFeature is not None:
            bfn = o.BaseFeature.Name
    print('FEATURE', o.Name, o.TypeId, o.State, 'BASE', bfn)
shp = body.Shape
bb = shp.BoundBox
print('BBOX', round(bb.XMin, 4), round(bb.XMax, 4), round(bb.YMin, 4), round(bb.YMax, 4), round(bb.ZMin, 4), round(bb.ZMax, 4))
print('SOLIDS', len(shp.Solids), 'SHELLS', len(shp.Shells), 'FACES', len(shp.Faces), 'VALID', shp.isValid())
rh = 0.5 * P['mounting_hole_diameter']
rb = 0.5 * P['support_boss_diameter']
re = 0.5 * P['end_boss_diameter']
sw = (P['left_support_inner_x'] - P['left_support_outer_x']) + (P['right_support_outer_x'] - P['right_support_inner_x'])
area = (P['frame_right_end_x'] - P['frame_left_end_x']) * (P['frame_top_y'] - P['frame_inner_top_y']) + sw * (P['frame_inner_top_y'] - P['frame_bottom_y'])
expv = area * P['base_frame_extrusion_depth']
expv = expv - 4 * math.pi * rh * rh * P['mounting_hole_depth']
expv = expv - 2 * math.pi * rh * rh * sw
expv = expv + 12 * math.pi * rb * rb * P['support_boss_height']
expv = expv + 2 * math.pi * re * re * P['end_boss_height']
print('VOLUME', round(shp.Volume, 3), 'EXPECTED', round(expv, 3), 'DIFF', round(shp.Volume - expv, 3))
if 'Mode' in pat.PropertiesList:
    print('PATTERN_MODE', pat.Mode)
print('PATTERN_LENGTH', pat.Length, 'OCC', pat.Occurrences, 'REV', pat.Reversed)
bxs = []
for f in shp.Faces:
    if 'Cylinder' in f.Surface.TypeId:
        c = f.BoundBox.Center
        if abs(f.Surface.Radius - rb) < 0.001 and c.z < 0:
            bxs.append(round(c.x, 3))
            print('BOSS', round(c.x, 3), round(c.y, 3), round(c.z, 3), round(f.BoundBox.ZLength, 3))
        else:
            print('CYL', round(f.Surface.Radius, 3), round(c.x, 3), round(c.y, 3), round(c.z, 3), round(f.BoundBox.XLength, 3), round(f.BoundBox.YLength, 3), round(f.BoundBox.ZLength, 3))
bxs.sort()
print('BOSS_X', len(bxs), bxs)
