import FreeCAD as App
import Part
import Sketcher
import math
doc = App.newDocument('answer')
body = doc.addObject('PartDesign::Body', 'Body')
add_boxes = [
('UpperCross', -32.0, -14.0, 28.5, 64.0, 28.0, 42.0),
('Stem', -25.4, -14.0, -43.51, 50.8, 28.0, 72.02),
('LowerFoot', -32.0, -14.0, -70.5, 64.0, 28.0, 27.0),
('UpperLugR', 31.9, -14.0, 28.5, 11.1, 28.0, 31.8),
('UpperLugL', -43.0, -14.0, 28.5, 11.1, 28.0, 31.8),
('LowerLugR', 31.9, -14.0, -57.9, 11.1, 28.0, 14.4),
('LowerLugL', -43.0, -14.0, -57.9, 11.1, 28.0, 14.4),
('SecondaryPad', -13.0, 13.98, -70.5, 26.0, 12.02, 5.0)
]
for i in range(len(add_boxes)):
    name,x,y,z,L,W,H = add_boxes[i]
    obj = body.newObject('PartDesign::AdditiveBox', name)
    obj.Length = L
    obj.Width = W
    obj.Height = H
    obj.Placement.Base = App.Vector(x,y,z)
sub_boxes = [
('RecessA', -13.0, -8.0, -65.5, 26.0, 22.0, 105.0),
('RecessB', -16.0, -8.0, -62.5, 32.0, 22.0, 99.0),
('StemCutR', 21.4, -7.5, 0.8, 5.0, 17.0, 27.7),
('StemCutL', -26.4, -7.5, 0.8, 5.0, 17.0, 27.7),
('ShallowRecess', -25.4, 12.1, 22.5, 50.8, 2.0, 6.0),
('FrontWindow', -8.0, -14.1, 2.5, 16.0, 6.2, 24.0),
('LugSquareR', 28.9, -14.1, 45.3, 15.2, 15.2, 15.0),
('LugSquareL', -44.1, -14.1, 45.3, 15.2, 15.2, 15.0),
('LugRectR', 28.9, -14.1, -57.9, 15.2, 15.2, 10.0),
('LugRectL', -44.1, -14.1, -57.9, 15.2, 15.2, 10.0),
('PocketUL', -38.0, 9.0, 34.45, 4.0, 5.2, 10.0),
('PocketUR', 34.0, 9.0, 34.45, 4.0, 5.2, 10.0),
('PocketLL', -38.0, 9.0, -55.55, 4.0, 5.2, 10.0),
('PocketLR', 34.0, 9.0, -55.55, 4.0, 5.2, 10.0),
('TopNarrow', -7.5, -15.0, 62.5, 15.0, 30.0, 5.0)
]
for i in range(len(sub_boxes)):
    name,x,y,z,L,W,H = sub_boxes[i]
    obj = body.newObject('PartDesign::SubtractiveBox', name)
    obj.Length = L
    obj.Width = W
    obj.Height = H
    obj.Placement.Base = App.Vector(x,y,z)
N = 8
for i in range(N):
    z0 = 60.3
    z1 = 70.5
    dz = (z1 - z0) / N
    z_low = z0 + i * dz
    z_high = z_low + dz
    Y_max = -14.0 + 15.0 * (z_high - z0) / (z1 - z0)
    name = 'TriCut' + str(i)
    obj = body.newObject('PartDesign::SubtractiveBox', name)
    obj.Length = 66.0
    obj.Width = Y_max - (-14.1)
    obj.Height = dz
    obj.Placement.Base = App.Vector(-33.0, -14.1, z_low)
cyl_list = [
('RecessCyl1', 3.0, 22.0, -13.0, 14.0, 36.5, 'X90'),
('RecessCyl2', 3.0, 22.0, 13.0, 14.0, 36.5, 'X90'),
('RecessCyl3', 3.0, 22.0, -13.0, 14.0, -62.5, 'X90'),
('RecessCyl4', 3.0, 22.0, 13.0, 14.0, -62.5, 'X90'),
('SideHoleA', 1.4, 60.0, -30.0, -7.98, -6.5, 'Y90'),
('SideHoleB', 1.4, 60.0, -30.0, 0.72, -41.0, 'Y90'),
('BottomHoleA', 1.5, 40.0, 0.0, -1.5, -75.0, 'None'),
('BottomHoleB', 1.5, 40.0, 0.0, -16.5, -75.0, 'None'),
('MountHole1', 3.5, 7.5, 24.5, 14.0, 65.7, 'X90'),
('MountHole2', 3.5, 7.5, -24.5, 14.0, 65.7, 'X90'),
('MountHole3', 3.5, 7.5, 24.5, 14.0, -62.9, 'X90'),
('MountHole4', 3.5, 7.5, -24.5, 14.0, -62.9, 'X90')
]
for i in range(len(cyl_list)):
    name,r,h,x,y,z,ax = cyl_list[i]
    obj = body.newObject('PartDesign::SubtractiveCylinder', name)
    obj.Radius = r
    obj.Height = h
    obj.Placement.Base = App.Vector(x,y,z)
    if ax == 'X90':
        obj.Placement.Rotation = App.Rotation(App.Vector(1,0,0), 90)
    elif ax == 'Y90':
        obj.Placement.Rotation = App.Rotation(App.Vector(0,1,0), 90)
doc.recompute()
doc.saveAs('/app/answer.FCStd')