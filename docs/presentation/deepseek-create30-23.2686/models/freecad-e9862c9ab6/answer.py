import FreeCAD
import Part
import Sketcher
import math

doc = FreeCAD.newDocument('answer')
body = doc.addObject('PartDesign::Body', 'Body')

L = 19.05
R_large = 2.79
L_large = 9.65
R_tip = 1.78
slot_length = 1.27
slot_depth = 0.76

large = body.newObject('PartDesign::AdditiveCylinder', 'LargeCylinder')
large.Radius = R_large
large.Height = L_large
large.Placement = FreeCAD.Placement(FreeCAD.Vector(0, 0, 0), FreeCAD.Rotation())

small_start = L_large - 0.01
small_end = L - R_tip
small = body.newObject('PartDesign::AdditiveCylinder', 'SmallCylinder')
small.Radius = R_tip
small.Height = small_end - small_start
small.Placement = FreeCAD.Placement(FreeCAD.Vector(0, 0, small_start), FreeCAD.Rotation())

tip = body.newObject('PartDesign::AdditiveSphere', 'RoundedTip')
tip.Radius = R_tip
tip.Placement = FreeCAD.Placement(FreeCAD.Vector(0, 0, small_end), FreeCAD.Rotation())

slot_y = 8.0
slot = body.newObject('PartDesign::SubtractiveBox', 'ScrewdriverSlot')
slot.Length = slot_length
slot.Width = slot_y
slot.Height = slot_depth + 0.01
slot.Placement = FreeCAD.Placement(FreeCAD.Vector(-slot_length * 0.5, -slot_y * 0.5, -0.01), FreeCAD.Rotation())

body.Tip = slot
doc.recompute()
doc.saveAs('/app/answer.FCStd')
