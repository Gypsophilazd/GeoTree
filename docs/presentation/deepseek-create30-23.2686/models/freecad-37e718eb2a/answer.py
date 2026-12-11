import FreeCAD as App
import Part
import Sketcher
import math

corner_arc_radius = 63.50
plate_thickness = 482.60
cross_section_length = 255.93
cross_section_width = 255.94
support_profile_inner_wall_top_y = 175.36
support_profile_upper_shoulder_x = 58.62
support_profile_upper_apex_x = 139.19
support_profile_outer_diagonal_y = 139.19
support_profile_neck_x = 165.10
support_profile_neck_y = 48.36
number_of_mounting_holes = 3
mounting_hole_diameter = 127.00
adjacent_hole_center_spacing = 146.05
shaped_opening_depth = 120.65
concave_profile_arc_radius = 76.20
mounting_lobe_arc_radius = 12.70
profile_mounting_hole_diameter = 25.40
inner_lobe_center_x = -73.03
outer_lobe_center_x = -219.07
lobe_center_y = 55.88
secondary_concave_center_y = 0.01
outer_loop_upper_inner_x = -176.49
outer_loop_lower_inner_x = -176.52
outer_loop_outer_x = -228.60
outer_loop_upper_y = 69.86
outer_loop_lower_y = -69.84
outer_loop_lobe_join_offset_y = 64.28
outer_loop_lobe_inner_offset_y = 47.48
lens_outer_x = -30.45
upper_lens_inner_x = -115.61
lower_lens_inner_x = -115.58
number_of_secondary_mounting_holes = 2
small_mounting_hole_diameter = 9.52
small_hole_depth = 76.00
bracket_plate_thickness = 25.40
blind_recess_depth = 22.00
opposed_flange_count = 2
flange_recess_root_x = -152.40
flange_recess_root_outer_y = 53.62
flange_recess_root_inner_y = 48.62
flange_recess_upper_inner_x = -38.36
flange_recess_upper_edge_y = 162.66
flange_recess_mid_x = -63.88
flange_recess_apex_x = -139.19
flange_recess_apex_y = 237.98
flange_recess_outer_x = -237.97
flange_recess_outer_y = 139.20

doc = App.newDocument()
body = doc.addObject('PartDesign::Body', 'Body')

sk_main = body.newObject('Sketcher::SketchObject', 'SupportProfile')
sk_main.addGeometry(Part.ArcOfCircle(App.Vector(corner_arc_radius,0,0), App.Vector(corner_arc_radius*math.cos(math.pi/4), corner_arc_radius*math.sin(math.pi/4),0), App.Vector(0,corner_arc_radius,0)), False)
sk_main.addGeometry(Part.LineSegment(App.Vector(0, corner_arc_radius, 0), App.Vector(0, support_profile_inner_wall_top_y, 0)), False)
sk_main.addGeometry(Part.LineSegment(App.Vector(0, support_profile_inner_wall_top_y, 0), App.Vector(support_profile_upper_shoulder_x, support_profile_inner_wall_top_y, 0)), False)
sk_main.addGeometry(Part.LineSegment(App.Vector(support_profile_upper_shoulder_x, support_profile_inner_wall_top_y, 0), App.Vector(support_profile_upper_apex_x, cross_section_width, 0)), False)
sk_main.addGeometry(Part.LineSegment(App.Vector(support_profile_upper_apex_x, cross_section_width, 0), App.Vector(cross_section_length, support_profile_outer_diagonal_y, 0)), False)
sk_main.addGeometry(Part.LineSegment(App.Vector(cross_section_length, support_profile_outer_diagonal_y, 0), App.Vector(support_profile_neck_x, support_profile_neck_y, 0)), False)
sk_main.addGeometry(Part.LineSegment(App.Vector(support_profile_neck_x, support_profile_neck_y, 0), App.Vector(support_profile_neck_x, 0, 0)), False)
sk_main.addGeometry(Part.LineSegment(App.Vector(support_profile_neck_x, 0, 0), App.Vector(corner_arc_radius, 0, 0)), False)

pad_main = body.newObject('PartDesign::Pad', 'MainBody')
pad_main.Profile = sk_main
pad_main.Length = plate_thickness
pad_main.Midplane = True

sk_neg = body.newObject('Sketcher::SketchObject', 'NegFlangeProfile')
sk_neg.Placement.Base = App.Vector(0, 0, -plate_thickness * 0.5)
sk_neg.addGeometry(Part.ArcOfCircle(App.Vector(corner_arc_radius,0,0), App.Vector(corner_arc_radius*math.cos(math.pi/4), corner_arc_radius*math.sin(math.pi/4),0), App.Vector(0,corner_arc_radius,0)), False)
sk_neg.addGeometry(Part.LineSegment(App.Vector(0, corner_arc_radius, 0), App.Vector(0, support_profile_inner_wall_top_y, 0)), False)
sk_neg.addGeometry(Part.LineSegment(App.Vector(0, support_profile_inner_wall_top_y, 0), App.Vector(support_profile_upper_shoulder_x, support_profile_inner_wall_top_y, 0)), False)
sk_neg.addGeometry(Part.LineSegment(App.Vector(support_profile_upper_shoulder_x, support_profile_inner_wall_top_y, 0), App.Vector(support_profile_upper_apex_x, cross_section_width, 0)), False)
sk_neg.addGeometry(Part.LineSegment(App.Vector(support_profile_upper_apex_x, cross_section_width, 0), App.Vector(cross_section_length, support_profile_outer_diagonal_y, 0)), False)
sk_neg.addGeometry(Part.LineSegment(App.Vector(cross_section_length, support_profile_outer_diagonal_y, 0), App.Vector(support_profile_neck_x, support_profile_neck_y, 0)), False)
sk_neg.addGeometry(Part.LineSegment(App.Vector(support_profile_neck_x, support_profile_neck_y, 0), App.Vector(support_profile_neck_x, 0, 0)), False)
sk_neg.addGeometry(Part.LineSegment(App.Vector(support_profile_neck_x, 0, 0), App.Vector(corner_arc_radius, 0, 0)), False)

pad_neg = body.newObject('PartDesign::Pad', 'NegFlange')
pad_neg.Profile = sk_neg
pad_neg.Length = bracket_plate_thickness
pad_neg.Reversed = True
pad_neg.Midplane = False

sk_pos1 = body.newObject('Sketcher::SketchObject', 'PosFlange1Profile')
sk_pos1.Placement.Base = App.Vector(0, 0, plate_thickness * 0.5 - bracket_plate_thickness)
sk_pos1.addGeometry(Part.ArcOfCircle(App.Vector(0, corner_arc_radius, 0), App.Vector(-corner_arc_radius*math.cos(math.pi/4), corner_arc_radius*math.sin(math.pi/4), 0), App.Vector(-corner_arc_radius, 0, 0)), False)
sk_pos1.addGeometry(Part.LineSegment(App.Vector(-corner_arc_radius, 0, 0), App.Vector(-support_profile_neck_x, 0, 0)), False)
sk_pos1.addGeometry(Part.LineSegment(App.Vector(-support_profile_neck_x, 0, 0), App.Vector(-support_profile_neck_x, support_profile_neck_y, 0)), False)
sk_pos1.addGeometry(Part.LineSegment(App.Vector(-support_profile_neck_x, support_profile_neck_y, 0), App.Vector(-cross_section_length, support_profile_outer_diagonal_y, 0)), False)
sk_pos1.addGeometry(Part.LineSegment(App.Vector(-cross_section_length, support_profile_outer_diagonal_y, 0), App.Vector(-support_profile_upper_apex_x, cross_section_width, 0)), False)
sk_pos1.addGeometry(Part.LineSegment(App.Vector(-support_profile_upper_apex_x, cross_section_width, 0), App.Vector(-support_profile_upper_shoulder_x, support_profile_inner_wall_top_y, 0)), False)
sk_pos1.addGeometry(Part.LineSegment(App.Vector(-support_profile_upper_shoulder_x, support_profile_inner_wall_top_y, 0), App.Vector(0, support_profile_inner_wall_top_y, 0)), False)
sk_pos1.addGeometry(Part.LineSegment(App.Vector(0, support_profile_inner_wall_top_y, 0), App.Vector(0, corner_arc_radius, 0)), False)

pad_pos1 = body.newObject('PartDesign::Pad', 'PosFlange1')
pad_pos1.Profile = sk_pos1
pad_pos1.Length = bracket_plate_thickness
pad_pos1.Reversed = False
pad_pos1.Midplane = False

sk_pos2 = body.newObject('Sketcher::SketchObject', 'PosFlange2Profile')
sk_pos2.Placement.Base = App.Vector(0, 0, plate_thickness * 0.5 - bracket_plate_thickness)
sk_pos2.addGeometry(Part.ArcOfCircle(App.Vector(corner_arc_radius, 0, 0), App.Vector(corner_arc_radius*math.cos(-math.pi/4), corner_arc_radius*math.sin(-math.pi/4), 0), App.Vector(0, -corner_arc_radius, 0)), False)
sk_pos2.addGeometry(Part.LineSegment(App.Vector(0, -corner_arc_radius, 0), App.Vector(0, -support_profile_inner_wall_top_y, 0)), False)
sk_pos2.addGeometry(Part.LineSegment(App.Vector(0, -support_profile_inner_wall_top_y, 0), App.Vector(support_profile_upper_shoulder_x, -support_profile_inner_wall_top_y, 0)), False)
sk_pos2.addGeometry(Part.LineSegment(App.Vector(support_profile_upper_shoulder_x, -support_profile_inner_wall_top_y, 0), App.Vector(support_profile_upper_apex_x, -cross_section_width, 0)), False)
sk_pos2.addGeometry(Part.LineSegment(App.Vector(support_profile_upper_apex_x, -cross_section_width, 0), App.Vector(cross_section_length, -support_profile_outer_diagonal_y, 0)), False)
sk_pos2.addGeometry(Part.LineSegment(App.Vector(cross_section_length, -support_profile_outer_diagonal_y, 0), App.Vector(support_profile_neck_x, -support_profile_neck_y, 0)), False)
sk_pos2.addGeometry(Part.LineSegment(App.Vector(support_profile_neck_x, -support_profile_neck_y, 0), App.Vector(support_profile_neck_x, 0, 0)), False)
sk_pos2.addGeometry(Part.LineSegment(App.Vector(support_profile_neck_x, 0, 0), App.Vector(corner_arc_radius, 0, 0)), False)

pad_pos2 = body.newObject('PartDesign::Pad', 'PosFlange2')
pad_pos2.Profile = sk_pos2
pad_pos2.Length = bracket_plate_thickness
pad_pos2.Reversed = False
pad_pos2.Midplane = False

sk_rec1 = body.newObject('Sketcher::SketchObject', 'Recess1Profile')
sk_rec1.Placement.Base = App.Vector(0, 0, plate_thickness * 0.5)
pts = [App.Vector(flange_recess_root_x, flange_recess_root_inner_y, 0), App.Vector(flange_recess_upper_inner_x, flange_recess_upper_edge_y, 0), App.Vector(flange_recess_mid_x, flange_recess_upper_edge_y, 0), App.Vector(flange_recess_apex_x, flange_recess_apex_y, 0), App.Vector(flange_recess_outer_x, flange_recess_outer_y, 0), App.Vector(flange_recess_root_x, flange_recess_root_outer_y, 0)]
for i in range(len(pts)):
    sk_rec1.addGeometry(Part.LineSegment(pts[i], pts[(i+1)%len(pts)]), False)

pocket_rec1 = body.newObject('PartDesign::Pocket', 'Recess1')
pocket_rec1.Profile = sk_rec1
pocket_rec1.Length = blind_recess_depth
pocket_rec1.Reversed = True

sk_rec2 = body.newObject('Sketcher::SketchObject', 'Recess2Profile')
sk_rec2.Placement.Base = App.Vector(0, 0, plate_thickness * 0.5)
pts2 = [App.Vector(-p.x, -p.y, 0) for p in pts]
for i in range(len(pts2)):
    sk_rec2.addGeometry(Part.LineSegment(pts2[i], pts2[(i+1)%len(pts2)]), False)

pocket_rec2 = body.newObject('PartDesign::Pocket', 'Recess2')
pocket_rec2.Profile = sk_rec2
pocket_rec2.Length = blind_recess_depth
pocket_rec2.Reversed = True

dx = support_profile_upper_apex_x - cross_section_length
dy = cross_section_width - support_profile_outer_diagonal_y
L = math.sqrt(dx*dx + dy*dy)
ux = dx / L
uy = dy / L
Mx = (support_profile_upper_apex_x + cross_section_length) * 0.5
My = (cross_section_width + support_profile_outer_diagonal_y) * 0.5
Mz = 0
mat = App.Matrix()
mat.A11 = 0
mat.A12 = ux
mat.A13 = uy
mat.A21 = 0
mat.A22 = uy
mat.A23 = -ux
mat.A31 = -1
mat.A32 = 0
mat.A33 = 0
rot = App.Rotation()
rot.setMatrix(mat)
place_oblique = App.Placement(App.Vector(Mx, My, Mz), rot)

sk_bores = body.newObject('Sketcher::SketchObject', 'BoresProfile')
sk_bores.Placement = place_oblique
r_bore = mounting_hole_diameter * 0.5
for i in [-1, 0, 1]:
    cx = i * adjacent_hole_center_spacing
    sk_bores.addGeometry(Part.Circle(App.Vector(cx, 0, 0), App.Vector(0,0,1), r_bore), False)

pocket_bores = body.newObject('PartDesign::Pocket', 'Bores')
pocket_bores.Profile = sk_bores
pocket_bores.Length = 1000.0
pocket_bores.Reversed = True

sk_outer = body.newObject('Sketcher::SketchObject', 'OuterOpeningProfile')
sk_outer.Placement = place_oblique
P1 = App.Vector(outer_loop_upper_inner_x, outer_loop_upper_y, 0)
P2 = App.Vector(outer_lobe_center_x, outer_loop_lobe_join_offset_y, 0)
P3 = App.Vector(outer_loop_outer_x, outer_loop_lobe_inner_offset_y, 0)
P4 = App.Vector(outer_loop_outer_x, -outer_loop_lobe_inner_offset_y, 0)
P5 = App.Vector(outer_lobe_center_x, -outer_loop_lobe_join_offset_y, 0)
P6 = App.Vector(outer_loop_lower_inner_x, outer_loop_lower_y, 0)
sk_outer.addGeometry(Part.LineSegment(P1, P2), False)
sk_outer.addGeometry(Part.LineSegment(P2, P3), False)
sk_outer.addGeometry(Part.LineSegment(P3, P4), False)
sk_outer.addGeometry(Part.LineSegment(P4, P5), False)
sk_outer.addGeometry(Part.LineSegment(P5, P6), False)
C_outer = App.Vector(-adjacent_hole_center_spacing, 0, 0)
R_outer = concave_profile_arc_radius
mid_outer = App.Vector(C_outer.x - R_outer, 0, 0)
sk_outer.addGeometry(Part.ArcOfCircle(P6, mid_outer, P1), False)

pocket_outer = body.newObject('PartDesign::Pocket', 'OuterOpening')
pocket_outer.Profile = sk_outer
pocket_outer.Length = shaped_opening_depth
pocket_outer.Reversed = True

sk_circ = body.newObject('Sketcher::SketchObject', 'CircularOpeningsProfile')
sk_circ.Placement = place_oblique
r_circ = profile_mounting_hole_diameter * 0.5
sk_circ.addGeometry(Part.Circle(App.Vector(inner_lobe_center_x, lobe_center_y, 0), App.Vector(0,0,1), r_circ), False)
sk_circ.addGeometry(Part.Circle(App.Vector(inner_lobe_center_x, -lobe_center_y, 0), App.Vector(0,0,1), r_circ), False)

pocket_circ = body.newObject('PartDesign::Pocket', 'CircularOpenings')
pocket_circ.Profile = sk_circ
pocket_circ.Length = shaped_opening_depth
pocket_circ.Reversed = True

C1x = -adjacent_hole_center_spacing
C1y = 0
C2x = 0
C2y = secondary_concave_center_y
R = concave_profile_arc_radius
d = math.sqrt((C2x-C1x)**2 + (C2y-C1y)**2)
Mx_tri = (C1x + C2x) * 0.5
My_tri = (C1y + C2y) * 0.5
h_tri = math.sqrt(R*R - (d*0.5)**2)
dxc = C2x - C1x
dyc = C2y - C1y
perpx = -dyc / d
perpy = dxc / d
I1x = Mx_tri + h_tri * perpx
I1y = My_tri + h_tri * perpy
I2x = Mx_tri - h_tri * perpx
I2y = My_tri - h_tri * perpy

sk_tri = body.newObject('Sketcher::SketchObject', 'TriangularOpeningsProfile')
sk_tri.Placement = place_oblique
P1u = App.Vector(upper_lens_inner_x, outer_loop_upper_y, 0)
P2u = App.Vector(lens_outer_x, outer_loop_upper_y, 0)
Tipu = App.Vector(I1x, I1y, 0)
ang1 = math.atan2(P1u.y - C1y, P1u.x - C1x)
ang2 = math.atan2(Tipu.y - C1y, Tipu.x - C1x)
mid_ang = (ang1 + ang2) * 0.5
midA_u = App.Vector(C1x + R*math.cos(mid_ang), C1y + R*math.sin(mid_ang), 0)
sk_tri.addGeometry(Part.ArcOfCircle(P1u, midA_u, Tipu), False)
ang3 = math.atan2(Tipu.y - C2y, Tipu.x - C2x)
ang4 = math.atan2(P2u.y - C2y, P2u.x - C2x)
mid_ang2 = (ang3 + ang4) * 0.5
midB_u = App.Vector(C2x + R*math.cos(mid_ang2), C2y + R*math.sin(mid_ang2), 0)
sk_tri.addGeometry(Part.ArcOfCircle(Tipu, midB_u, P2u), False)
sk_tri.addGeometry(Part.LineSegment(P2u, P1u), False)
P1l = App.Vector(lower_lens_inner_x, outer_loop_lower_y, 0)
P2l = App.Vector(lens_outer_x, outer_loop_lower_y, 0)
Tipl = App.Vector(I2x, I2y, 0)
ang1l = math.atan2(P1l.y - C1y, P1l.x - C1x)
ang2l = math.atan2(Tipl.y - C1y, Tipl.x - C1x)
mid_angl = (ang1l + ang2l) * 0.5
midA_l = App.Vector(C1x + R*math.cos(mid_angl), C1y + R*math.sin(mid_angl), 0)
sk_tri.addGeometry(Part.ArcOfCircle(P1l, midA_l, Tipl), False)
ang3l = math.atan2(Tipl.y - C2y, Tipl.x - C2x)
ang4l = math.atan2(P2l.y - C2y, P2l.x - C2x)
mid_angl2 = (ang3l + ang4l) * 0.5
midB_l = App.Vector(C2x + R*math.cos(mid_angl2), C2y + R*math.sin(mid_angl2), 0)
sk_tri.addGeometry(Part.ArcOfCircle(Tipl, midB_l, P2l), False)
sk_tri.addGeometry(Part.LineSegment(P2l, P1l), False)

pocket_tri = body.newObject('PartDesign::Pocket', 'TriangularOpenings')
pocket_tri.Profile = sk_tri
pocket_tri.Length = shaped_opening_depth
pocket_tri.Reversed = True

sk_small = body.newObject('Sketcher::SketchObject', 'SmallHolesProfile')
sk_small.Placement = place_oblique
r_small = small_mounting_hole_diameter * 0.5
for cx in [inner_lobe_center_x, outer_lobe_center_x]:
    for cy in [lobe_center_y, -lobe_center_y]:
        sk_small.addGeometry(Part.Circle(App.Vector(cx, cy, 0), App.Vector(0,0,1), r_small), False)

pocket_small = body.newObject('PartDesign::Pocket', 'SmallHoles')
pocket_small.Profile = sk_small
pocket_small.Length = small_hole_depth
pocket_small.Reversed = True

sk_outer_m = body.newObject('Sketcher::SketchObject', 'OuterOpeningProfileMirror')
sk_outer_m.Placement = place_oblique
P1m = App.Vector(-P1.x, P1.y, 0)
P2m = App.Vector(-P2.x, P2.y, 0)
P3m = App.Vector(-P3.x, P3.y, 0)
P4m = App.Vector(-P4.x, P4.y, 0)
P5m = App.Vector(-P5.x, P5.y, 0)
P6m = App.Vector(-P6.x, P6.y, 0)
sk_outer_m.addGeometry(Part.LineSegment(P1m, P2m), False)
sk_outer_m.addGeometry(Part.LineSegment(P2m, P3m), False)
sk_outer_m.addGeometry(Part.LineSegment(P3m, P4m), False)
sk_outer_m.addGeometry(Part.LineSegment(P4m, P5m), False)
sk_outer_m.addGeometry(Part.LineSegment(P5m, P6m), False)
mid_outer_m = App.Vector(-mid_outer.x, mid_outer.y, 0)
sk_outer_m.addGeometry(Part.ArcOfCircle(P6m, mid_outer_m, P1m), False)

pocket_outer_m = body.newObject('PartDesign::Pocket', 'OuterOpeningMirror')
pocket_outer_m.Profile = sk_outer_m
pocket_outer_m.Length = shaped_opening_depth
pocket_outer_m.Reversed = True

sk_circ_m = body.newObject('Sketcher::SketchObject', 'CircularOpeningsProfileMirror')
sk_circ_m.Placement = place_oblique
sk_circ_m.addGeometry(Part.Circle(App.Vector(-inner_lobe_center_x, lobe_center_y, 0), App.Vector(0,0,1), r_circ), False)
sk_circ_m.addGeometry(Part.Circle(App.Vector(-inner_lobe_center_x, -lobe_center_y, 0), App.Vector(0,0,1), r_circ), False)

pocket_circ_m = body.newObject('PartDesign::Pocket', 'CircularOpeningsMirror')
pocket_circ_m.Profile = sk_circ_m
pocket_circ_m.Length = shaped_opening_depth
pocket_circ_m.Reversed = True

sk_tri_m = body.newObject('Sketcher::SketchObject', 'TriangularOpeningsProfileMirror')
sk_tri_m.Placement = place_oblique
P1u_m = App.Vector(-P1u.x, P1u.y, 0)
P2u_m = App.Vector(-P2u.x, P2u.y, 0)
Tipu_m = App.Vector(-Tipu.x, Tipu.y, 0)
midA_u_m = App.Vector(-midA_u.x, midA_u.y, 0)
sk_tri_m.addGeometry(Part.ArcOfCircle(P1u_m, midA_u_m, Tipu_m), False)
midB_u_m = App.Vector(-midB_u.x, midB_u.y, 0)
sk_tri_m.addGeometry(Part.ArcOfCircle(Tipu_m, midB_u_m, P2u_m), False)
sk_tri_m.addGeometry(Part.LineSegment(P2u_m, P1u_m), False)
P1l_m = App.Vector(-P1l.x, P1l.y, 0)
P2l_m = App.Vector(-P2l.x, P2l.y, 0)
Tipl_m = App.Vector(-Tipl.x, Tipl.y, 0)
midA_l_m = App.Vector(-midA_l.x, midA_l.y, 0)
sk_tri_m.addGeometry(Part.ArcOfCircle(P1l_m, midA_l_m, Tipl_m), False)
midB_l_m = App.Vector(-midB_l.x, midB_l.y, 0)
sk_tri_m.addGeometry(Part.ArcOfCircle(Tipl_m, midB_l_m, P2l_m), False)
sk_tri_m.addGeometry(Part.LineSegment(P2l_m, P1l_m), False)

pocket_tri_m = body.newObject('PartDesign::Pocket', 'TriangularOpeningsMirror')
pocket_tri_m.Profile = sk_tri_m
pocket_tri_m.Length = shaped_opening_depth
pocket_tri_m.Reversed = True

sk_small_m = body.newObject('Sketcher::SketchObject', 'SmallHolesProfileMirror')
sk_small_m.Placement = place_oblique
for cx in [-inner_lobe_center_x, -outer_lobe_center_x]:
    for cy in [lobe_center_y, -lobe_center_y]:
        sk_small_m.addGeometry(Part.Circle(App.Vector(cx, cy, 0), App.Vector(0,0,1), r_small), False)

pocket_small_m = body.newObject('PartDesign::Pocket', 'SmallHolesMirror')
pocket_small_m.Profile = sk_small_m
pocket_small_m.Length = small_hole_depth
pocket_small_m.Reversed = True

doc.recompute()
doc.saveAs('/app/answer.FCStd')
