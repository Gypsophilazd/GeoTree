import FreeCAD as App

doc = App.newDocument('answer')
body = doc.addObject('PartDesign::Body', 'Body')
doc.recompute()

base = body.newObject('PartDesign::AdditiveBox', 'BasePlate')
base.Length = 34.75
base.Width = 98.6
base.Height = 3.2
base.Placement.Base = App.Vector(-17.38, -96.79, 0)
doc.recompute()

outer = body.newObject('PartDesign::AdditiveBox', 'OuterWall')
outer.Length = 31.82
outer.Width = 94.99
outer.Height = 17.46
outer.Placement.Base = App.Vector(-15.92, -95.04, 3.2)
doc.recompute()

step = body.newObject('PartDesign::AdditiveBox', 'SteppedInnerWall')
step.Length = 23.19
step.Width = 87.78
step.Height = 3.73
step.Placement.Base = App.Vector(-11.595, -91.36, 20.66)
doc.recompute()

rib1 = body.newObject('PartDesign::AdditiveBox', 'RibLeft')
rib1.Length = 1.6
rib1.Width = 86.7
rib1.Height = 3.2
rib1.Placement.Base = App.Vector(-4.31, -90.88, 24.39)
doc.recompute()

rib2 = body.newObject('PartDesign::AdditiveBox', 'RibRight')
rib2.Length = 1.6
rib2.Width = 86.7
rib2.Height = 3.2
rib2.Placement.Base = App.Vector(2.69, -90.88, 24.39)
doc.recompute()

for i in range(4):
    y_off = i * 24.0
    so = body.newObject('PartDesign::SubtractiveBox', 'SocketOuter_' + str(i))
    so.Length = 29.86
    so.Width = 22.08
    so.Height = 18.5
    so.Placement.Base = App.Vector(-14.93, -94.68 + y_off, 0)
    doc.recompute()
    
    si = body.newObject('PartDesign::AdditiveBox', 'SocketInner_' + str(i))
    si.Length = 22.42
    si.Width = 15.37
    si.Height = 18.5
    si.Placement.Base = App.Vector(-11.14, -91.27 + y_off, 0)
    doc.recompute()
    
    sc1 = body.newObject('PartDesign::SubtractiveBox', 'SmallCavity_' + str(i) + '_Right')
    sc1.Length = 2.47
    sc1.Width = 5.0
    sc1.Height = 8.0
    sc1.Placement.Base = App.Vector(5.79, -88.15 + y_off, 0)
    doc.recompute()
    
    sc2 = body.newObject('PartDesign::SubtractiveBox', 'SmallCavity_' + str(i) + '_Center')
    sc2.Length = 2.47
    sc2.Width = 5.0
    sc2.Height = 8.0
    sc2.Placement.Base = App.Vector(-1.19, -84.04 + y_off, 0)
    doc.recompute()
    
    sc3 = body.newObject('PartDesign::SubtractiveBox', 'SmallCavity_' + str(i) + '_Left')
    sc3.Length = 2.47
    sc3.Width = 5.0
    sc3.Height = 8.0
    sc3.Placement.Base = App.Vector(-8.2, -88.15 + y_off, 0)
    doc.recompute()

doc.recompute()
doc.saveAs('/app/answer.FCStd')
