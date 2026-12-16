import FreeCAD, Part, Sketcher, math

L = 40.13
rear_r = 1.75
rear_taper_len = 0.38
main_r = 1.98
main_shank_len = 20.32
reduced_trans_len = 0.99
reduced_r = 0.99
tip_taper_len = 5.08
X0 = 0.0
X1 = rear_taper_len
X2 = main_shank_len
X3 = X2 + reduced_trans_len
X4 = L - tip_taper_len
X5 = L

groove_arc_r = 0.64
half_angle_deg = 36.8698976
half_angle = math.radians(half_angle_deg)
a = groove_arc_r * math.cos(half_angle)
h = groove_arc_r * math.sin(half_angle)
first_groove_x = 6.40
groove_pitch = 3.10
groove_centers = [first_groove_x, first_groove_x + groove_pitch]

doc = FreeCAD.newDocument('DriverBit')
body = doc.addObject('PartDesign::Body', 'Body')

sk = body.newObject('Sketcher::SketchObject', 'AxialProfile')

edges = []
edges.append(Part.LineSegment(FreeCAD.Vector(X0,0,0), FreeCAD.Vector(X0,rear_r,0)))
edges.append(Part.LineSegment(FreeCAD.Vector(X0,rear_r,0), FreeCAD.Vector(X1,main_r,0)))
cur_x = X1
cur_y = main_r
for xc in groove_centers:
    start_x = xc - a
    end_x = xc + a
    if start_x > cur_x + 1e-6:
        edges.append(Part.LineSegment(FreeCAD.Vector(cur_x, cur_y, 0), FreeCAD.Vector(start_x, main_r, 0)))
    cx = xc
    cy = main_r + h
    start_angle = math.atan2(-h, -a)
    end_angle = math.atan2(-h, a)
    circle = Part.Circle(FreeCAD.Vector(cx, cy, 0), FreeCAD.Vector(0,0,1), groove_arc_r)
    arc = Part.ArcOfCircle(circle, start_angle, end_angle)
    edges.append(arc)
    cur_x = end_x
    cur_y = main_r
if X2 > cur_x + 1e-6:
    edges.append(Part.LineSegment(FreeCAD.Vector(cur_x, cur_y, 0), FreeCAD.Vector(X2, main_r, 0)))
edges.append(Part.LineSegment(FreeCAD.Vector(X2, main_r, 0), FreeCAD.Vector(X3, reduced_r, 0)))
edges.append(Part.LineSegment(FreeCAD.Vector(X3, reduced_r, 0), FreeCAD.Vector(X4, reduced_r, 0)))
edges.append(Part.LineSegment(FreeCAD.Vector(X4, reduced_r, 0), FreeCAD.Vector(X5, 0, 0)))
edges.append(Part.LineSegment(FreeCAD.Vector(X5, 0, 0), FreeCAD.Vector(X0, 0, 0)))

for e in edges:
    sk.addGeometry(e, False)

n = len(edges)
for i in range(n):
    j = (i + 1) % n
    sk.addConstraint(Sketcher.Constraint('Coincident', i, 2, j, 1))

rev = body.newObject('PartDesign::Revolution', 'MainRevolution')
rev.Profile = sk
rev.ReferenceAxis = (sk, ['H_Axis'])
rev.Angle = 360.0
rev.Midplane = False
body.Tip = rev

base_feature = rev
lobe_count = 5
for i in range(lobe_count):
    angle = math.radians(i * 360.0 / lobe_count)
    d = 0.99
    y_c = d * math.cos(angle)
    z_c = d * math.sin(angle)
    lobe = body.newObject('PartDesign::AdditiveCone', 'Lobe' + str(i+1))
    lobe.BaseFeature = base_feature
    lobe.Radius1 = 0.61
    lobe.Radius2 = 0.05
    lobe.Height = tip_taper_len
    rot = FreeCAD.Rotation(FreeCAD.Vector(0,1,0), 90)
    lobe.Placement = FreeCAD.Placement(FreeCAD.Vector(X4, y_c, z_c), rot)
    base_feature = lobe
body.Tip = base_feature

crown_axial_center = 12.98
crown_half_width = 2.06
crown_base_r = 1.44
crown_arc_r = 4.42
crown_z_offset = -0.76
crown_height = 1.52
chord_half = crown_half_width
d_center = math.sqrt(crown_arc_r*crown_arc_r - chord_half*chord_half)
center_y = main_r - d_center
peak_y = center_y + crown_arc_r
crown_y_center = (crown_base_r + peak_y) / 2.0
crown_y_length = peak_y - crown_base_r

for sign in [1, -1]:
    crown = body.newObject('PartDesign::AdditiveBox', 'Crown_' + ('Pos' if sign > 0 else 'Neg'))
    crown.BaseFeature = base_feature
    crown.Length = 2.0 * crown_half_width
    crown.Width = crown_y_length
    crown.Height = crown_height
    x_start = crown_axial_center - crown_half_width
    if sign > 0:
        y_start = crown_base_r
    else:
        y_start = -peak_y
    z_start = crown_z_offset
    crown.Placement = FreeCAD.Placement(FreeCAD.Vector(x_start, y_start, z_start), FreeCAD.Rotation())
    base_feature = crown
body.Tip = base_feature

doc.recompute()
doc.saveAs('/app/answer.FCStd')