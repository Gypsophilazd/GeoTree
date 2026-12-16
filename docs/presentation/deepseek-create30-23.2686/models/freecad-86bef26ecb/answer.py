import FreeCAD, Part, Sketcher, math
doc = FreeCAD.newDocument('Flywheel')
body = doc.addObject('PartDesign::Body','FlywheelBody')
sk = body.newObject('Sketcher::SketchObject','BaseProfile')
sk.Placement = FreeCAD.Placement(FreeCAD.Vector(0.0,0.0,0.0), FreeCAD.Rotation(FreeCAD.Vector(1.0,0.0,0.0), 90.0))
sk.addGeometry(Part.Arc(FreeCAD.Vector(16.0,9.0,0.0), FreeCAD.Vector(5.0+11.0*math.cos(math.pi/4.0),9.0+11.0*math.sin(math.pi/4.0),0.0), FreeCAD.Vector(5.0,20.0,0.0)), False)
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(5.0,20.0,0.0), FreeCAD.Vector(0.0,20.0,0.0)), False)
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(0.0,20.0,0.0), FreeCAD.Vector(0.0,-20.0,0.0)), False)
sk.addGeometry(Part.LineSegment(FreeCAD.Vector(0.0,-20.0,0.0), FreeCAD.Vector(5.0,-20.0,0.0)), False)
sk.addGeometry(Part.Arc(FreeCAD.Vector(5.0,-20.0,0.0), FreeCAD.Vector(5.0+11.0*math.cos(-math.pi/4.0),-9.0+11.0*math.sin(-math.pi/4.0),0.0), FreeCAD.Vector(16.0,-9.0,0.0)), False)
p = [(16.0,-9.0),(50.0,-9.0),(50.0,-6.0),(60.0,-6.0),(60.0,-2.09),(75.0,-6.11),(80.0,-6.11),(85.0,-9.0),(95.0,-9.0),(100.0,-11.89),(100.0,11.89),(95.0,9.0),(85.0,9.0),(80.0,6.11),(75.0,6.11),(60.0,2.09),(60.0,6.0),(50.0,6.0),(50.0,9.0),(16.0,9.0)]
for i in range(len(p)-1):
    sk.addGeometry(Part.LineSegment(FreeCAD.Vector(p[i][0],p[i][1],0.0), FreeCAD.Vector(p[i+1][0],p[i+1][1],0.0)), False)
rev = body.newObject('PartDesign::Revolution','BaseFlywheel')
rev.Profile = sk
rev.ReferenceAxis = (sk, ['V_Axis'])
rev.Angle = 360.0
doc.recompute()
skc = body.newObject('Sketcher::SketchObject','SpokeCutoutProfile')
Ri = 16.0
Ro = 45.0
Rf = 5.0
Cix = 5.0
Ciy = math.sqrt((Ri+Rf)*(Ri+Rf)-25.0)
Cox = 5.0
Coy = math.sqrt((Ro-Rf)*(Ro-Rf)-25.0)
Cilx = 9.28
Cily = 18.84
Colx = 21.68
Coly = 33.62
A = (Cix*Ri/(Ri+Rf), Ciy*Ri/(Ri+Rf))
B = (Cilx*Ri/(Ri+Rf), Cily*Ri/(Ri+Rf))
C = (13.11,15.62)
D = (25.51,30.40)
E = (Colx*Ro/(Ro-Rf), Coly*Ro/(Ro-Rf))
F = (Cox*Ro/(Ro-Rf), Coy*Ro/(Ro-Rf))
G = (0.0,Coy)
H = (0.0,Ciy)
sx = A[0]+B[0]
sy = A[1]+B[1]
sn = math.sqrt(sx*sx+sy*sy)
mAB = (sx/sn*Ri, sy/sn*Ri)
vx1 = B[0]-Cilx
vy1 = B[1]-Cily
vx2 = C[0]-Cilx
vy2 = C[1]-Cily
sx = vx1+vx2
sy = vy1+vy2
sn = math.sqrt(sx*sx+sy*sy)
mBC = (Cilx+sx/sn*Rf, Cily+sy/sn*Rf)
vx1 = D[0]-Colx
vy1 = D[1]-Coly
vx2 = E[0]-Colx
vy2 = E[1]-Coly
sx = vx1+vx2
sy = vy1+vy2
sn = math.sqrt(sx*sx+sy*sy)
mDE = (Colx+sx/sn*Rf, Coly+sy/sn*Rf)
sx = E[0]+F[0]
sy = E[1]+F[1]
sn = math.sqrt(sx*sx+sy*sy)
mEF = (sx/sn*Ro, sy/sn*Ro)
vx1 = F[0]-Cox
vy1 = F[1]-Coy
vx2 = G[0]-Cox
vy2 = G[1]-Coy
sx = vx1+vx2
sy = vy1+vy2
sn = math.sqrt(sx*sx+sy*sy)
mFG = (Cox+sx/sn*Rf, Coy+sy/sn*Rf)
vx1 = H[0]-Cix
vy1 = H[1]-Ciy
vx2 = A[0]-Cix
vy2 = A[1]-Ciy
sx = vx1+vx2
sy = vy1+vy2
sn = math.sqrt(sx*sx+sy*sy)
mHA = (Cix+sx/sn*Rf, Ciy+sy/sn*Rf)
skc.addGeometry(Part.Arc(FreeCAD.Vector(A[0],A[1],0.0), FreeCAD.Vector(mAB[0],mAB[1],0.0), FreeCAD.Vector(B[0],B[1],0.0)), False)
skc.addGeometry(Part.Arc(FreeCAD.Vector(B[0],B[1],0.0), FreeCAD.Vector(mBC[0],mBC[1],0.0), FreeCAD.Vector(C[0],C[1],0.0)), False)
skc.addGeometry(Part.LineSegment(FreeCAD.Vector(C[0],C[1],0.0), FreeCAD.Vector(D[0],D[1],0.0)), False)
skc.addGeometry(Part.Arc(FreeCAD.Vector(D[0],D[1],0.0), FreeCAD.Vector(mDE[0],mDE[1],0.0), FreeCAD.Vector(E[0],E[1],0.0)), False)
skc.addGeometry(Part.Arc(FreeCAD.Vector(E[0],E[1],0.0), FreeCAD.Vector(mEF[0],mEF[1],0.0), FreeCAD.Vector(F[0],F[1],0.0)), False)
skc.addGeometry(Part.Arc(FreeCAD.Vector(F[0],F[1],0.0), FreeCAD.Vector(mFG[0],mFG[1],0.0), FreeCAD.Vector(G[0],G[1],0.0)), False)
skc.addGeometry(Part.LineSegment(FreeCAD.Vector(G[0],G[1],0.0), FreeCAD.Vector(H[0],H[1],0.0)), False)
skc.addGeometry(Part.Arc(FreeCAD.Vector(H[0],H[1],0.0), FreeCAD.Vector(mHA[0],mHA[1],0.0), FreeCAD.Vector(A[0],A[1],0.0)), False)
pocket = body.newObject('PartDesign::Pocket','SpokeCutout')
pocket.Profile = skc
pocket.Type = 0
pocket.Length = 50.0
pocket.Midplane = True
doc.recompute()
pattern = body.newObject('PartDesign::PolarPattern','SpokePattern')
pattern.Originals = [pocket]
pattern.Axis = (body.Origin.OriginFeatures[2], [''])
pattern.Angle = 360.0
pattern.Occurrences = 7
body.Tip = pattern
doc.recompute()
doc.saveAs('/app/answer.FCStd')