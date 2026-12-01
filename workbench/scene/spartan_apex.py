"""Aries, reconstructed from Spartan Apex's DECODE engineering portfolio, pp. 3, 6, 8 and 11."""
from mathutils import Matrix
ftc = collection("FTC 18444 | Spartan Apex | Aries")
alloy = material("Aries | waterjet aluminum", (.58,.60,.62), .77, .28)
roller = material("Aries | green printed rollers", (.033,.35,.108), .04,.52)
elastic = material("Aries | natural rubber bands", (.79,.58,.30), 0,.65)
badge = material("Aries | red alliance panel", (.49,.023,.028), .12,.32)
brass = material("Aries | shaft collars", (.60,.37,.082), .70,.33)
felt = material("Aries | charcoal TPU", (.020,.023,.026), .05,.72)
hardboard = material("Aries | cut guide panels", (.24,.146,.066), .02,.67)
hardware = material("Aries | fastener heads", (.18,.20,.21), .69,.31)

# Shape cut sheet in its own Y-Z plane. Each closed inner spline is an actual opening.
def cut_plate(name, side_x, outline, holes, finish, thickness=.018):
    shape = bpy.data.curves.new(name, 'CURVE')
    shape.dimensions = '2D'
    shape.resolution_u = 1
    shape.fill_mode = 'BOTH'
    shape.extrude = thickness / 2
    shape.bevel_depth = .002
    shape.bevel_resolution = 1
    for index, points in enumerate([outline, *holes]):
        area = sum(a*d-b*c for (a,b),(c,d) in zip(points, points[1:]+points[:1]))
        if (area > 0) != (index == 0):
            points = points[::-1]
        path = shape.splines.new('POLY')
        path.points.add(len(points)-1)
        for node,(y,z) in zip(path.points,points):
            node.co = (y,z,0,1)
        path.use_cyclic_u = True
    obj = place(bpy.data.objects.new(name,shape),name,ftc,finish)
    obj.matrix_world = Matrix(((0,0,1,side_x),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
    return obj

def drilled(y,z,r,n=12):
    return [(y+r*math.cos(i*math.tau/n),z+r*math.sin(i*math.tau/n)) for i in range(n)]

outline=[(-.65,.105),(-.65,.83),(-.56,.955),(.49,.955),(.61,.85),(.61,.15),(.52,.085),(-.54,.085)]
windows=[
    [(-.601,.574),(-.595,.81),(-.525,.897),(-.365,.897),(-.29,.746),(-.411,.566)],
    [(-.359,.546),(-.24,.724),(-.094,.708),(.025,.548)],
    [(-.240,.779),(-.30,.900),(.098,.900),(.037,.777),(-.051,.733)],
    [(.111,.739),(.166,.895),(.459,.895),(.529,.819),(.416,.666),(.292,.562),(.163,.566)],
    [(.449,.613),(.555,.759),(.555,.556),(.47,.535)],
    [(-.581,.176),(-.581,.284),(-.474,.361),(-.352,.291),(-.367,.178)],
    [(-.30,.173),(-.295,.293),(-.195,.35),(.042,.35),(.12,.265),(.068,.153),(-.23,.153)],
    [(.141,.157),(.181,.263),(.117,.350),(.297,.350),(.421,.248),(.385,.16)],
    [(.461,.156),(.488,.243),(.432,.329),(.553,.328),(.553,.188)]]
for side in (-1,1):
    x=side*.555
    small=[drilled(y,.926,.011) for y in (-.49,-.35,-.15,.04,.27,.45)]
    cut_plate("Aries | waterjet side plate",x,outline,windows+small,alloy)
    # Two wheel pods and the hex bolts and bearings on the outside of the drive plate.
    for y in (-.445,.424):
        wheel_x=side*.459
        cyl(ftc,"Aries | drive tire",(wheel_x,y,.151),.15,.118,black,(1,0,0),40)
        cyl(ftc,"Aries | wheel face",(side*.522,y,.151),.106,.015,brass,(1,0,0),32)
        for i in range(8):
            a=i*math.tau/8
            cyl(ftc,"Aries | recessed wheel pocket",(side*.534,y+.073*math.cos(a),.151+.073*math.sin(a)),.023,.007,felt,(1,0,0),12)
        cyl(ftc,"Aries | axle boss",(side*.570,y,.219),.048,.027,hardware,(1,0,0),24)
        cyl(ftc,"Aries | axle bolt",(side*.591,y,.219),.022,.014,alloy,(1,0,0),6)
    # Bumper strips frame the side plates and curl around the intake mouth.
    box(ftc,"Aries | side bumper",(x,-.015,.117),(.077,1.01,.080),felt,.022)
    box(ftc,"Aries | intake bumper",(side*.472,-.604,.147),(.193,.107,.155),felt,.032)
    box(ftc,"Aries | red number plate",(side*.578,-.034,.451),(.023,.90,.191),badge,.007)
    number=label(ftc,"Aries | competition number","18444",(side*.592,-.034,.441),.177,white_cool)
    number.data.align_x='CENTER'
    number.data.align_y='CENTER'
    number.rotation_euler.z=side*math.pi/2
    for y,z in [(-.52,.873),(.49,.860),(-.53,.387),(.49,.377),(-.454,.511),(.384,.511),(-.455,.39),(.385,.39)]:
        cyl(ftc,"Aries | plate fastener",(side*.595,y,z),.015,.014,hardware,(1,0,0),8)
    cut_plate("Aries | removable ramp guide",side*.27,
        [(-.45,.254),(-.462,.38),(.294,1.082),(.422,1.093),(.425,.966),(-.255,.258)],
        [[(-.232,.387),(.265,.88),(.204,.748),(-.14,.404)]],hardboard,.014)
    for y,z in ((-.24,.40),(.047,.666),(.30,.935)):
        cyl(ftc,"Aries | bearing flange",(side*.293,y,z),.055,.027,hardware,(1,0,0),24)
        cyl(ftc,"Aries | captive bearing",(side*.31,y,z),.035,.019,brass,(1,0,0),20)

for y,z in [(-.544,.235),(.501,.259),(.496,.841),(-.49,.823)]:
    tube(ftc,"Aries | chassis spacer",(-.554,y,z),(.554,y,z),.022,alloy)
for x in (-.374,.374):
    box(ftc,"Aries | base rail",(x,-.005,.223),(.052,1.04,.065),alloy,.005)
# Two linked midtake rollers. Alternating bands lace across each pair of green printed discs.
for y,z,r in [(-.154,.689,.145),(.197,.982,.124)]:
    tube(ftc,"Aries | roller shaft",(-.357,y,z),(.357,y,z),.024,hardware)
    for side in (-1,1):
        cyl(ftc,"Aries | printed midtake sprocket",(side*.221,y,z),r,.030,roller,(1,0,0),36)
        cyl(ftc,"Aries | midtake hub",(side*.25,y,z),r*.36,.041,roller,(1,0,0),24)
        for k in range(7):
            a=k*math.tau/7
            cyl(ftc,"Aries | sprocket relief",(side*.237,y+.63*r*math.sin(a),z+.63*r*math.cos(a)),.017,.005,felt,(1,0,0),12)
    for k in range(12):
        a=k*math.tau/12
        b=a+(.86 if k%2==0 else -.86)
        tube(ftc,"Aries | laced elastic",(-.224,y+r*math.sin(a),z+r*math.cos(a)),(.224,y+r*math.sin(b),z+r*math.cos(b)),.0078,elastic,8)
for side in (-1,1):
    x=side*.165
    ramp=box(ftc,"Aries | folded ramp",(x,-.022,.527),(.104,.95,.024),alloy,.005)
    ramp.rotation_euler.x=.70
    # The two dark intake wheels sit above the ramp at the rear in the team photograph.
    for xoff in (-.025,.025):
        cyl(ftc,"Aries | black upper roller",(side*.212+xoff,.412,1.061),.13,.053,felt,(1,0,0),36)
    cyl(ftc,"Aries | upper roller hub",(side*.267,.412,1.061),.074,.017,hardware,(1,0,0),24)
    cyl(ftc,"Aries | upper hub collar",(side*.281,.412,1.061),.030,.027,brass,(1,0,0),16)
    cut_plate("Aries | rear axle bracket",side*.307,
        [(.240,.823),(.310,.809),(.461,1.011),(.477,1.067),(.442,1.108),(.383,1.099),(.355,1.034)],
        [drilled(.412,1.061,.026),drilled(.291,.856,.013)],alloy,.021)
    for i in range(6):
        a=i*math.tau/6
        cyl(ftc,"Aries | upper wheel port",(side*.279,.412+.052*math.sin(a),1.061+.052*math.cos(a)),.014,.008,felt,(1,0,0),12)
    box(ftc,"Aries | intake fork",(side*.158,-.542,.31),(.102,.244,.106),felt,.009)
    for y in (-.34,.334):
        cyl(ftc,"Aries | drive motor",(side*.365,y,.325),.066,.12,alloy,(1,0,0),24)
        cyl(ftc,"Aries | motor endbell",(side*.296,y,.325),.063,.024,felt,(1,0,0),20)
    for i,wire in enumerate((black,red,black)):
        cord(ftc,"Aries | harness",[(side*.35,-.37,.35),(side*(.342+i*.015),-.16,.435+i*.03),(side*.39,.112,.426+i*.021),(side*.326,.345,.333)],.009,wire)
box(ftc,"Aries | electronics tray",(0,.236,.249),(.65,.46,.032),felt,.009)
box(ftc,"Aries | control hub",(-.091,.211,.308),(.294,.222,.073),gray,.011)
tube(ftc,"Aries | upper drive shaft",(-.359,.412,1.061),(.359,.412,1.061),.019,hardware)
for sign in (-1,1):
    x=sign*.369
    box(ftc,"Aries | wiring channel",(x,-.008,.414),(.038,.747,.058),alloy,.005)
    for i in range(11):
        cyl(ftc,"Aries | channel perforation",(x,-.332+.064*i,.445),.010,.003,hardware,n=12)
    cord(ftc,"Aries | motor lead",[(x,-.35,.321),(x,-.28,.423),(x+sign*.042,-.16,.484),
        (x+sign*.036,.060,.483),(x+sign*.030,.127,.445)],.010,red)
    for y in (-.23,.02,.17):
        box(ftc,"Aries | wiring clip",(x,y,.466),(.067,.014,.019),felt,.003)
    box(ftc,"Aries | status strip",(sign*.326,.056,.570),(.023,.21,.018),felt,.004)
    diode=material("Aries | blue indicator "+str(sign),(.032,.066,.66),rough=.31,glow=1.1)
    for j in range(6):
        box(ftc,"Aries | blue status LED",(sign*.326,-.027+.032*j,.582),(.014,.014,.004),diode,.002)
ftc_origin=(-5.24,-2.04,0)
bpy.context.view_layer.update()
ftc_transform=Matrix.Translation(Vector(ftc_origin)) @ Matrix.Rotation(math.radians(-16),4,'Z')
for part in ftc.objects:
    part.matrix_world = ftc_transform @ part.matrix_world
empty(nav,"hotspot_ftc",(-5.24,-2.03,.69))
