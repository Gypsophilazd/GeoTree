import FreeCAD, Part, Sketcher, math
V = FreeCAD.Vector
doc = FreeCAD.newDocument('SpokedFlywheel')
prm = [
 ('hub_end_profile_arc_radius', 11.0),
 ('hub_arc_center_axial_offset', 9.0),
 ('hub_end_profile_arc_central_angle', 90.0),
 ('wheel_circular_angle', 360.0),
 ('rim_outer_radius', 100.0),
 ('rim_outer_face_half_width', 11.89),
 ('rim_outer_chamfer_inner_radius', 95.0),
 ('rim_land_inner_radius', 85.0),
 ('rim_land_half_width', 9.0),
 ('rim_groove_1_outer_radius', 80.0),
 ('rim_groove_1_inner_radius', 75.0),
 ('rim_groove_1_half_width', 6.11),
 ('rim_groove_2_outer_radius', 60.0),
 ('rim_groove_2_outer_half_width', 2.09),
 ('rim_groove_2_inner_half_width', 6.0),
 ('rim_hub_land_radius', 50.0),
 ('hub_clearance_arc_radius', 16.0),
 ('rim_clearance_arc_radius', 45.0),
 ('spoke_cutout_corner_radius', 5.0),
 ('cutout_inner_upper_fillet_center_x', 5.0),
 ('cutout_inner_lower_fillet_center_x', 9.28),
 ('cutout_inner_lower_fillet_center_y', 18.84),
 ('cutout_outer_lower_fillet_center_x', 21.68),
 ('cutout_outer_lower_fillet_center_y', 33.62),
 ('cutout_outer_upper_fillet_center_x', 5.0),
 ('cutout_inclined_edge_inner_x', 13.11),
 ('cutout_inclined_edge_inner_y', 15.62),
 ('cutout_inclined_edge_outer_x', 25.51),
 ('cutout_inclined_edge_outer_y', 30.40),
 ('spoke_count', 7),
]
p = {}
ss = doc.addObject('Spreadsheet::Sheet', 'Params')
row = 1
for k, v in prm:
    p[k] = v
    ss.set('A' + str(row), k)
    ss.set('B' + str(row), str(v))
    ss.setAlias('B' + str(row), k)
    row += 1

body = doc.addObject('PartDesign::Body', 'FlywheelBody')
xy = None
xz = None
zax = None
for f in body.Origin.OriginFeatures:
    nm = f.Name + ' ' + f.Label
    if 'XY_Plane' in nm:
        xy = f
    if 'XZ_Plane' in nm:
        xz = f
    if 'Z_Axis' in nm:
        zax = f

hr = p['hub_end_profile_arc_radius']
hz = p['hub_arc_center_axial_offset']
hl = p['rim_hub_land_radius']
lw = p['rim_land_half_width']
hc = hl - hr
zt = hz + hr
top = [
 (p['rim_outer_radius'], p['rim_outer_face_half_width']),
 (p['rim_outer_chamfer_inner_radius'], lw),
 (p['rim_land_inner_radius'], lw),
 (p['rim_groove_1_outer_radius'], p['rim_groove_1_half_width']),
 (p['rim_groove_1_inner_radius'], p['rim_groove_1_half_width']),
 (p['rim_groove_2_outer_radius'], p['rim_groove_2_outer_half_width']),
 (p['rim_groove_2_outer_radius'], p['rim_groove_2_inner_half_width']),
 (hl, p['rim_groove_2_inner_half_width']),
 (hl, lw)]

sk = body.newObject('Sketcher::SketchObject', 'WheelSectionSketch')
sk.AttachmentSupport = [(xz, '')]
sk.MapMode = 'FlatFace'
geo = []
for i in range(len(top) - 1):
    geo.append(Part.LineSegment(V(top[i][0], top[i][1], 0), V(top[i + 1][0], top[i + 1][1], 0)))
ia = len(geo)
geo.append(Part.ArcOfCircle(Part.Circle(V(hc, hz, 0), V(0, 0, 1), hr), 0.0, math.pi * 0.5))
geo.append(Part.LineSegment(V(hc, zt, 0), V(0, zt, 0)))
iax = len(geo)
geo.append(Part.LineSegment(V(0, zt, 0), V(0, -zt, 0)))
geo.append(Part.LineSegment(V(0, -zt, 0), V(hc, -zt, 0)))
ib = len(geo)
geo.append(Part.ArcOfCircle(Part.Circle(V(hc, -hz, 0), V(0, 0, 1), hr), -math.pi * 0.5, 0.0))
bot = []
for q in top:
    bot.insert(0, (q[0], -q[1]))
for i in range(len(bot) - 1):
    geo.append(Part.LineSegment(V(bot[i][0], bot[i][1], 0), V(bot[i + 1][0], bot[i + 1][1], 0)))
geo.append(Part.LineSegment(V(bot[-1][0], bot[-1][1], 0), V(top[0][0], top[0][1], 0)))
sk.addGeometry(geo, False)
cons = []
n = len(geo)
for i in range(n):
    j = (i + 1) % n
    best = None
    for a in (1, 2):
        pa = geo[i].StartPoint if a == 1 else geo[i].EndPoint
        for b in (1, 2):
            pb = geo[j].StartPoint if b == 1 else geo[j].EndPoint
            d = (pa - pb).Length
            if best is None or d < best[0]:
                best = (d, a, b)
    cons.append(Sketcher.Constraint('Coincident', i, best[1], j, best[2]))
for i in range(n):
    if i == ia or i == ib:
        continue
    dv = geo[i].EndPoint - geo[i].StartPoint
    if abs(dv.y) < 1e-9:
        cons.append(Sketcher.Constraint('Horizontal', i))
    elif abs(dv.x) < 1e-9:
        cons.append(Sketcher.Constraint('Vertical', i))
cons.append(Sketcher.Constraint('PointOnObject', iax, 1, -2))
cons.append(Sketcher.Constraint('Equal', ia, ib))
crad = len(cons)
cons.append(Sketcher.Constraint('Radius', ia, hr))
sk.addConstraint(cons)
sk.renameConstraint(crad, 'hub_end_profile_arc_radius')

rev = body.newObject('PartDesign::Revolution', 'WheelRevolution')
rev.Profile = sk
rev.ReferenceAxis = (sk, ['V_Axis'])
rev.Angle = p['wheel_circular_angle']

rin = p['hub_clearance_arc_radius']
rout = p['rim_clearance_arc_radius']
rf = p['spoke_cutout_corner_radius']
ang = math.atan2(p['cutout_inclined_edge_outer_y'] - p['cutout_inclined_edge_inner_y'], p['cutout_inclined_edge_outer_x'] - p['cutout_inclined_edge_inner_x'])
u = V(math.cos(ang), math.sin(ang), 0)
nv = V(-math.sin(ang), math.cos(ang), 0)
t1 = math.sqrt((rin + rf) ** 2 - rf ** 2)
t2 = math.sqrt((rout - rf) ** 2 - rf ** 2)
cil = u * t1 + nv * rf
col = u * t2 + nv * rf
fx = p['cutout_inner_upper_fillet_center_x']
gx = p['cutout_outer_upper_fillet_center_x']
ciu = V(fx, math.sqrt((rin + rf) ** 2 - fx ** 2), 0)
cou = V(gx, math.sqrt((rout - rf) ** 2 - gx ** 2), 0)
a_il = cil * (rin / (rin + rf))
l_il = u * t1
l_ol = u * t2
a_ol = col * (rout / (rout - rf))
a_ou = cou * (rout / (rout - rf))
l_ou = V(gx - rf, cou.y, 0)
l_iu = V(fx - rf, ciu.y, 0)
a_iu = ciu * (rin / (rin + rf))
O = V(0, 0, 0)
specs = [
 ('A', O, rin, a_il, a_iu),
 ('A', cil, rf, a_il, l_il),
 ('L', l_il, l_ol),
 ('A', col, rf, l_ol, a_ol),
 ('A', O, rout, a_ol, a_ou),
 ('A', cou, rf, a_ou, l_ou),
 ('L', l_ou, l_iu),
 ('A', ciu, rf, l_iu, a_iu)]
print('fillet centers', cil, col, ciu, cou, 'incl', l_il, l_ol)

sk2 = body.newObject('Sketcher::SketchObject', 'SpokeOpeningSketch')
sk2.AttachmentSupport = [(xy, '')]
sk2.MapMode = 'FlatFace'
sk2.AttachmentOffset = FreeCAD.Placement(V(0, 0, zt), FreeCAD.Rotation())
g2 = []
for s in specs:
    if s[0] == 'L':
        g2.append(Part.LineSegment(s[1], s[2]))
    else:
        c = s[1]
        a1 = math.atan2(s[3].y - c.y, s[3].x - c.x)
        a2 = math.atan2(s[4].y - c.y, s[4].x - c.x)
        if a2 <= a1:
            a2 += 2 * math.pi
        g2.append(Part.ArcOfCircle(Part.Circle(V(c.x, c.y, 0), V(0, 0, 1), s[2]), a1, a2))
sk2.addGeometry(g2, False)
c2 = []
n = len(g2)
for i in range(n):
    j = (i + 1) % n
    best = None
    for a in (1, 2):
        pa = g2[i].StartPoint if a == 1 else g2[i].EndPoint
        for b in (1, 2):
            pb = g2[j].StartPoint if b == 1 else g2[j].EndPoint
            d = (pa - pb).Length
            if best is None or d < best[0]:
                best = (d, a, b)
    c2.append(Sketcher.Constraint('Coincident', i, best[1], j, best[2]))
c2.append(Sketcher.Constraint('Coincident', 0, 3, -1, 1))
c2.append(Sketcher.Constraint('Coincident', 4, 3, -1, 1))
c2.append(Sketcher.Constraint('Equal', 1, 3))
c2.append(Sketcher.Constraint('Equal', 1, 5))
c2.append(Sketcher.Constraint('Equal', 1, 7))
c2.append(Sketcher.Constraint('PointOnObject', 6, 1, -2))
c2.append(Sketcher.Constraint('PointOnObject', 6, 2, -2))
c2.append(Sketcher.Constraint('PointOnObject', -1, 1, 2))
c2.append(Sketcher.Constraint('Angle', 2, ang))
k0 = len(c2)
c2.append(Sketcher.Constraint('Radius', 0, rin))
c2.append(Sketcher.Constraint('Radius', 4, rout))
c2.append(Sketcher.Constraint('Radius', 1, rf))
sk2.addConstraint(c2)
sk2.renameConstraint(k0, 'hub_clearance_arc_radius')
sk2.renameConstraint(k0 + 1, 'rim_clearance_arc_radius')
sk2.renameConstraint(k0 + 2, 'spoke_cutout_corner_radius')

pk = body.newObject('PartDesign::Pocket', 'SpokeOpeningPocket')
pk.Profile = sk2
pk.Type = 'ThroughAll'

pp = body.newObject('PartDesign::PolarPattern', 'SpokeOpeningPattern')
pp.Originals = [pk]
if zax is not None:
    pp.Axis = (zax, [''])
else:
    pp.Axis = (sk2, ['N_Axis'])
pp.Angle = 360.0
pp.Occurrences = int(p['spoke_count'])
pp.BaseFeature = pk
body.Tip = pp

pp.setExpression('Occurrences', 'Params.spoke_count')
rev.setExpression('Angle', 'Params.wheel_circular_angle')
sk.setExpression('.Constraints.hub_end_profile_arc_radius', 'Params.hub_end_profile_arc_radius')
sk2.setExpression('.Constraints.hub_clearance_arc_radius', 'Params.hub_clearance_arc_radius')
sk2.setExpression('.Constraints.rim_clearance_arc_radius', 'Params.rim_clearance_arc_radius')
sk2.setExpression('.Constraints.spoke_cutout_corner_radius', 'Params.spoke_cutout_corner_radius')
sk2.setExpression('.AttachmentOffset.Base.z', 'Params.hub_arc_center_axial_offset + Params.hub_end_profile_arc_radius')

doc.recompute()
for o in doc.Objects:
    print(o.Name, o.TypeId, o.State)
print('tip', body.Tip.Name, 'occ', pp.Occurrences, 'angle', pp.Angle)
vr = rev.Shape.Volume
vp = pk.Shape.Volume
one = vr - vp
nsp = int(p['spoke_count'])
expv = vr - nsp * one
print('rev vol', vr, 'pocket vol', vp, 'one opening', one, 'pattern vol', pp.Shape.Volume, 'expected', expv)
sh = body.Shape
print('valid', sh.isValid(), 'solids', len(sh.Solids), 'vol', sh.Volume, 'faces', len(sh.Faces))
print('bb', sh.BoundBox)
if abs(sh.Volume - expv) < 0.01 * one:
    print('PATTERN OK')
else:
    print('PATTERN MISMATCH')
doc.saveAs('/app/answer.FCStd')
