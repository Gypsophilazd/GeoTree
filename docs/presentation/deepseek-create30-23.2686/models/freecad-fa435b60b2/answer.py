import FreeCAD
doc = FreeCAD.newDocument('Answer')
body = doc.addObject('PartDesign::Body', 'Body')
plate = body.newObject('PartDesign::AdditiveBox', 'ConnectorPlate')
plate.Length = 6.0
plate.Width = 3.5
plate.Height = 2.0
plate.Placement = FreeCAD.Placement(FreeCAD.Vector(-3.0, -1.75, 0.0), FreeCAD.Rotation())
doc.recompute()
stem = body.newObject('PartDesign::AdditiveBox', 'ConnectorStem')
stem.Length = 2.5
stem.Width = 0.5
stem.Height = 5.0
stem.Placement = FreeCAD.Placement(FreeCAD.Vector(-1.25, 1.05, -5.0), FreeCAD.Rotation())
doc.recompute()
slot_box = body.newObject('PartDesign::SubtractiveBox', 'MountingSlotStraight')
slot_box.Length = 1.0
slot_box.Width = 2.0
slot_box.Height = 1.0
slot_box.Placement = FreeCAD.Placement(FreeCAD.Vector(-0.5, 0.3, -3.7), FreeCAD.Rotation())
doc.recompute()
slot_top = body.newObject('PartDesign::SubtractiveCylinder', 'MountingSlotTop')
slot_top.Radius = 0.5
slot_top.Height = 2.0
slot_top.Placement = FreeCAD.Placement(FreeCAD.Vector(0.0, 0.3, -2.7), FreeCAD.Rotation(FreeCAD.Vector(1.0, 0.0, 0.0), -90.0))
doc.recompute()
slot_bottom = body.newObject('PartDesign::SubtractiveCylinder', 'MountingSlotBottom')
slot_bottom.Radius = 0.5
slot_bottom.Height = 2.0
slot_bottom.Placement = FreeCAD.Placement(FreeCAD.Vector(0.0, 0.3, -3.7), FreeCAD.Rotation(FreeCAD.Vector(1.0, 0.0, 0.0), -90.0))
doc.recompute()
body.Tip = slot_bottom
doc.recompute()
doc.saveAs('/app/answer.FCStd')