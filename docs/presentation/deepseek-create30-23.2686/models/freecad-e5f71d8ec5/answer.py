import FreeCAD as App
import Part
import Sketcher
import math

doc = App.newDocument('answer')
body = doc.addObject('PartDesign::Body', 'Body')
body.Label = 'BushingBody'

xy_plane = None
xz_plane = None
for feat in body.Origin.OriginFeatures:
    if feat.Name == 'XY_Plane':
        xy_plane = feat
    if feat.Name == 'XZ_Plane':
        xz_plane = feat

sketch_base = body.newObject('Sketcher::SketchObject', 'BaseProfile')
sketch_base.AttachmentSupport = [(xz_plane, '')]
sketch_base.MapMode = 'FlatFace'

points = [
    (65.0, -20.0),
    (65.0, 600.0),
    (42.5, 600.0),
    (42.5, 640.0),
    (75.0, 640.0),
    (75.0, 10.0),
    (95.0, 10.0),
    (95.0, 0.0),
    (75.0, 0.0),
    (75.0, -20.0)
]
for i in range(len(points)):
    x1, y1 = points[i]
    x2, y2 = points[(i + 1) % len(points)]
    line = Part.LineSegment(App.Vector(x1, y1, 0), App.Vector(x2, y2, 0))
    sketch_base.addGeometry(line, False)
for i in range(len(points)):
    next_i = (i + 1) % len(points)
    sketch_base.addConstraint(Sketcher.Constraint('Coincident', i, 2, next_i, 1))

rev = body.newObject('PartDesign::Revolution', 'BaseRevolution')
rev.Profile = sketch_base
rev.ReferenceAxis = (sketch_base, ['V_Axis'])
rev.Angle = 360.0
rev.Midplane = False
rev.Reversed = False

sketch_top = body.newObject('Sketcher::SketchObject', 'TopRecessProfile')
sketch_top.AttachmentSupport = [(xy_plane, '')]
sketch_top.MapMode = 'FlatFace'
sketch_top.AttachmentOffset = App.Placement(App.Vector(0, 0, 640.0), App.Rotation())
circle = Part.Circle(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 50.0)
sketch_top.addGeometry(circle, False)

pocket_top = body.newObject('PartDesign::Pocket', 'TopRecess')
pocket_top.Profile = sketch_top
pocket_top.Length = 30.0
pocket_top.Midplane = False
pocket_top.Reversed = False

sketch_slit = body.newObject('Sketcher::SketchObject', 'SlitProfile')
sketch_slit.AttachmentSupport = [(xz_plane, '')]
sketch_slit.MapMode = 'FlatFace'
slit_points = [
    (70.0, 10.0),
    (80.0, 10.0),
    (80.0, 640.0),
    (70.0, 640.0)
]
for i in range(len(slit_points)):
    x1, y1 = slit_points[i]
    x2, y2 = slit_points[(i + 1) % len(slit_points)]
    line = Part.LineSegment(App.Vector(x1, y1, 0), App.Vector(x2, y2, 0))
    sketch_slit.addGeometry(line, False)
for i in range(len(slit_points)):
    next_i = (i + 1) % len(slit_points)
    sketch_slit.addConstraint(Sketcher.Constraint('Coincident', i, 2, next_i, 1))

pocket_slit = body.newObject('PartDesign::Pocket', 'Slit')
pocket_slit.Profile = sketch_slit
pocket_slit.Length = 30.0
pocket_slit.Midplane = True
pocket_slit.Reversed = False

doc.recompute()
doc.saveAs('/app/answer.FCStd')
