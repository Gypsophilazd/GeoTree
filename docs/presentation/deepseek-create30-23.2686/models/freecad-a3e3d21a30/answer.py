import FreeCAD as App
import Part
import Sketcher
import math
main_sleeve_outer_diameter = 24.76
main_sleeve_bore_diameter = 15.88
main_sleeve_length = 35.18
side_eye_hole_diameter = 8.0
side_eye_outer_arc_radius = 8.26
side_plate_profile_half_height = 14.61
first_eye_center_offset = 27.94
side_plate_outer_face_offset = 11.43
side_plate_thickness = 4.57
number_of_eye_profiles = 3
eye_profile_spacing = 9.4
secondary_boss_outer_diameter = 15.56
secondary_boss_inner_diameter = 8.0
secondary_boss_inboard_projection = 22.1
secondary_boss_outboard_projection = 3.81
secondary_boss_length = 30.48
main_sleeve_outer_radius = main_sleeve_outer_diameter * 0.5
main_sleeve_bore_radius = main_sleeve_bore_diameter * 0.5
eye_hole_radius = side_eye_hole_diameter * 0.5
eye_arc_radius = side_eye_outer_arc_radius
plate_half_height = side_plate_profile_half_height
plate_inboard_z = side_plate_outer_face_offset - side_plate_thickness
plate_outboard_z = side_plate_outer_face_offset
boss_outer_radius = secondary_boss_outer_diameter * 0.5
boss_inner_radius = secondary_boss_inner_diameter * 0.5
boss_bottom_z = plate_inboard_z - secondary_boss_inboard_projection
doc = App.newDocument('SteeringShaftSupportBracket')
body = doc.addObject('PartDesign::Body','Body')
sleeve_outer = body.newObject('PartDesign::AdditiveCylinder','MainSleeveOuter')
sleeve_outer.Radius = main_sleeve_outer_radius
sleeve_outer.Height = main_sleeve_length
sleeve_outer.Placement.Base = App.Vector(0,0,-main_sleeve_length*0.5)
plate_base = body.newObject('PartDesign::AdditiveCylinder','PlateBase')
plate_base.Radius = plate_half_height
plate_base.Height = side_plate_thickness
plate_base.Placement.Base = App.Vector(0,0,plate_inboard_z)
D = first_eye_center_offset
R = plate_half_height
r = eye_arc_radius
k = (R - r) / D
ny = math.sqrt(1.0 - k*k)
nx = k
base_x = R * nx
base_y = R * ny
eye_x = D + r * nx
eye_y = r * ny
web_sketch = body.newObject('Sketcher::SketchObject','PlateWebSketch')
web_sketch.Placement.Base = App.Vector(0,0,plate_inboard_z)
v0 = App.Vector(base_x, base_y, 0)
v1 = App.Vector(eye_x, eye_y, 0)
v2 = App.Vector(eye_x, -eye_y, 0)
v3 = App.Vector(base_x, -base_y, 0)
web_sketch.addGeometry(Part.LineSegment(v0, v1), False)
web_sketch.addGeometry(Part.LineSegment(v1, v2), False)
web_sketch.addGeometry(Part.LineSegment(v2, v3), False)
web_sketch.addGeometry(Part.LineSegment(v3, v0), False)
web_sketch.addConstraint(Sketcher.Constraint('Coincident', 0, 2, 1, 1))
web_sketch.addConstraint(Sketcher.Constraint('Coincident', 1, 2, 2, 1))
web_sketch.addConstraint(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
web_sketch.addConstraint(Sketcher.Constraint('Coincident', 3, 2, 0, 1))
web_pad = body.newObject('PartDesign::Pad','PlateWebPad')
web_pad.Profile = web_sketch
web_pad.Length = side_plate_thickness
web_pad.Midplane = False
web_pad.Reversed = False
eye_centers = []
for i in range(number_of_eye_profiles):
    x = first_eye_center_offset + i * eye_profile_spacing
    eye_centers.append(x)
    lobe = body.newObject('PartDesign::AdditiveCylinder','EyeLobe' + str(i+1))
    lobe.Radius = eye_arc_radius
    lobe.Height = side_plate_thickness
    lobe.Placement.Base = App.Vector(x,0,plate_inboard_z)
boss = body.newObject('PartDesign::AdditiveCylinder','SecondaryBossOuter')
boss.Radius = boss_outer_radius
boss.Height = secondary_boss_length
boss.Placement.Base = App.Vector(first_eye_center_offset,0,boss_bottom_z)
main_bore = body.newObject('PartDesign::SubtractiveCylinder','MainSleeveBore')
main_bore.Radius = main_sleeve_bore_radius
main_bore.Height = main_sleeve_length
main_bore.Placement.Base = App.Vector(0,0,-main_sleeve_length*0.5)
first_bore = body.newObject('PartDesign::SubtractiveCylinder','SecondaryBossBore')
first_bore.Radius = boss_inner_radius
first_bore.Height = secondary_boss_length
first_bore.Placement.Base = App.Vector(first_eye_center_offset,0,boss_bottom_z)
last_hole = None
for i in range(1, number_of_eye_profiles):
    x = eye_centers[i]
    hole = body.newObject('PartDesign::SubtractiveCylinder','EyeHole' + str(i+1))
    hole.Radius = eye_hole_radius
    hole.Height = side_plate_thickness + 0.2
    hole.Placement.Base = App.Vector(x,0,plate_inboard_z - 0.1)
    last_hole = hole
if last_hole is not None:
    body.Tip = last_hole
doc.recompute()
doc.saveAs('/app/answer.FCStd')