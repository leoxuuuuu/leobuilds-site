"""Shop construction and project details. Executed by build.py in the scene's namespace."""
from mathutils import Matrix
import struct

def finish(mat, scale, low, high, grain=(1,1,1), strength=.12, relief=.016, distortion=.15):
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    coord = nodes.new("ShaderNodeTexCoord")
    mapping = nodes.new("ShaderNodeVectorMath")
    mapping.operation = "MULTIPLY"
    mapping.inputs[1].default_value = grain
    links.new(coord.outputs["Object"], mapping.inputs[0])
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 4
    noise.inputs["Roughness"].default_value = .66
    noise.inputs["Distortion"].default_value = distortion
    links.new(mapping.outputs[0],noise.inputs["Vector"])
    ramp=nodes.new("ShaderNodeValToRGB")
    for e,p,v in zip(ramp.color_ramp.elements,(.17,.82),(low,high)):
        e.position=p
        e.color=(*v,1)
    links.new(noise.outputs["Fac"],ramp.inputs[0])
    p=nodes.get("Principled BSDF")
    links.new(ramp.outputs[0],p.inputs["Base Color"])
    bump=nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value=strength
    bump.inputs["Distance"].default_value=relief
    links.new(noise.outputs["Fac"],bump.inputs["Height"])
    links.new(bump.outputs[0],p.inputs["Normal"])
    mat.diffuse_color=(*tuple((a+b)/2 for a,b in zip(low, high)),1)

finish(wood,3,(.29,.133,.053),(.82,.59,.31),(.33,12,5),.17,.011,.9)
finish(edge,5,(.42,.245,.10),(.84,.65,.39),(.34,7,18),.12,.005)
finish(floor,1.7,(.16,.175,.167),(.39,.40,.37),(1,1,1),.27,.035)
finish(wall,6,(.48,.49,.437),(.78,.77,.67),(1,1,1),.21,.035)
finish(gray,87,(.017,.025,.026),(.061,.071,.070),(1,1,1),.23,.003)
finish(black,46,(.009,.011,.012),(.028,.033,.036),(1,1,1),.18,.004)
finish(silver,3,(.28,.31,.32),(.72,.77,.77),(.56,70,65),.12,.002)
finish(rubber,125,(.015,.062,.058),(.041,.12,.108),(1,1,1),.13,.003)
metal=material("Gunmetal anodized",(.056,.067,.064),.78,.28)
steel=material("Zinc plated fasteners",(.54,.58,.56),.83,.26)
ivory=material("Painted linen steel",(.60,.61,.53),.3,.34)
indigo=material("Race blue lacquer",(.016,.023,.155),.4,.23)
walnut=material("Oiled tool handles",(.34,.135,.044),.06,.39)
copper=material("Copper pipe",(.46,.189,.088),.72,.28)
paper=material("Drawing stock",(.835,.815,.697),rough=.76)
muted=material("Forest machine enamel",(.047,.113,.105),.29,.41)
ochre=material("Ochre machine enamel",(.63,.253,.038),.19,.36)
ink=material("Screen printed ink",(.026,.039,.037),rough=.59)
blueprint=material("Drafting ink",(.037,.148,.27),rough=.61)
shade=material("Blue grey exterior glazing",(.43,.57,.62),rough=.34,glow=.48)
strip_light=material("Porcelain task lamps",(.96,.85,.63),glow=4)
denim=material("Indigo powder coat",(.035,.092,.156),.32,.35)

def delete_named(*prefixes):
    for obj in list(room.objects):
        if obj.name.startswith(prefixes):
            bpy.data.objects.remove(obj,do_unlink=True)
delete_named("Floating concrete","Back wall","Left return","Left daylight","Window ","Concrete expansion","Workshop sign","Electrical drawer","Drawer face","Bowed drawer","Tool cabinet","Tool drawer")
# Extend the room beyond the photographer. All windows are real openings.
box(room,"Cast concrete slab",(0,-2,-.19),(48,34,.37),floor,.02)
for x in range(-14,16,3):
    box(room,"Concrete saw cut",(x,-2,-.001),(.013,32,.01),gray,0)
for y in (-11,-6,-1.85,2.55):
    box(room,"Concrete transverse cut",(0,y,-.001),(38,.013,.01),gray,0)
box(room,"Rear masonry wall",(0,4.34,2.35),(32,.32,4.7),wall)
box(room,"Painted wainscot",(0,4.139,.67),(31.9,.08,1.33),muted,.012)
box(room,"Wainscot steel cap",(0,4.086,1.34),(31.9,.056,.029),metal,.006)
box(room,"Coving",(0,4.08,.09),(31.9,.063,.17),metal,.01)
for x in range(-14,15,3):
    box(room,"Clerestory concrete pier",(x,4.34,5.73),(.17,.36,2.12),wall)
    for z in (4.82,5.66,6.57):
        box(room,"Clerestory glazing bar",(x+1.5,4.16,z),(2.99,.105,.067),metal,.009)
    for i in (0,1,2):
        box(room,"Rolled steel sash",(x+i,4.16,5.66),(.052,.10,1.75),metal,.005)
    box(room,"Clerestory sill",(x+1.5,4.12,4.71),(3,.46,.105),ivory,.009)
# Exterior courtyard across the glazing, in soft focus at working distance.
box(room,"Courtyard facade",(0,9.7,4.7),(48,.32,9.4),ivory)
for i in range(-20,20,2):
    box(room,"Factory window across yard",(i,9.49,5.8),(1.32,.07,2.12),shade,.004)
    box(room,"Courtyard window transom",(i,9.44,5.9),(1.33,.05,.046),gray,.002)
for y in (-6,-3,0,3):
    box(room,"West steel window frame",(-7.22,y,3.84),(.16,.092,4.02),metal,.009)
    box(room,"West sash, half bay",(-7.22,y+1.5,3.84),(.1,.054,4.04),metal,.006)
for z in (1.86,3.75,5.85):
    box(room,"West continuous window rail",(-7.22,-.9,z),(.17,12,.077),metal,.01)
box(room,"West window sill",(-7.25,-1,1.8),(.43,13,.14),wood)
box(room,"West brick base",(-7.33,-1,.86),(.25,13,1.72),wall)
box(room,"East wall",(8.5,-2,3.55),(.25,18,7.1),wall)
box(room,"Roof underside",(0,-1,7.02),(33,18,.15),wall)
for x in (-8,-3.7,.6,4.9,9.2):
    box(room,"Roof beam web",(x,-1,6.72),(.10,15,.44),muted,.006)
    for z in (6.50,6.92):
        box(room,"Roof beam flange",(x,-1,z),(.35,15,.06),muted,.008)
for x in (-7.07,-2.05,3.02,7.57):
    box(room,"Rolled column",(x,4.05,3.2),(.14,.13,6.4),muted)
    box(room,"Base shoe",(x,4.0,.045),(.36,.27,.08),steel,.007)
    box(room,"Column web plate",(x,3.96,4.51),(.30,.045,.38),muted,.008)
    for dx in (-.095,.095):
        for z in (4.39,4.63):
            cyl(room,"Structural hex bolt",(x+dx,3.924,z),.031,.043,steel,(0,1,0),6)
for i in range(2):
    z=4.52+i*.092
    tube(room,"Galvanized electrical conduit",(-11,3.97,z),(9,3.97,z),.023,silver)
    for x in (-6.5,-3.3,-.8,2.45,5.56,7.68):
        cyl(room,"Two-hole conduit strap",(x,3.97,z),.031,.045,gray,(1,0,0),12)
for x in (-6.52,-2.13,2.89,7.42):
    cord(room,"Bend to outlet",[(x,3.956,4.49),(x+.14,3.956,4.49),(x+.20,3.956,4.41),(x+.20,3.956,2.32)],.021,silver)
    box(room,"Outlet box",(x+.2,3.95,2.25),(.17,.11,.24),steel,.018)
    for z in (2.20,2.29):
        cyl(room,"Outlet socket",(x+.2,3.889,z),.035,.012,black,(0,1,0),8)
# Architectural fixtures with warm undersides and visible suspension wires.
for x in (-4.75,.25,5.0):
    for xx in (x-1.03,x+1.03):
        tube(room,"Luminaire suspension",(xx,1.80,5.68),(xx,1.80,6.95),.009,metal,8)
    box(room,"Linear task pendant",(x,1.80,5.69),(2.7,.15,.12),metal,.017)
    box(room,"Linear lens",(x,1.80,5.622),(2.61,.114,.021),strip_light,.008)
    light("Pendant light",(x,1.8,5.57),(x,.9,1.4),48,1.55,(1,.81,.58))
# Work cabinets: toes, drawer reveals, finger bars and specific contents.
def cabinet(x,y,w,h,finish_mat,lab):
    base=.12
    box(room,"Plinth",(x,y+.03,base/2),(w-.10,1.06,base),black,.009)
    box(room,"Workshop drawer carcass",(x,y,base+h/2),(w,1.17,h),metal,.012)
    for i,caption in enumerate(lab):
        dh=(h-.065)/len(lab)
        z=base+.039+dh*(i+.5); face=y-.603
        box(room,"Folded drawer front",(x,face,z),(w-.058,.055,dh-.022),finish_mat,.011)
        box(room,"Extruded drawer lip",(x,face-.047,z+dh*.29),(w-.12,.071,.042),steel,.009)
        box(room,"Drawer index sleeve",(x-w*.293,face-.031,z-.055),(.29,.011,.091),paper,.003)
        label(room,"Drawer contents",caption,(x-w*.293-.129,face-.038,z-.072),.035,ink)
cabinet(-5.71,.74,1.62,1.34,denim,["COLLETS","CUTTERS","FIXTURES","GAUGES","STOCK"])
cabinet(-3.90,.74,1.62,1.34,denim,["DOWELS","SOFT JAWS","BLANKS","SETUP"])
cabinet(-1.65,-.24,1.37,1.30,muted,["SPARES","PASSIVES","BREAKOUTS","PROBES","LEADS"])
cabinet(1.13,-.24,1.30,1.30,ivory,["FILAMENT","HARDWARE","SENSORS","TOOLS"])
for x in (-1.65,1.13):
    tube(room,"Bench foot stretcher",(x-.58,-1.18,.32),(x+.58,-1.18,.32),.032,steel)
# Under-rack storage, Kraft cartons with folded lids, seams and stock labels.
for x,w,h,z in ((3.98,.87,.59,.44),(5.02,1.00,.66,.44),(6.02,.77,.47,.44),(5.05,.74,.40,1.10)):
    box(room,"Parts carton",(x,3.12,z+h/2),(w,1.06,h),edge,.012)
    box(room,"Carton lid",(x,3.12,z+h-.016),(w+.03,1.09,.074),wood,.009)
    box(room,"Paper packing tape",(x,3.12,z+h+.027),(.105,1.09,.008),paper,.001)
    box(room,"Bin label",(x,2.584,z+h*.54),(.45,.012,.18),paper,.002)
    label(room,"Printed bin label","COMPONENTS",(x-.193,2.575,z+h*.54+.007),.047,ink)
    for i in range(25):
        if i%5!=1:
            box(room,"Barcode line",(x-.169+i*.013,2.572,z+h*.54-.045),(.006 if i%3 else .012,.003,.045),ink,0)
# Bit index and a collet rack. Shafts have shoulders and dark spiral cutting edges.
box(cnc,"Collet rack",(-6.31,2.37,1.906),(.82,.31,.22),walnut,.016)
for i in range(8):
    x=-6.65+i*.09
    cyl(cnc,"Collet shank",(x,2.36,2.065),.029,.16,steel,n=16)
    cyl(cnc,"End mill in rack",(x,2.36,2.21+i%3*.025),.021,.17+i%3*.05,metal,n=10)
for xx in (-6.28,-3.26):
    for yy in (.42,1.89):
        box(cnc,"Linear bearing block",(xx,yy,2.22),(.23,.25,.13),metal,.011)
    tube(cnc,"Polished Y guide",(xx, .16,2.247),(xx,2.32,2.247),.031,steel)
    box(cnc,"NEMA drive",(xx,2.34,2.31),(.25,.28,.25),black,.018)
    for dy in (-.115,.12):
        box(cnc,"Motor end cap",(xx,2.34+dy,2.31),(.261,.044,.26),silver,.014)
    for yy in (.29,.60,.91,1.22,1.53,1.84,2.15):
        cyl(cnc,"Bed counterbore",(xx,yy,2.218),.024,.013,metal,n=8)
for x in (-5.90,-5.45,-5,-4.55,-4.10,-3.65):
    for z in (3.09,3.29):
        cyl(cnc,"Rail fixing",(x,1.362,z),.019,.014,metal,(0,1,0),8)
for i in range(21):
    x=-4.71+i*.062; z=3.49+.046*math.sin(i/20*math.pi)
    box(cnc,"Cable carrier link",(x,1.54,z),(.055,.12,.077),black,.009)
    cyl(cnc,"Carrier pin",(x,1.474,z),.012,.012,steel,(0,1,0),8)
for z in (2.73,3.01):
    cyl(cnc,"Spindle clamp ring",(-4.86,1.115,z),.169,.058,red)
    box(cnc,"Split clamp ears",(-4.86,.948,z),(.18,.09,.057),red,.006)
    tube(cnc,"Clamp screw",(-4.978,.941,z),(-4.745,.941,z),.017,steel)
for i in range(9):
    cyl(cnc,"Spindle cooling fin",(-4.86,1.115,3.135+i*.018),.143,.007,metal,n=40)
# Flexible dust extraction with raised helical ribs.
def hose(points):
    cord(cnc,"Extraction duct",points,.092,gray)
    path=bpy.data.curves.new("Helical rib centerline","CURVE")
    from mathutils.geometry import interpolate_bezier
    spline=next(o for o in cnc.objects if o.name=="Extraction duct").data.splines[0]
    bez=spline.bezier_points
    coords=[]
    for a,b in zip(bez, list(bez)[1:]):
        coords.extend(interpolate_bezier(a.co,a.handle_right,b.handle_left,b.co,75)[:-1])
    spiral=[]; phase=0
    for a,b in zip(coords,coords[1:]):
        t=(b-a).normalized(); u=t.cross(Vector((0,1,0))).normalized(); v=t.cross(u)
        phase+=(b-a).length*98
        spiral.append(a+.093*(u*math.cos(phase)+v*math.sin(phase)))
    cord(cnc,"Corrugated duct ribs",spiral,.012,silver,False)
    bpy.data.curves.remove(path)
hose([(-4.60,1.10,2.57),(-4.43,1.14,3.22),(-4.04,1.62,3.77),(-3.44,2.58,3.07),(-3.24,3.81,3.22)])
box(cnc,"Machine keypad",(-6.19,.08,2.055),(.49,.29,.093),metal,.015)
for i,m in enumerate((red,ivory,muted)):
    cyl(cnc,"Machine control",(-6.33+i*.139,.073,2.124),.047,.046,m,n=16)
# The actual source mesh (including every disconnected part in the submitted STL).
bpy.ops.wm.stl_import(filepath=str(ROOT/"scene"/"peak-v16.stl"))
race=bpy.context.object
place(race,"PEAK PERFORMANCE V16 | original STL",cnc)
race.data.materials.clear()
for mat in (indigo,white_cool,black):
    race.data.materials.append(mat)
# Connected shells classify wings separately while preserving the user's triangles.
verts=race.data.vertices
for poly in race.data.polygons:
    ctr=poly.center
    poly.material_index=1 if (ctr.x<-158 or ctr.x>-31) else 0
race.scale=(.0103,)*3
race.location=(-4.60,-.075,1.802)
race.rotation_euler.z=math.radians(2)
for dx in (-.43,-1.48):
    wx=-4.60+dx
    for dy in (-.28,.28):
        cyl(cnc,"Prototype wheel",(wx,-.07+dy,1.941),.139,.097,black,(0,1,0),40)
        cyl(cnc,"Axle end",(wx,-.07+dy*1.18,1.941),.039,.019,metal,(0,1,0),14)
# Dust and curled chips concentrated near the clamped blank.
for i in range(65):
    x=rng.gauss(-4.79,.40); y=rng.gauss(.93,.22)
    if abs(y-1.06)<.20 and abs(x+4.85)<.73: continue
    z=2.141
    cord(cnc,"Birch shaving",[(x,y,z),(x+.022,y+.007,z+.015),(x+.041,y+.017,z+.009)],rng.uniform(.003,.008),edge)
# Slope-front lab instrument. Dial scales, sockets and an original trace.
ix,iy,iz=-1.54,1.49,2.16
box(room,"Oscilloscope case",(ix,iy,iz),(.99,.51,.64),ivory,.045)
box(room,"Oscilloscope fascia",(ix,iy-.272,iz),(.945,.042,.574),ivory,.026)
box(room,"Scope CRT bezel",(ix-.12,iy-.301,iz+.029),(.58,.045,.40),gray,.025)
box(room,"Scope phosphor",(ix-.12,iy-.326,iz+.029),(.529,.016,.339),screen,.016)
phosphor=material("Phosphor green",(.19,.58,.33),rough=.29,glow=.9)
for i in range(9):
    x=ix-.365+i*.062
    box(room,"Graticule",(x,iy-.337,iz+.026),(.0025,.003,.31),muted,0)
for j in range(6):
    box(room,"Graticule",(ix-.12,iy-.337,iz-.121+j*.059),(.505,.003,.0025),muted,0)
cord(room,"Illustrative scope trace",[(ix-.368+i*.005,iy-.34,iz+.03+.085*math.sin(i*.145)+.012*math.sin(i*.54)) for i in range(99)],.005,phosphor,False)
for z in (iz+.17,iz+.005,iz-.162):
    for dx in (.24,.365):
        cyl(room,"Instrument knob",(ix+dx,iy-.334,z),.047,.066,metal,(0,1,0),18)
        box(room,"Knob index",(ix+dx,iy-.369,z+.024),(.008,.005,.022),paper,0)
for dx in (-.29,-.06,.12):
    cyl(room,"BNC connector",(ix+dx,iy-.30,iz-.213),.030,.051,steel,(0,1,0),12)
label(room,"Scope legend","OSCILLOSCOPE",(ix-.35,iy-.301,iz+.236),.038,ink)
for i in range(12):
    box(room,"Oscilloscope vent",(ix+.48,iy-.16+i*.028,iz+.009),(.025,.012,.24),black,.004)
# A soldering cradle, the iron lead, brass sponge, solder and hand tools.
box(room,"Solder station",( .01,1.32,1.92),(.43,.51,.29),denim,.026)
cyl(room,"Temperature dial",(.02,1.044,1.953),.068,.044,gray,(0,1,0),20)
box(room,"Iron rest",(.48,1.25,1.79),(.35,.49,.09),metal,.018)
cord(room,"Spiral iron holder",[(.48+.075*math.cos(i*.28),1.10+i*.0024,1.82+i*.00222+.075*math.sin(i*.28)) for i in range(118)],.013,steel,False)
tube(room,"Iron handle",(.48,1.34,2.045),(.48,1.58,2.23),.045,denim)
cord(room,"Iron cord",[(.48,1.58,2.23),(.52,1.72,1.88),(.38,1.68,1.74),(.03,1.59,1.85)],.014,black)
for z in (1.757,1.911):
    cyl(room,"Solder reel flange",(.83,1.39,z),.125,.025,denim)
cyl(room,"Solder wire",(.83,1.39,1.835),.10,.14,steel)
for i in range(9):
    cyl(room,"Solder coil",(.83,1.39,1.766+i*.015),.104,.009,silver)
cord(room,"Loose solder",[(.83,1.49,1.88),(.99,1.52,1.74),(1.15,1.39,1.74),(1.26,1.44,1.76)],.008,steel)
# Machine preparation sheet, with actual diagram linework, border and pencil.
def plan(x,y,z,w,d):
    box(room,"Machining setup sheet",(x,y,z),(w,d,.007),paper,.002)
    for dy in (-1,1):
        box(room,"Drawing border",(x,y+dy*(d/2-.042),z+.006),(w-.08,.004,.003),blueprint,0)
    for dx in (-1,1):
        box(room,"Drawing border",(x+dx*(w/2-.04),y,z+.006),(.004,d-.08,.003),blueprint,0)
    for j in range(2):
        oy=y-.05+j*.16
        for s in (-1,1):
            cord(room,"Projected part outline",[(x-.37,oy+s*.018,z+.008),(x-.24,oy+s*.039,z+.008),(x-.08,oy+s*.085,z+.008),(x+.18,oy+s*.075,z+.008),(x+.36,oy+s*.028,z+.008)],.0035,blueprint,False)
    label(room,"Drawing title","PEAK   /   BODY STUDY",(x-.39,y-d*.37,z+.008),.046,blueprint,False)
plan(-2.0,.13,1.728,.99,.55)
tube(room,"Carpenter pencil",(-2.45,.47,1.743),(-1.81,.59,1.743),.015,ochre,6)
tube(room,"Steel caliper",(-.65,.22,1.776),(-.02,.34,1.776),.022,steel,4)
for x,y in ((-.62,.23),(-.42,.27)):
    box(room,"Caliper measuring jaw",(x,y-.063,1.777),(.037,.17,.033),steel,.004,-.2)
# Exposed wiring, pin headers and socket details in the electronics hardware.
for col in range(2):
    for i in range(10):
        cyl(analyzer,"Pico through pad",(-1.50+i*.042,-.77+(.078 if col else -.078),1.971),.011,.007,gold,n=8)
box(analyzer,"RP2040",(-1.30,-.77,1.983),(.091,.105,.017),black,.005)
for col in range(2):
    for i in range(10):
        box(motion,"ESP pin",( .86+i*.041,.39+(.108 if col else -.108),1.883),(.015,.027,.022),silver,.002)
for i in range(7):
    x=1.24+i*.019
    box(motion,"ESP antenna trace",(x,.39,1.878),(.008,.125-i%2*.022,.006),gold,.001)
for i in range(8):
    box(motion,"Strap weft",(1.25,-.99+i*.038,1.837),(.295,.009,.008),gray,.002)
for i in range(3):
    box(motion,"OLED glyph",(1.00+i*.03,-.48,2.12),(.018,.066-i*.012,.002),white_cool,0)
# More realistic skeletal printer mechanics.
for xx in (4.16,5.98):
    tube(printer,"Z screw",(xx,3.53,2.34),(xx,3.53,3.68),.023,steel)
    for j in range(38):
        cyl(printer,"Z leadscrew thread",(xx,3.53,2.36+j*.034),.027,.013,metal,n=10)
    for yy in (2.50,3.78):
        box(printer,"Extrusion T-channel",(xx+(-.08 if xx<5 else .08),yy-.062,2.95),(.024,.012,1.52),black,.002)
for yy in (2.62,3.39):
    tube(printer,"Y axis shaft",(4.26,yy,2.31),(5.89,yy,2.31),.027,steel)
    for xx in (4.46,5.67):
        cyl(printer,"Bed spring",(xx,yy,2.334),.057,.085,ochre)
cord(printer,"Filament feed",[(5.75,2.86,3.68),(5.56,3.00,3.80),(5.18,2.88,3.69),(5.06,2.70,3.25)],.015,blue)
for i in range(6):
    o=cyl(heads,"Extruder fan blade",(5.05+.05*math.cos(i*math.pi/3),2.46,3.08+.05*math.sin(i*math.pi/3)),.03,.013,black,(0,1,0),10)
    parent_world(o,head)
# Disc rotor cutouts, brake mechanics, roller chain and rear derailleur.
for xx in (3.98,6.30):
    cyl(bike,"Steel disc rotor",(xx,by-.12,.78),.188,.021,steel,(0,1,0),48)
    for i in range(12):
        a=i*math.tau/12
        cyl(bike,"Rotor perforation",(xx+.15*math.cos(a),by-.134,.78+.15*math.sin(a)),.015,.006,metal,(0,1,0),8)
    box(bike,"Disc brake caliper",(xx-.10,by-.144,.923),(.12,.077,.07),metal,.015)
for j in range(5):
    cyl(bike,"Freewheel sprocket",(3.98,by-.156-j*.017,.78),.14-j*.012,.017,metal,(0,1,0),32)
cyl(bike,"Chainring",(4.92,by-.19,.80),.164,.025,metal,(0,1,0),40)
cord(bike,"Drive chain",[(4.92,by-.206,.958),(4.99,by-.206,.938),(5.075,by-.206,.82),(5.05,by-.206,.708),(4.96,by-.206,.638),(4.75,by-.206,.65),(4.10,by-.206,.605),(3.90,by-.206,.65),(3.85,by-.206,.775),(3.90,by-.206,.884),(4.02,by-.206,.911),(4.92,by-.206,.958)],.013,steel)
for i in range(24):
    box(bike,"Chain link plate",(4.01+i*.038,by-.219,.91+i*.002),(.019,.008,.022),metal,.002)
for slip in (0,.042):
    cord(bike,"Brake and sensor harness",[(5.72,by-.32+slip,2.103),(5.96,by-.35+slip,1.95),(5.92,by-.23+slip,1.66),(5.70,by-.14+slip,1.52),(5.32,by-.10+slip,1.19)],.014,black)
# Cockpit frames, tail graphics, gear doors and cabin entry doors on the airliner.
for s in (-1,1):
    for k in range(3):
        box(air,"Cockpit glazing",(3.941+k*.056,3.18+s*(.083+k*.014),4.615+k*.009),(.047,.015,.047),navy,.008)
    for x in (4.10,5.90):
        yy=3.18+s*.15
        cord(air,"Cabin door seam",[(x,yy,4.51),(x,yy,4.64),(x+.060,yy,4.64),(x+.060,yy,4.51),(x,yy,4.51)],.004,gray,False)
    mesh(air,"Tail flash",[(6.01,3.18+s*.006,4.70),(6.30,3.18+s*.006,4.98),(6.33,3.18+s*.006,4.98),(6.11,3.18+s*.006,4.70)],[(0,1,2,3)],livery_green)
# Wall-mounted parts bins and paper references between the machines.
for row in range(2):
    for i in range(5):
        x=.70+i*.29; z=2.82+row*.32
        box(room,"Bin backing rail",(x,3.99,z),(.31,.082,.26),metal,.004)
        box(room,"Bin bottom",(x,3.82,z-.094),(.26,.34,.035),denim,.008)
        for s in (-1,1):
            box(room,"Bin folded wall",(x+s*.122,3.82,z),(.018,.34,.19),denim,.004)
        box(room,"Bin front",(x,3.65,z-.045),(.255,.025,.085),denim,.004)
        box(room,"Bin label",(x,3.632,z-.042),(.11,.007,.042),paper,.001)
for x in (-3.03,-2.78):
    for z in (3.1,3.45,3.8):
        cyl(room,"Pegboard hanging hook",(x,3.95,z),.018,.12,steel,(0,1,0))
for i in range(5):
    x=-6.6+i*.146; low=3.42+i*.048
    tube(room,"Combination wrench",(x,3.89,low),(x,3.89,4.11),.021,steel)
    cyl(room,"Box wrench head",(x,3.89,4.11),.047,.034,steel,(0,1,0),12)
    cyl(room,"Box wrench opening",(x,3.869,4.11),.027,.007,black,(0,1,0),6)
    cyl(room,"Open jaw shoulder",(x,3.89,low),.044,.034,steel,(0,1,0),8)
# Paper technical reference on back wall.
image_panel(room,"Original orthographic reference",ASSETS/"stem-car-plan.jpg",(-2.76,4.13,3.54),.79,.55)
for x in (-3.10,-2.42):
    box(room,"Drawing tape",(x,4.115,3.8),(.14,.015,.047),edge,.002)
