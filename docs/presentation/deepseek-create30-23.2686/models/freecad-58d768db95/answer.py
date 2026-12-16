import FreeCAD, Part, Sketcher, math
doc = FreeCAD.newDocument("answer")
body = doc.addObject("PartDesign::Body", "Body")
outer_sketch = body.newObject("Sketcher::SketchObject", "OuterEnvelopeSketch")
outer_sketch.Placement.Base = FreeCAD.Vector(0,0,-520)
outer_sketch.addGeometry(Part.LineSegment(FreeCAD.Vector(-15,-30,0), FreeCAD.Vector(15,-30,0)), False)
outer_sketch.addGeometry(Part.LineSegment(FreeCAD.Vector(15,-30,0), FreeCAD.Vector(15,30,0)), False)
outer_sketch.addGeometry(Part.LineSegment(FreeCAD.Vector(15,30,0), FreeCAD.Vector(-15,30,0)), False)
outer_sketch.addGeometry(Part.LineSegment(FreeCAD.Vector(-15,30,0), FreeCAD.Vector(-15,-30,0)), False)
outer_sketch.addConstraint(Sketcher.Constraint('Coincident',0,2,1,1))
outer_sketch.addConstraint(Sketcher.Constraint('Coincident',1,2,2,1))
outer_sketch.addConstraint(Sketcher.Constraint('Coincident',2,2,3,1))
outer_sketch.addConstraint(Sketcher.Constraint('Coincident',3,2,0,1))
pad = body.newObject("PartDesign::Pad", "Pad")
pad.Profile = outer_sketch
pad.Length = 1040.0
pad.Type = 0
pad.Reversed = False
body.Tip = pad
doc.recompute()
edge_names = []
for i, e in enumerate(pad.Shape.Edges):
    v0 = e.Vertexes[0].Point
    v1 = e.Vertexes[1].Point
    if abs(v0.x - v1.x) < 1e-6 and abs(v0.y - v1.y) < 1e-6 and abs(v0.z - v1.z) > 100.0:
        edge_names.append("Edge" + str(i+1))
fillet = body.newObject("PartDesign::Fillet", "OuterFillet")
fillet.Base = (pad, edge_names)
fillet.Radius = 1.5
body.Tip = fillet
doc.recompute()
cut_sketch = body.newObject("Sketcher::SketchObject", "CutoutSketch")
cut_sketch.Placement.Base = FreeCAD.Vector(0,0,-520)
all_profiles = []
central = [(13.0,-4.5),(13.0,4.5),(9.23,4.5),(4.73,9.0),(-4.73,9.0),(-9.23,4.5),(-13.0,4.5),(-13.0,-4.5),(-9.23,-4.5),(-4.73,-9.0),(4.73,-9.0),(9.23,-4.5)]
all_profiles.append(central)
top_slot = [(4.5,31.0),(4.5,29.5),(4.5,28.0),(8.5,28.0),(8.5,24.91),(4.59,21.0),(0.5,21.0),(0.0,20.5),(-0.5,21.0),(-4.59,21.0),(-8.5,24.91),(-8.5,28.0),(-4.5,28.0),(-4.5,29.5),(-4.5,31.0)]
all_profiles.append(top_slot)
bottom_slot = []
for p in top_slot:
    bottom_slot.append((p[0], -p[1]))
all_profiles.append(bottom_slot)
side_ur = [(16.0,19.5),(14.5,19.5),(13.0,19.5),(13.0,23.5),(9.91,23.5),(6.0,19.59),(6.0,15.5),(5.5,15.5),(5.5,14.5),(6.0,14.5),(6.0,10.27),(9.77,6.5),(13.0,6.5),(13.0,10.5),(14.5,10.5),(16.0,10.5)]
all_profiles.append(side_ur)
side_lr = []
for p in side_ur:
    side_lr.append((p[0], -p[1]))
all_profiles.append(side_lr)
side_ul = []
for p in side_ur:
    side_ul.append((-p[0], p[1]))
all_profiles.append(side_ul)
side_ll = []
for p in side_ur:
    side_ll.append((-p[0], -p[1]))
all_profiles.append(side_ll)
geo_index = 0
for profile in all_profiles:
    n = len(profile)
    base = geo_index
    for i in range(n):
        p1 = profile[i]
        p2 = profile[(i+1)%n]
        cut_sketch.addGeometry(Part.LineSegment(FreeCAD.Vector(p1[0],p1[1],0), FreeCAD.Vector(p2[0],p2[1],0)), False)
        geo_index = geo_index + 1
    for i in range(n):
        j = (i+1)%n
        cut_sketch.addConstraint(Sketcher.Constraint('Coincident', base+i, 2, base+j, 1))
for (cx,cy,r) in [(11.5,26.5,2.1),(-11.5,26.5,2.1),(11.5,-26.5,2.1),(-11.5,-26.5,2.1),(0.0,15.0,4.0),(0.0,-15.0,4.0)]:
    circle = Part.Circle(FreeCAD.Vector(cx,cy,0), FreeCAD.Vector(0,0,1), r)
    cut_sketch.addGeometry(circle, False)
    geo_index = geo_index + 1
pocket = body.newObject("PartDesign::Pocket", "Pocket")
pocket.Profile = cut_sketch
pocket.Type = 1
pocket.Reversed = False
body.Tip = pocket
doc.recompute()
doc.saveAs("/app/answer.FCStd")
