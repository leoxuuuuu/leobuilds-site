"""Create the editable Blender workshop and generate the local web assets."""
import math
import json
import random
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "public" / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rng = random.Random(19)


def material(name, color, metal=0, rough=.45, glow=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    p.inputs["Emission Color"].default_value = (*color, 1)
    p.inputs["Emission Strength"].default_value = glow
    return m


wall = material("Warm chalk", (.78, .81, .81))
floor = material("Pale concrete", (.45, .49, .51), rough=.79)
blue = material("Workshop cobalt", (.025, .15, .52), .18)
navy = material("Ink blue", (.024, .044, .075))
gray = material("Graphite powder coat", (.057, .072, .086), .24)
black = material("Soft black rubber", (.014, .019, .023), rough=.8)
silver = material("Brushed aluminum", (.48, .56, .63), .68)
white = material("Warm polymer", (.9, .87, .76))
white_cool = material("White enamel", (.91, .93, .92), .12)
wood = material("Birch veneer", (.66, .43, .23), rough=.5)
edge = material("Birch plywood edging", (.83, .62, .39))
rubber = material("Petrol blue bench mat", (.022, .14, .18), rough=.85)
red = material("Red anodized carriage", (.53, .055, .05), .30)
yellow = material("Ochre cable and details", (.85, .48, .052))
gold = material("Gold livery paint", (.74, .38, .048), .18)
green = material("Olive solder mask", (.075, .15, .045), .08)
pico = material("Pico green", (.035, .35, .13))
mint = material("Terminal block green", (.13, .43, .24))
pine = material("Cream olive bike frame", (.62, .65, .40), .27)
glass = material("Daylight window", (.68, .83, .96), rough=.24, glow=.36)
lit = material("Task LEDs", (.9, .91, .78), glow=2)
screen = material("Standby screen", (.012, .02, .036), .12, .25)
cyan = material("Cyan display", (.06, .53, .83), glow=.65)
livery_green = material("Livery deep green", (.024, .12, .075), .22)


def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c


room = collection("Workshop architecture and furniture")
cnc = collection("STEM Racing and CNC")
analyzer = collection("DC analyzer breadboard")
pcb = collection("DC analyzer KiCad board")
motion = collection("MotionTrack")
printer = collection("FDM printer")
bike = collection("Stealth e-bike")
asic = collection("UWASIC monitor")
air = collection("PMDG livery")
laptop = collection("Profile laptop")
lights = collection("Lighting and camera")
nav = collection("Web hotspot anchors")
heads = collection("FDM moving print head")


def place(o, name, c, m=None):
    o.name = name
    for old in tuple(o.users_collection):
        old.objects.unlink(o)
    c.objects.link(o)
    if m:
        o.data.materials.append(m)
    return o


def bevel(o, amount):
    if amount:
        mod = o.modifiers.new("Machined edges", "BEVEL")
        mod.width = amount
        mod.segments = 2
        mod = o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
        mod.keep_sharp = True
    return o


def box(c, name, p, size, m, radius=.025, angle=0):
    x,y,z=(v/2 for v in size)
    data=bpy.data.meshes.new(name)
    data.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    data.update()
    o=bpy.data.objects.new(name,data)
    o.location=p
    o.rotation_euler.z = angle
    return bevel(place(o, name, c, m), radius)


def cyl(c, name, p, radius, length, m, axis=(0, 0, 1), n=24):
    coords=[(radius*math.cos(i*math.tau/n),radius*math.sin(i*math.tau/n),z) for z in (-length/2,length/2) for i in range(n)]
    faces=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    data=bpy.data.meshes.new(name)
    data.from_pydata(coords,[],faces)
    data.update()
    if n>=16:
        for poly in list(data.polygons)[2:]: poly.use_smooth=True
    o=bpy.data.objects.new(name,data)
    o.location=p
    o.rotation_euler = Vector(axis).to_track_quat("Z", "Y").to_euler()
    return place(o, name, c, m)


def tube(c, name, a, b, radius, m, n=16):
    v = Vector(b) - Vector(a)
    return cyl(c, name, (Vector(a)+Vector(b))*.5, radius, v.length, m, v, n)


def cord(c, name, points, radius, m, smooth=True):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = radius
    data.bevel_resolution = 2
    if smooth:
        s = data.splines.new("BEZIER")
        s.bezier_points.add(len(points)-1)
        for q, p in zip(s.bezier_points, points):
            q.co = p
            q.handle_left_type = q.handle_right_type = "AUTO"
    else:
        s = data.splines.new("POLY")
        s.points.add(len(points)-1)
        for q, p in zip(s.points, points):
            q.co = (*p, 1)
    return place(bpy.data.objects.new(name, data), name, c, m)


def mesh(c, name, vertices, faces, m, radius=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(vertices, [], faces)
    data.update()
    return bevel(place(bpy.data.objects.new(name, data), name, c, m), radius)


def label(c, name, message, p, size, m, vertical=True):
    data = bpy.data.curves.new(name, "FONT")
    data.body = message
    data.size = size
    o = place(bpy.data.objects.new(name, data), name, c, m)
    o.location = p
    if vertical:
        o.rotation_euler.x = math.pi/2
    return o


def image_panel(c, name, path, center, width, height):
    x,y,z = center
    m = material(name, (.7,.7,.7), rough=.83)
    if path.exists():
        img = bpy.data.images.load(str(path), check_existing=True)
        img.pack()
        node = m.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = img
        m.node_tree.links.new(node.outputs["Color"], m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    v = [(x-width/2,y,z-height/2),(x+width/2,y,z-height/2),(x+width/2,y,z+height/2),(x-width/2,y,z+height/2)]
    o = mesh(c,name,v,[(0,1,2,3)],m)
    uv = o.data.uv_layers.new()
    for loop, q in zip(uv.data, [(0,0),(1,0),(1,1),(0,1)]):
        loop.uv = q
    return o


def rings(c, name, origin, axis, stations, material_, facets=20):
    direction = Vector(axis).normalized()
    side = direction.cross(Vector((0,0,1))).normalized()
    if not side.length:
        side = Vector((1,0,0))
    up = side.cross(direction)
    v = []
    for s, w, h in stations:
        for index in range(facets):
            a = math.tau*index/facets
            v.append(Vector(origin)+direction*s+side*(w*math.cos(a))+up*(h*math.sin(a)))
    faces = [tuple(reversed(range(facets)))]
    for k in range(len(stations)-1):
        for i in range(facets):
            j = (i+1)%facets
            faces.append((k*facets+i,k*facets+j,(k+1)*facets+j,(k+1)*facets+i))
    faces.append(tuple(range(len(v)-facets,len(v))))
    o = mesh(c,name,v,faces,material_)
    for f in o.data.polygons[1:-1]:
        f.use_smooth = True
    return o


def empty(c, name, p):
    o = place(bpy.data.objects.new(name,None),name,c)
    o.location = p
    o.empty_display_size = .18
    return o


def parent_world(o, p):
    o.parent = p
    o.matrix_parent_inverse = p.matrix_world.inverted()


def light(name, p, target, energy, size, color):
    data = bpy.data.lights.new(name,"AREA")
    data.energy, data.shape, data.size, data.color = energy,"DISK",size,color
    o = place(bpy.data.objects.new(name,data),name,lights)
    o.location = p
    o.rotation_euler = (Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()


def bench(x, y, w, d, z, key):
    box(room,key+" birch top",(x,y,z),(w,d,.19),wood,.035)
    for i in range(4):
        box(room,key+" plywood ply",(x,y-d/2-.004,z-.065+i*.032),(w-.05,.014,.008),edge,.002)
    for xx in (x-w/2+.17,x+w/2-.17):
        for yy in (y-d/2+.14,y+d/2-.14):
            box(room,key+" graphite leg",(xx,yy,(z-.09)/2),(.14,.14,z-.09),gray)
            box(room,key+" foot",(xx,yy,.04),(.21,.21,.065),black)
        box(room,key+" lower crossbar",(xx,y,.42),(.1,d-.26,.085),gray)
    box(room,key+" stretch rail",(x,y+d/2-.14,.54),(w-.36,.1,.09),gray)


box(room,"Floating concrete plinth",(0,0,-.20),(14.7,8.8,.38),floor,.12)
box(room,"Back wall",(0,4.22,2.65),(14.7,.21,5.3),wall,.03)
box(room,"Left return",(-7.24,2.77,2.65),(.18,2.8,5.3),wall,.03)
box(room,"Back wall cobalt baseboard",(0,4.08,.13),(14.5,.085,.24),blue,.02)
box(room,"Left daylight window",(-7.126,2.75,3.57),(.04,2.42,2.32),glass,.03)
for yy in (1.52,2.75,3.98):
    box(room,"Window vertical mullion",(-7.09,yy,3.57),(.10,.07,2.43),white_cool)
for zz in (2.38,3.57,4.76):
    box(room,"Window horizontal mullion",(-7.09,2.75,zz),(.10,2.51,.075),white_cool)
for xx in (-5,-3,-1,1,3,5):
    box(room,"Concrete expansion joint",(xx,.15,-.005),(.014,8.17,.006),wall,.0)
bench(-4.7,.835,4.15,3.78,1.69,"Manufacturing bench")
bench(-.07,.3,5.0,3.43,1.62,"Electronics bench")
bench(.1,3.06,5.3,1.53,2.05,"Verification desk")
for xx in (3.45,6.77):
    for yy in (2.34,3.95):
        box(room,"Shelf upright",(xx,yy,2.53),(.12,.12,5),gray)
for zz in (.36,2.0,4.1):
    box(room,"Birch shelf",(5.11,3.15,zz),(3.47,1.91,.15),wood)
    box(room,"Shelf cobalt rail",(5.11,2.18,zz-.034),(3.44,.10,.09),blue)
box(room,"Electrical drawer cabinet",(-1.82,.77,.81),(1.04,1.4,1.45),blue,.045)
for zz in (.38,.75,1.12):
    box(room,"Drawer face",(-1.82,.051,zz),(.96,.07,.31),navy,.022)
    box(room,"Bowed drawer pull",(-1.82,-.012,zz),(.38,.08,.043),silver,.015)
for xx in (-5.95,-4.95,-3.95):
    box(room,"Tool cabinet drawer", (xx,1.46,.92),(.82,1.2,.62),gray,.038)
    box(room,"Tool drawer pull", (xx,.83,.94),(.40,.065,.055),silver,.014)
box(room,"Pegboard panel",(-4.64,4.065,3.42),(4.55,.13,2.31),gray,.045)
for row in range(10):
    for column in range(20):
        cyl(room,"Pegboard hole",(-6.73+column*.219,3.991,2.43+row*.218),.015,.008,black,(0,1,0),8)
box(room,"Workshop sign backer",(-.23,4.066,4.52),(4.34,.08,.71),navy,.06)
label(room,"Workshop sign lettering","XU  /  WORKBENCH",(-2.20,4.014,4.43),.36,white_cool)
for xx in (-6.56,-2.98,2.79):
    tube(room,"Task lamp upright",(xx,2.63,1.77),(xx,2.63,3.58),.045,gray)
    tube(room,"Task lamp reach",(xx,2.63,3.58),(xx,1.89,3.36),.045,gray)
    box(room,"Task light housing",(xx,1.87,3.33),(.38,.23,.11),navy)
    box(room,"Task light diffuser",(xx,1.87,3.26),(.32,.18,.025),lit,.014)
    light("Task pool",(xx,1.87,3.19),(xx,1.2,1.7),9,.45,(1,.9,.73))
for i in range(5):
    xx = -6.55+i*.34
    tube(room,"Hanging hex driver",(xx,3.93,2.7),(xx,3.93,3.19),.032,silver)
    cyl(room,"Driver handle",(xx,3.93,2.73),.052,.25,blue)

# CNC router, clamped stock, cars, and actual CFD image.
box(cnc,"Router bed",(-4.77,1.22,1.92),(3.47,2.21,.25),gray,.06)
box(cnc,"Spoilboard",(-4.77,1.15,2.082),(2.91,1.91,.1),wood)
for i in range(9):
    box(cnc,"Spoilboard T slot",(-6.05+i*.32,1.15,2.137),(.022,1.82,.009),gray,.001)
for xx in (-6.27,-3.27):
    box(cnc,"Linear extrusion",(xx,1.24,2.12),(.16,2.08,.17),silver)
    box(cnc,"Gantry side plate",(xx,1.55,2.73),(.19,.38,1.06),gray,.044)
    for zz in (2.41,2.78,3.08):
        cyl(cnc,"Gantry cap screw",(xx,1.345,zz),.042,.023,silver,(0,1,0))
box(cnc,"Gantry extrusion",(-4.77,1.55,3.19),(3.06,.28,.33),gray)
for zz in (3.09,3.29):
    box(cnc,"Gantry carriage track",(-4.77,1.391,zz),(2.95,.05,.035),silver)
box(cnc,"Red spindle carriage",(-4.86,1.32,3.07),(.48,.23,.65),red,.045)
cyl(cnc,"Router motor",(-4.86,1.115,2.9),.158,.54,gray)
cyl(cnc,"Spindle collet",(-4.86,1.115,2.59),.09,.13,silver)
cyl(cnc,"End mill",(-4.86,1.115,2.44),.035,.19,silver)
cord(cnc,"Router energy chain",[(-4.86,1.26,3.38),(-4.56,1.48,3.51),(-3.7,1.54,3.49),(-3.27,1.7,3.22)],.047,black)
box(cnc,"Wooden car blank",(-4.85,1.06,2.247),(1.42,.37,.22),edge,.022)
for xx in (-5.48,-4.23):
    box(cnc,"Blue hold-down clamp",(xx,1.25,2.30),(.155,.47,.09),blue)
    cyl(cnc,"Clamp knob",(xx,1.44,2.35),.076,.075,black,n=12)
box(cnc,"CFD sheet mount",(-4.29,3.923,3.59),(2.18,.047,1.51),white_cool)
image_panel(cnc,"Actual CFD streamlines",ASSETS/"stem-cfd-streamlines.jpg",(-4.29,3.893,3.63),1.99,1.20)
label(cnc,"CFD print caption","CFD  /  FLOW STUDY",(-5.24,3.889,2.92),.135,navy)


# Electronics mat, breadboard and the KiCad-inspired alternate stage.
box(room,"Electronics mat",(-.23,-.51,1.739),(4.37,1.92,.042),rubber,.055)
box(analyzer,"Breadboard base",(-.99,-.82,1.814),(1.57,.77,.125),white_cool,.045)
for row in range(8):
    for col in range(24):
        cyl(analyzer,"Breadboard socket",(-1.71+col*.063,-1.123+row*.086,1.879),.014,.006,gray,n=8)
for dy, m in ((-.36,red),(.36,blue)):
    box(analyzer,"Breadboard power stripe",(-.99,-.82+dy,1.88),(1.45,.014,.009),m,.001)
box(analyzer,"Pico dev board",(-1.31,-.77,1.926),(.45,.22,.08),pico)
box(analyzer,"Pico USB port",(-1.52,-.77,1.98),(.10,.134,.06),silver)
box(analyzer,"INA226 breakout",(-.67,-.66,1.921),(.26,.20,.06),blue)
box(analyzer,"OLED PCB",(-.60,-1.06,1.936),(.34,.24,.067),blue)
box(analyzer,"OLED glass",(-.60,-1.075,1.977),(.27,.155,.025),screen)
label(analyzer,"OLED demo label","DC",( -.695,-1.11,1.995),.093,cyan,False)
for i,m in enumerate((red,yellow,pico,cyan,black,blue)):
    x=-1.55+i*.14
    cord(analyzer,"Jumper",[ (x,-.63,1.89),(x-.03,-.37,2.15+(i%3)*.05),(x+.35,-.59,1.89)],.016,m)

x,y,z=-.99,-.82,1.824
box(pcb,"Olive analyzer PCB",(x,y,z),(1.5,.98,.047),green,.024)
box(pcb,"Raspberry Pi Pico",(x-.31,y,z+.085),(.29,.65,.07),pico,.024)
box(pcb,"RP2040 package",(x-.31,y-.02,z+.126),(.14,.15,.026),black,.004)
box(pcb,"Pico USB connector",(x-.31,y+.289,z+.143),(.16,.11,.05),silver,.009)
for dy in (-.23,-.16,-.09,-.02,.05,.12,.19,.26):
    for dx in (-.435,-.185):
        cyl(pcb,"Header pad",(x+dx,y+dy,z+.125),.019,.011,silver,n=8)
for dx,dy in ((-.61,-.27),(.61,-.28),(.61,.32)):
    box(pcb,"Screw terminal block",(x+dx,y+dy,z+.15),(.19,.235,.24),mint,.018)
    for k in (-.05,.05):
        cyl(pcb,"Terminal screw",(x+dx,y+dy+k,z+.279),.035,.021,silver)
        box(pcb,"Screw slot",(x+dx,y+dy+k,z+.291),(.056,.008,.006),black,.002)
for dx,dy in ((-.01,-.24),(.15,-.06),(.26,.08),(.26,.24),(.42,.2),(.15,.31),(.03,.14)):
    cyl(pcb,"Blue test loop base",(x+dx,y+dy,z+.065),.03,.074,blue,n=12)
    cord(pcb,"Metal test loop",[(x+dx-.013,y+dy,z+.09),(x+dx,y+dy,z+.15),(x+dx+.013,y+dy,z+.09)],.006,silver)
for i in range(4):
    ox=.05+i*.08
    cord(pcb,"Kelvin and signal traces",[(x+ox,y+.34,z+.026),(x+ox,y+.19,z+.026),(x+ox-.18,y+.01,z+.026),(x-.18,y+.01,z+.026)],.008,navy,False)
for dx in (-.67,.67):
    for dy in (-.42,.42):
        cyl(pcb,"Mount pad",(x+dx,y+dy,z+.028),.038,.01,gold,n=12)
        cyl(pcb,"Mount hole impression",(x+dx,y+dy,z+.034),.021,.009,navy,n=12)
label(pcb,"Board silkscreen","POWER ANALYZER V1",(x-.37,y-.42,z+.033),.057,white_cool,False)
for o in pcb.objects:
    o.hide_render=True

# The sculpted wearable, fabric strap, loose wiring and phone.
box(motion,"Wearable strap",(1.25,-.53,1.791),(.32,1.02,.085),black,.046)
for i in range(9):
    box(motion,"Woven strap line",(1.12+i*.032,-.52,1.835),(.011,.94,.006),gray,.003)
rings(motion,"Wearable main shell",(1.17,-.49,1.91),(1,0,0),
      [(-.55,.21,.061),(-.49,.26,.12),(-.28,.25,.13),(.25,.22,.13),(.48,.21,.098),(.53,.16,.054)],white,16)
box(motion,"Raised shell lid",(1.08,-.49,2.046),(.73,.37,.10),white_cool,.07)
box(motion,"OLED recess",(1.06,-.48,2.098),(.24,.19,.023),navy,.025)
box(motion,"OLED lit area",(1.06,-.48,2.112),(.185,.145,.011),cyan,.017)
box(motion,"Tactile side switch",(1.50,-.65,2.058),(.075,.06,.039),black,.015)
box(motion,"Exposed layout tray",(1.13,.36,1.779),(1.07,.49,.079),white,.05)
box(motion,"ESP32 board",(1.06,.39,1.84),(.47,.226,.062),gray)
box(motion,"ESP32 shield",(1.00,.39,1.882),(.18,.16,.04),silver,.008)
for i,m in enumerate((yellow,red,pico,blue)):
    cord(motion,"Wearable wiring",[(.72+i*.10,.25,1.82),(.81+i*.16,.14,1.999),(1.38+i*.02,.34,1.855)],.015,m)
phone = box(motion,"iPhone body",(1.96,-.95,1.817),(.48,.88,.10),navy,.055,.18)
box(motion,"iPhone display",(1.96,-.95,1.876),(.435,.825,.024),screen,.045,.18)
label(motion,"Phone heading","Motion Log",(1.78,-.77,1.894),.070,white_cool,False)
for i in range(4):
    box(motion,"Phone workout row",(1.96,-.83-i*.114,1.89),(.27,.048,.007),cyan if i==0 else gray,.014,.18)

# Back verification display. Both graphics are illustrative.
box(asic,"Monitor housing",(.05,3.57,3.12),(2.78,.18,1.61),navy,.065)
box(asic,"Monitor panel",(.05,3.466,3.14),(2.62,.04,1.44),screen,.033)
box(asic,"Monitor stem",(.05,3.6,2.37),(.15,.13,.53),gray)
box(asic,"Monitor foot",(.05,3.53,2.163),(.87,.48,.062),gray)
def illustration(name):
    p = ASSETS/name
    return p
image_panel(asic,"Illustrative ray render",illustration("raytracer.jpg"),(-.61,3.437,3.22),1.15,.82)
for j in range(4):
    baseline=2.87+j*.20
    pts=[]
    for i in range(8):
        start=.14+i*.147
        high=(i+j)% (2+j%2)==0
        if i:
            pts.append((start,3.432,pts[-1][2]))
        pts.extend([(start,3.432,baseline+.088*high),(start+.147,3.432,baseline+.088*high)])
    cord(asic,"Illustrative digital waveform",pts,.013,cyan if j%2 else mint,False)
label(asic,"Monitor caption","UWASIC   /   VERIFICATION",(-1.10,3.428,2.52),.113,white_cool)

# Printer frame, spool, layered workpiece and an independently animated carriage.
box(printer,"Printer base",(5.07,3.15,2.16),(2.25,1.64,.22),gray,.06)
for xx in (4.08,6.06):
    for yy in (2.51,3.77):
        box(printer,"Printer upright",(xx,yy,2.96),(.105,.115,1.64),gray,.016)
for yy in (2.51,3.77):
    box(printer,"Printer top extrusion",(5.07,yy,3.78),(2.09,.12,.12),gray)
for xx in (4.08,6.06):
    box(printer,"Printer upper depth extrusion",(xx,3.14,3.78),(.12,1.36,.12),gray)
box(printer,"Build plate",(5.07,3.0,2.405),(1.54,1.0,.086),black)
for i in range(11):
    t=i*.024
    box(printer,"Printed layer",(5.06,3.03,2.46+t),(.67-i*.011,.45-i*.009,.022),blue,.025)
box(printer,"Printer X rail",(5.07,2.72,3.08),(2.01,.11,.13),silver,.015)
sp=(5.76,2.86,3.36)
cyl(printer,"Blue filament winding",sp,.33,.25,blue,(1,0,0),40)
for dx in (-.15,.15):
    cyl(printer,"Spool flange",(sp[0]+dx,sp[1],sp[2]),.37,.039,black,(1,0,0),40)
cyl(printer,"Spool spindle",sp,.073,.44,silver,(1,0,0))
head=empty(heads,"print_head",(5.05,2.74,3.08))
bpy.context.view_layer.update()
for o in [box(heads,"Print head carriage",(5.05,2.66,3.08),(.30,.25,.32),gray,.038),
          box(heads,"Cobalt fan shroud",(5.05,2.506,3.08),(.22,.075,.224),blue,.029),
          cyl(heads,"Nozzle",(5.05,2.68,2.878),.061,.12,gold,n=12)]:
    parent_world(o,head)
for f,dx,dy in ((1,0,0),(13,.37,.02),(25,-.32,.14),(39,.30,.24),(52,-.24,.12),(65,0,0)):
    head.location=(5.05+dx,2.74+dy,3.08)
    head.keyframe_insert(data_path="location",frame=f)
head.animation_data.action.name="Illustrative Print Pass"
box(printer,"Printer control panel",(5.78,2.28,2.33),(.37,.15,.14),navy)
box(printer,"Printer display",(5.78,2.195,2.34),(.27,.024,.09),cyan,.014)

# Airliner with original geometry and colors sampled from the project screenshots.
ac=(5.10,3.18,4.55)
rings(air,"737 fuselage",ac,(1,0,0),
      [(-1.36,.025,.027),(-1.27,.105,.111),(-1.06,.149,.151),(.82,.15,.151),(1.12,.10,.11),(1.39,.009,.012)],white_cool,28)
for sign in (-1,1):
    yi=ac[1]+sign*.09
    verts=[(4.85,yi,4.51),(5.54,yi,4.51),(5.88,ac[1]+sign*.69,4.52),(5.74,ac[1]+sign*.74,4.55)]
    mesh(air,"Swept 737 wing",verts,[(0,1,2,3)],silver)
    cord(air,"Livery navy sweep",[(3.92,ac[1]+sign*.09,4.49),(4.4,ac[1]+sign*.14,4.46),(5.65,ac[1]+sign*.14,4.47),(6.27,ac[1]+sign*.08,4.51)],.035,navy)
    yy=ac[1]+sign*.30
    rings(air,"Green nacelle",(4.96,yy,4.437),(1,0,0),[(-.24,.054,.054),(-.19,.087,.087),(.14,.072,.074),(.20,.05,.05)],livery_green)
    cyl(air,"Engine intake",(4.75,yy,4.437),.065,.024,black,(1,0,0))
    for i in range(17):
        box(air,"Cabin window",(4.11+i*.11,ac[1]+sign*.147,4.585),(.041,.008,.037),navy,.007)
    mesh(air,"Tailplane",[(5.92,yi,4.61),(6.25,yi,4.61),(6.45,ac[1]+sign*.37,4.62),(6.32,ac[1]+sign*.37,4.64)],[(0,1,2,3)],white_cool)
mesh(air,"Gold vertical stabilizer",[(5.84,3.18,4.60),(6.34,3.18,4.6),(6.35,3.18,5.02),(6.13,3.18,5.02)],[(0,1,2,3)],gold)
tube(air,"Airliner display mount",(5.1,3.18,4.19),(5.1,3.18,4.42),.045,gray)
box(air,"Display base",(5.1,3.18,4.206),(.66,.45,.07),navy)

# Stealth bike from the supplied wheel footage and cable references.
def wheel(x,y,z,r=.75):
    bpy.ops.mesh.primitive_torus_add(major_segments=60,minor_segments=12,location=(x,y,z),
                                    rotation=(math.pi/2,0,0),major_radius=r-.09,minor_radius=.09)
    place(bpy.context.object,"Knobby tire",bike,black)
    for i in range(36):
        a=i*math.tau/36
        o=box(bike,"Tire tread",(x+(r-.01)*math.cos(a),y,z+(r-.01)*math.sin(a)),(.095,.124,.043),gray,.009)
        o.rotation_euler.y=math.pi/2-a
    bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=8,location=(x,y,z),
                                    rotation=(math.pi/2,0,0),major_radius=r-.17,minor_radius=.033)
    place(bpy.context.object,"Rim",bike,silver)
    for j in range(18):
        a=j*math.tau/18
        tube(bike,"Wheel spoke",(x,y+.052*(-1)**j,z),(x+(r-.175)*math.cos(a),y,z+(r-.175)*math.sin(a)),.010,silver,8)
    cyl(bike,"Wheel hub",(x,y,z),.135,.24,silver,(0,1,0))


by=-.94
wheel(3.98,by,.78)
wheel(6.30,by,.78)
rear=(3.98,by,.78)
bb=(4.92,by,.80)
seat=(4.66,by,1.69)
ht=(5.75,by,1.76)
hb=(5.92,by,1.30)
for a,b,r in ((rear,bb,.048),(rear,seat,.05),(bb,seat,.068),(seat,ht,.058),(bb,hb,.097),(ht,hb,.073)):
    tube(bike,"Frame tubing",a,b,r,pine)
for dy in (-.115,.115):
    tube(bike,"Suspension fork leg",(5.79,by+dy,1.68),(6.30,by+dy,.78),.052,gray)
    tube(bike,"Fork stanchion",(5.79,by+dy,1.68),(5.98,by+dy,1.34),.036,silver)
tube(bike,"Seat post",seat,(4.60,by,1.99),.047,silver)
box(bike,"Saddle",(4.58,by,2.005),(.42,.25,.09),black,.055)
tube(bike,"Handlebar stem",ht,(5.71,by,2.11),.049,gray)
cord(bike,"Handlebar",[(5.69,by-.39,2.115),(5.73,by-.19,2.13),(5.71,by,2.11),(5.73,by+.19,2.13),(5.69,by+.39,2.115)],.034,gray)
for dy in (-.33,.33):
    cyl(bike,"Handlebar grip",(5.70,by+dy,2.115),.055,.17,black,(0,1,0))
for dy in (-.145,.145):
    tube(bike,"Crank arm",(4.92,by+dy,.81),(5.10,by+dy,.67),.035,silver)
    box(bike,"Pedal",(5.12,by+dy*1.3,.67),(.17,.17,.048),black,.016)
cord(bike,"Motor cable",[rear,(4.22,by-.14,1.09),(4.83,by-.10,1.14),(5.22,by-.10,1.29)],.029,black)
box(bike,"Bike stand",(5.13,-.85,.05),(1.1,.52,.08),gray)
box(bike,"VESC tray",(5.19,-2.05,.14),(1.42,.62,.23),wood,.036)
box(bike,"Illustrative motor controller",(5.1,-2.05,.342),(.61,.39,.18),gray,.033)
for i in range(8):
    box(bike,"Controller cooling fin",(4.846+i*.072,-2.05,.446),(.027,.34,.049),silver,.007)
for i,m in enumerate((red,yellow,blue,black)):
    cord(bike,"Staged phase lead",[(5.39,-2.2+i*.105,.34),(5.71,-2.21+i*.11,.45),(5.87,-2.24+i*.12,.28)],.020,m)

# Profile laptop with display material that the web scene changes on selection.
box(laptop,"Laptop deck",(1.96,2.48,2.171),(1.25,.81,.075),silver,.049)
box(laptop,"Trackpad",(1.96,2.21,2.218),(.37,.18,.015),gray,.023)
for row in range(4):
    for col in range(11):
        box(laptop,"Key",(1.48+col*.095,2.42+row*.077,2.219),(.070,.06,.016),navy,.008)
def lid(name,m,yy,w,h,zz):
    o=box(laptop,name,(1.96,yy,zz),(w,.060,h),m,.029)
    o.rotation_euler.x=-.20
    return o
lid("Laptop lid",gray,2.876,1.26,.82,2.62)
lid("laptop_display",screen,2.835,1.12,.68,2.62)

for key,p in {
    "stem":(-4.65,-.46,2.18),"analyzer":(-.99,-.90,1.97),
    "motiontrack":(1.32,-.55,2.05),"printer":(5.00,2.73,2.92),
    "bike":(5.15,-.92,1.45),"uwasic":(.05,3.40,3.50),
    "livery":(5.18,3.13,4.66),"profile":(1.97,2.73,2.68),
}.items():
    empty(nav,"hotspot_"+key,p)

for section in ("fabrication.py","bench_details.py","finish.py","prototypes.py","lakeside.py","garden_path.py","spartan_apex.py","personal_details.py","shore_planting.py","dressing.py","cameras.py","flex_parts.py"):
    source=ROOT/"scene"/section
    exec(compile(source.read_text(encoding="utf-8"),str(source),"exec"),globals())

# Simplify the GLB by batching static objects per station while preserving
# each editable component in Workshop.blend and each interactive node in GLB.
groups = [(room,"architecture"),(cnc,"station_stem"),(ftc,"station_ftc"),(analyzer,"variant_breadboard"),
          (pcb,"variant_pcb"),(motion,"station_motiontrack"),(printer,"station_printer"),
          (bike,"station_bike"),(asic,"station_uwasic"),(air,"station_livery"),
          (laptop,"station_profile"),(heads,"print_head_mesh")]
groups.extend([(outer,"landscape"),(marker,"station_marker"),(mill,"cnc_head_mesh"),(fly,"outside_aircraft"),(trees,"seasonal_trees"),(certificate,"station_cpr"),(hoseflex,"cnc_hose_flex"),(feedflex,"printer_feed_flex")])
exec(compile((ROOT/"scene"/"web_bake.py").read_text(), "web_bake.py", "exec"),globals())
