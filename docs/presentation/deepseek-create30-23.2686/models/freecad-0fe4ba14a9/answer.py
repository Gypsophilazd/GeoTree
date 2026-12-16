import FreeCAD, Part, Sketcher, math
doc = FreeCAD.newDocument('answer')
body = doc.addObject('PartDesign::Body', 'Body')
cyl = body.newObject('PartDesign::AdditiveCylinder', 'OuterStock')
cyl.Radius = 15.0
cyl.Height = 520.0
cyl.Placement = FreeCAD.Placement(FreeCAD.Vector(-260.0, 0.0, 0.0), FreeCAD.Rotation(FreeCAD.Vector(0,1,0), 90))
R_arc = 15.66
center_x_left = -233.58
far_left = -300.0
top_y = R_arc
bottom_y = -R_arc
left_sketch = body.newObject('Sketcher::SketchObject', 'LeftEndCutSketch')
left_sketch.AttachmentSupport = (body.Origin.OriginFeatures[3], [''])
left_sketch.MapMode = 'FlatFace'
start = FreeCAD.Vector(center_x_left, top_y, 0)
mid = FreeCAD.Vector(center_x_left - R_arc, 0, 0)
end = FreeCAD.Vector(center_x_left, bottom_y, 0)
arc = Part.Arc(start, mid, end)
left_sketch.addGeometry(arc)
l1 = Part.LineSegment(end, FreeCAD.Vector(far_left, bottom_y, 0))
left_sketch.addGeometry(l1)
l2 = Part.LineSegment(FreeCAD.Vector(far_left, bottom_y, 0), FreeCAD.Vector(far_left, top_y, 0))
left_sketch.addGeometry(l2)
l3 = Part.LineSegment(FreeCAD.Vector(far_left, top_y, 0), start)
left_sketch.addGeometry(l3)
left_sketch.addConstraint(Sketcher.Constraint('Coincident', 0, 2, 1, 1))
left_sketch.addConstraint(Sketcher.Constraint('Coincident', 1, 2, 2, 1))
left_sketch.addConstraint(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
left_sketch.addConstraint(Sketcher.Constraint('Coincident', 3, 2, 0, 1))
left_pocket = body.newObject('PartDesign::Pocket', 'LeftEndPocket')
left_pocket.Profile = left_sketch
left_pocket.Type = 0
left_pocket.Length = 100.0
left_pocket.Midplane = True
center_x_right = 233.58
far_right = 300.0
right_sketch = body.newObject('Sketcher::SketchObject', 'RightEndCutSketch')
right_sketch.AttachmentSupport = (body.Origin.OriginFeatures[3], [''])
right_sketch.MapMode = 'FlatFace'
start = FreeCAD.Vector(center_x_right, top_y, 0)
mid = FreeCAD.Vector(center_x_right + R_arc, 0, 0)
end = FreeCAD.Vector(center_x_right, bottom_y, 0)
arc = Part.Arc(start, mid, end)
right_sketch.addGeometry(arc)
l1 = Part.LineSegment(end, FreeCAD.Vector(far_right, bottom_y, 0))
right_sketch.addGeometry(l1)
l2 = Part.LineSegment(FreeCAD.Vector(far_right, bottom_y, 0), FreeCAD.Vector(far_right, top_y, 0))
right_sketch.addGeometry(l2)
l3 = Part.LineSegment(FreeCAD.Vector(far_right, top_y, 0), start)
right_sketch.addGeometry(l3)
right_sketch.addConstraint(Sketcher.Constraint('Coincident', 0, 2, 1, 1))
right_sketch.addConstraint(Sketcher.Constraint('Coincident', 1, 2, 2, 1))
right_sketch.addConstraint(Sketcher.Constraint('Coincident', 2, 2, 3, 1))
right_sketch.addConstraint(Sketcher.Constraint('Coincident', 3, 2, 0, 1))
right_pocket = body.newObject('PartDesign::Pocket', 'RightEndPocket')
right_pocket.Profile = right_sketch
right_pocket.Type = 0
right_pocket.Length = 100.0
right_pocket.Midplane = True
z_centers = [-15.0, 0.0, 15.0]
for i in range(3):
    zc = z_centers[i]
    left_box = body.newObject('PartDesign::SubtractiveBox', 'LeftSlot' + str(i))
    left_box.Length = 90.0
    left_box.Width = 40.0
    left_box.Height = 7.0
    left_box.Placement = FreeCAD.Placement(FreeCAD.Vector(-300.0, -20.0, zc - 3.5), FreeCAD.Rotation())
    right_box = body.newObject('PartDesign::SubtractiveBox', 'RightSlot' + str(i))
    right_box.Length = 90.0
    right_box.Width = 40.0
    right_box.Height = 7.0
    right_box.Placement = FreeCAD.Placement(FreeCAD.Vector(210.0, -20.0, zc - 3.5), FreeCAD.Rotation())
left_hole = body.newObject('PartDesign::SubtractiveCylinder', 'LeftPinHole')
left_hole.Radius = 7.5
left_hole.Height = 40.0
left_hole.Placement = FreeCAD.Placement(FreeCAD.Vector(-233.58, 0.0, -20.0), FreeCAD.Rotation())
right_hole = body.newObject('PartDesign::SubtractiveCylinder', 'RightPinHole')
right_hole.Radius = 7.5
right_hole.Height = 40.0
right_hole.Placement = FreeCAD.Placement(FreeCAD.Vector(233.58, 0.0, -20.0), FreeCAD.Rotation())
doc.recompute()
doc.saveAs("/app/answer.FCStd")