import FreeCAD as App
import Part
import Sketcher
import math

doc = App.newDocument('answer')
body = doc.addObject('PartDesign::Body', 'Body')

plate = body.newObject('PartDesign::AdditiveBox', 'Plate')
plate.Length = 80.0
plate.Width = 35.0
plate.Height = 1.5
plate.Placement.Base = App.Vector(-40.0, -17.5, 0.0)
doc.recompute()

edge_names = []
for i, edge in enumerate(plate.Shape.Edges):
    bb = edge.BoundBox
    if bb.XLength < 0.01 and bb.YLength < 0.01:
        if abs(bb.XMin - 40.0) < 0.1 and abs(bb.YMin + 17.5) < 0.1:
            edge_names.append('Edge' + str(i+1))
        if abs(bb.XMin + 40.0) < 0.1 and abs(bb.YMin + 17.5) < 0.1:
            edge_names.append('Edge' + str(i+1))
if len(edge_names) > 0:
    fillet = body.newObject('PartDesign::Fillet', 'CornerFillet')
    fillet.Base = (plate, edge_names)
    fillet.Radius = 5.0
    doc.recompute()

knuckle_length = 20.0
outer_radius = 4.0
inner_radius = 2.5
fillet_radius = 0.5
open_gap = 0.7819448
axis_y_offset = 3.9228258
axis_y = 17.5 + axis_y_offset
axis_z = 1.5 + open_gap

fillet_radius_effective = 0.55
fillet_z = 0.5
dz = fillet_z - axis_z
horiz = math.sqrt((outer_radius + fillet_radius)**2 - dz**2)
fillet_y = axis_y - horiz

x_centers = [30.0, -10.0]

for idx, xc in enumerate(x_centers):
    name_f = 'OuterFillet' + str(idx+1)
    fil = body.newObject('PartDesign::AdditiveCylinder', name_f)
    fil.Radius = fillet_radius_effective
    fil.Height = knuckle_length
    fil.Placement.Rotation = App.Rotation(App.Vector(0,1,0), 90)
    fil.Placement.Base = App.Vector(0,0,0)
    doc.recompute()
    bb = fil.Shape.BoundBox
    cur = App.Vector((bb.XMin+bb.XMax)*0.5, (bb.YMin+bb.YMax)*0.5, (bb.ZMin+bb.ZMax)*0.5)
    des = App.Vector(xc, fillet_y, fillet_z)
    fil.Placement.Base = fil.Placement.Base + (des - cur)
    doc.recompute()

    name_o = 'OuterKnuckle' + str(idx+1)
    cyl = body.newObject('PartDesign::AdditiveCylinder', name_o)
    cyl.Radius = outer_radius
    cyl.Height = knuckle_length
    cyl.Placement.Rotation = App.Rotation(App.Vector(0,1,0), 90)
    cyl.Placement.Base = App.Vector(0,0,0)
    doc.recompute()
    bb = cyl.Shape.BoundBox
    cur = App.Vector((bb.XMin+bb.XMax)*0.5, (bb.YMin+bb.YMax)*0.5, (bb.ZMin+bb.ZMax)*0.5)
    des = App.Vector(xc, axis_y, axis_z)
    cyl.Placement.Base = cyl.Placement.Base + (des - cur)
    doc.recompute()

for idx, xc in enumerate(x_centers):
    name_i = 'InnerKnuckle' + str(idx+1)
    inner = body.newObject('PartDesign::SubtractiveCylinder', name_i)
    inner.Radius = inner_radius
    inner.Height = knuckle_length + 0.2
    inner.Placement.Rotation = App.Rotation(App.Vector(0,1,0), 90)
    inner.Placement.Base = App.Vector(0,0,0)
    doc.recompute()
    bb = inner.Shape.BoundBox
    cur = App.Vector((bb.XMin+bb.XMax)*0.5, (bb.YMin+bb.YMax)*0.5, (bb.ZMin+bb.ZMax)*0.5)
    des = App.Vector(xc, axis_y, axis_z)
    inner.Placement.Base = inner.Placement.Base + (des - cur)
    doc.recompute()

for idx, xc in enumerate(x_centers):
    name_c = 'OpeningCut' + str(idx+1)
    cut = body.newObject('PartDesign::SubtractiveBox', name_c)
    cut.Length = knuckle_length + 0.2
    cut.Width = outer_radius - inner_radius + 0.5
    cut.Height = open_gap
    cut.Placement.Base = App.Vector(0,0,0)
    doc.recompute()
    bb = cut.Shape.BoundBox
    cur = App.Vector((bb.XMin+bb.XMax)*0.5, (bb.YMin+bb.YMax)*0.5, (bb.ZMin+bb.ZMax)*0.5)
    des_y = axis_y - (outer_radius + inner_radius) * 0.5
    des = App.Vector(xc, des_y, axis_z)
    cut.Placement.Base = cut.Placement.Base + (des - cur)
    doc.recompute()

hole_radius = 2.5
hole_height = 5.0
hole_centers = [(0.0, -7.5), (26.0, 13.0), (-26.0, 13.0)]
for idx, (hx, hy) in enumerate(hole_centers):
    name_h = 'MountingHole' + str(idx+1)
    hole = body.newObject('PartDesign::SubtractiveCylinder', name_h)
    hole.Radius = hole_radius
    hole.Height = hole_height
    hole.Placement.Base = App.Vector(0,0,0)
    doc.recompute()
    bb = hole.Shape.BoundBox
    cur = App.Vector((bb.XMin+bb.XMax)*0.5, (bb.YMin+bb.YMax)*0.5, (bb.ZMin+bb.ZMax)*0.5)
    des = App.Vector(hx, hy, 0.75)
    hole.Placement.Base = hole.Placement.Base + (des - cur)
    doc.recompute()

body.Tip = hole

doc.recompute()
doc.saveAs("/app/answer.FCStd")