import FreeCAD, Part, Sketcher, math

doc = FreeCAD.newDocument('FlangedBushing')

params = [
    ['bushing_body_outer_diameter', 150.0],
    ['bushing_body_inner_diameter', 130.0],
    ['bushing_body_length', 640.0],
    ['lower_sleeve_extension_length', 20.0],
    ['top_inner_flange_thickness', 10.0],
    ['top_inner_flange_inner_diameter', 85.0],
    ['bottom_flange_outer_diameter', 190.0],
    ['bottom_flange_thickness', 10.0],
    ['expansion_slit_length', 630.0],
    ['expansion_slit_width', 30.0],
    ['expansion_slit_depth', 5.0],
    ['top_flange_bore_diameter', 100.0],
    ['top_flange_bore_depth', 30.0],
]
P = {}
for item in params:
    P[item[0]] = item[1]

# Spreadsheet with the named parameters; sketch dimensions, attachment
# offsets and feature lengths are bound to it through expressions.
sheet = doc.addObject('Spreadsheet::Sheet', 'Params')
sheet.set('A1', 'Parameter')
sheet.set('B1', 'Value_mm')
row = 2
for item in params:
    cell = 'B' + str(row)
    sheet.set('A' + str(row), item[0])
    sheet.set(cell, str(item[1]))
    sheet.setAlias(cell, item[0])
    row = row + 1
doc.recompute()

body = doc.addObject('PartDesign::Body', 'Body')

xy_plane = None
for ofeat in body.Origin.OriginFeatures:
    tag = ofeat.Name + ' ' + ofeat.Label
    if 'XY_Plane' in tag:
        xy_plane = ofeat
print('XY plane found', xy_plane is not None)

ORIGIN = FreeCAD.Vector(0, 0, 0)
ZDIR = FreeCAD.Vector(0, 0, 1)
L_BODY = P['bushing_body_length']

# Layout along Z (bushing axis):
#   main sleeve z 0 to 640, lower sleeve extension z -20 to 0
#   bottom flange z 0 to 10, radial from sleeve OD out to flange OD
#   top inner lip z 630 to 640, sleeve OD down to lip ID
#   top recess from the top face z 640, 30 deep
#   expansion slit from top face down 630 (to flange top), +X side,
#   flat inner edge 5 inside the sleeve outer surface
feature_specs = [
    ['BushingBodySketch', 'BushingBody', 'PartDesign::Pad', 0.0, '', 'rings',
     ['bushing_body_outer_diameter', 'bushing_body_inner_diameter'], 'bushing_body_length'],
    ['LowerSleeveExtensionSketch', 'LowerSleeveExtension', 'PartDesign::Pad',
     0.0 - P['lower_sleeve_extension_length'], '0 - Params.lower_sleeve_extension_length', 'rings',
     ['bushing_body_outer_diameter', 'bushing_body_inner_diameter'], 'lower_sleeve_extension_length'],
    ['BottomFlangeSketch', 'BottomFlange', 'PartDesign::Pad', 0.0, '', 'rings',
     ['bottom_flange_outer_diameter', 'bushing_body_outer_diameter'], 'bottom_flange_thickness'],
    ['TopInnerFlangeSketch', 'TopInnerFlange', 'PartDesign::Pad',
     L_BODY - P['top_inner_flange_thickness'], 'Params.bushing_body_length - Params.top_inner_flange_thickness', 'rings',
     ['bushing_body_outer_diameter', 'top_inner_flange_inner_diameter'], 'top_inner_flange_thickness'],
    ['TopFlangeBoreSketch', 'TopFlangeBore', 'PartDesign::Pocket',
     L_BODY, 'Params.bushing_body_length', 'rings',
     ['top_flange_bore_diameter'], 'top_flange_bore_depth'],
    ['ExpansionSlitSketch', 'ExpansionSlit', 'PartDesign::Pocket',
     L_BODY, 'Params.bushing_body_length', 'slit',
     [], 'expansion_slit_length'],
]

sketch_list = []
feature_list = []
for spec in feature_specs:
    sk = body.newObject('Sketcher::SketchObject', spec[0])
    if xy_plane is not None:
        sk.AttachmentSupport = [(xy_plane, '')]
        sk.MapMode = 'FlatFace'
        sk.AttachmentOffset = FreeCAD.Placement(FreeCAD.Vector(0, 0, spec[3]), FreeCAD.Rotation())
        if spec[4] != '':
            sk.setExpression('AttachmentOffset.Base.z', spec[4])
    else:
        sk.MapMode = 'Deactivated'
        sk.Placement = FreeCAD.Placement(FreeCAD.Vector(0, 0, spec[3]), FreeCAD.Rotation())
        if spec[4] != '':
            sk.setExpression('Placement.Base.z', spec[4])
    if spec[5] == 'rings':
        for pname in spec[6]:
            gi = sk.addGeometry(Part.Circle(ORIGIN, ZDIR, P[pname] * 0.5), False)
            sk.addConstraint(Sketcher.Constraint('Coincident', gi, 3, -1, 1))
            ci = sk.addConstraint(Sketcher.Constraint('Diameter', gi, P[pname]))
            sk.renameConstraint(ci, pname)
            sk.setExpression('Constraints.' + pname, 'Params.' + pname)
    else:
        r_out = P['bushing_body_outer_diameter'] * 0.5
        x_in = r_out - P['expansion_slit_depth']
        x_out = r_out + P['expansion_slit_depth']
        hw = P['expansion_slit_width'] * 0.5
        pts = [FreeCAD.Vector(x_in, -hw, 0), FreeCAD.Vector(x_out, -hw, 0),
               FreeCAD.Vector(x_out, hw, 0), FreeCAD.Vector(x_in, hw, 0)]
        for i in range(4):
            sk.addGeometry(Part.LineSegment(pts[i], pts[(i + 1) % 4]), False)
        for i in range(4):
            sk.addConstraint(Sketcher.Constraint('Coincident', i, 2, (i + 1) % 4, 1))
        sk.addConstraint(Sketcher.Constraint('Horizontal', 0))
        sk.addConstraint(Sketcher.Constraint('Horizontal', 2))
        sk.addConstraint(Sketcher.Constraint('Vertical', 1))
        sk.addConstraint(Sketcher.Constraint('Symmetric', 0, 1, 3, 1, -1))
        ci = sk.addConstraint(Sketcher.Constraint('DistanceX', -1, 1, 3, 1, x_in))
        sk.renameConstraint(ci, 'slit_inner_edge_radius')
        sk.setExpression('Constraints.slit_inner_edge_radius',
                         'Params.bushing_body_outer_diameter * 0.5 - Params.expansion_slit_depth')
        ci = sk.addConstraint(Sketcher.Constraint('DistanceX', 0, x_out - x_in))
        sk.renameConstraint(ci, 'slit_radial_extent')
        sk.setExpression('Constraints.slit_radial_extent', 'Params.expansion_slit_depth * 2')
        ci = sk.addConstraint(Sketcher.Constraint('DistanceY', 1, 2 * hw))
        sk.renameConstraint(ci, 'expansion_slit_width')
        sk.setExpression('Constraints.expansion_slit_width', 'Params.expansion_slit_width')
    feat = body.newObject(spec[2], spec[1])
    feat.Profile = sk
    feat.Length = P[spec[7]]
    feat.setExpression('Length', 'Params.' + spec[7])
    feat.Refine = True
    doc.recompute()
    sketch_list.append(sk)
    feature_list.append(feat)
    print('feature', spec[1], 'state', feat.State, 'sketch state', sk.State, 'volume', round(feat.Shape.Volume, 1))

if body.Tip is None or body.Tip.Name != feature_list[-1].Name:
    body.Tip = feature_list[-1]
    doc.recompute()

for feat in feature_list:
    bf = feat.BaseFeature
    if bf is None:
        print('feature', feat.Name, 'base None')
    else:
        print('feature', feat.Name, 'base', bf.Name)

for sk in sketch_list:
    sk.Visibility = False
for feat in feature_list:
    if feat.Name != body.Tip.Name:
        feat.Visibility = False
doc.recompute()

bad = []
for o in doc.Objects:
    if 'Invalid' in o.State or 'Error' in o.State:
        bad.append(o.Name)
print('invalid objects', bad)

shape = body.Shape
print('tip', body.Tip.Name)
print('valid', shape.isValid(), 'solids', len(shape.Solids))
print('volume', round(shape.Volume, 1))
bb = shape.BoundBox
print('bbox x', round(bb.XMin, 3), round(bb.XMax, 3))
print('bbox y', round(bb.YMin, 3), round(bb.YMax, 3))
print('bbox z', round(bb.ZMin, 3), round(bb.ZMax, 3))

radii = []
for face in shape.Faces:
    if 'Cylinder' in str(face.Surface):
        rr = round(face.Surface.Radius, 3)
        if rr not in radii:
            radii.append(rr)
radii.sort()
print('cylinder radii', radii)

ro = P['bushing_body_outer_diameter'] * 0.5
ri = P['bushing_body_inner_diameter'] * 0.5
rf = P['bottom_flange_outer_diameter'] * 0.5
rl = max(P['top_inner_flange_inner_diameter'], P['top_flange_bore_diameter']) * 0.5
hw2 = P['expansion_slit_width'] * 0.5
xi = ro - P['expansion_slit_depth']
v_tube = math.pi * (ro * ro - ri * ri) * (P['bushing_body_length'] + P['lower_sleeve_extension_length'])
v_flange = math.pi * (rf * rf - ro * ro) * P['bottom_flange_thickness']
v_lip = math.pi * (ri * ri - rl * rl) * P['top_inner_flange_thickness']
slit_area = hw2 * math.sqrt(ro * ro - hw2 * hw2) + ro * ro * math.asin(hw2 / ro) - xi * 2 * hw2
v_slit = slit_area * P['expansion_slit_length']
v_expected = v_tube + v_flange + v_lip - v_slit
print('expected volume', round(v_expected, 1))

probes = [
    ['slit_gap', FreeCAD.Vector(72, 0, 300), False],
    ['wall_under_slit', FreeCAD.Vector(67, 0, 300), True],
    ['wall_opposite', FreeCAD.Vector(-72, 0, 300), True],
    ['bore_cut_lip', FreeCAD.Vector(0, 46, 635), False],
    ['lip_remaining', FreeCAD.Vector(0, 57, 635), True],
    ['bottom_flange', FreeCAD.Vector(0, 85, 5), True],
    ['lower_extension', FreeCAD.Vector(0, 70, -10), True],
    ['passage', FreeCAD.Vector(0, 0, 300), False],
]
for pr in probes:
    inside = shape.isInside(pr[1], 0.001, True)
    print('probe', pr[0], inside, 'expected', pr[2])

doc.saveAs("/app/answer.FCStd")
print('saved')
