"""CC0 plants and rocks from Poly Haven (polyhaven.com, CC0 1.0), plus hand tools on the pegboard.
Each asset is downloaded once into scene/cc0, decimated for the web, and lit by the same bake as the room."""
import urllib.request
import numpy as np
CC0=ROOT/"scene"/"cc0"
AGENT={"User-Agent":"leobuilds-portfolio-build/1.0"}

def download(url,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and dest.stat().st_size>0:return
    with urllib.request.urlopen(urllib.request.Request(url,headers=AGENT),timeout=120) as r:dest.write_bytes(r.read())

def fetch(asset):
    folder=CC0/asset;gltf=folder/(asset+"_1k.gltf")
    if not gltf.exists():
        with urllib.request.urlopen(urllib.request.Request("https://api.polyhaven.com/files/"+asset,headers=AGENT),timeout=60) as r:
            entry=json.loads(r.read())["gltf"]["1k"]["gltf"]
        for rel,meta in entry.get("include",{}).items():download(meta["url"],folder/rel)
        download(entry["url"],gltf)
    return gltf

templates={}
def template(asset,triangles):
    if asset in templates:return templates[asset]
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(fetch(asset)))
    new=[o for o in bpy.data.objects if o not in before]
    meshes=[o for o in new if o.type=="MESH"]
    bpy.context.view_layer.update()
    for o in meshes:
        mw=o.matrix_world.copy();o.parent=None;o.matrix_world=mw;o.data=o.data.copy()
    for o in new:
        if o.type!="MESH":bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:o.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    if len(meshes)>1:bpy.ops.object.join()
    ob=bpy.context.view_layer.objects.active
    count=sum(len(p.vertices)-2 for p in ob.data.polygons)
    if count>triangles:
        mod=ob.modifiers.new("Web decimate","DECIMATE");mod.ratio=triangles/count
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for mat in ob.data.materials:
        if not mat:continue
        mat["bake_to_vertices"]=True;mat.name="Poly Haven CC0 / "+mat.name
        # The web bake blends each vertex toward the material's flat colour, so give it the texture's average.
        tex=next((n.image for n in mat.node_tree.nodes if n.type=="TEX_IMAGE" and n.image and "diff" in n.image.name.lower()),None) if mat.use_nodes else None
        if tex:
            px=np.empty(len(tex.pixels),dtype=np.float32);tex.pixels.foreach_get(px)
            mean=px.reshape(-1,4)[:,:3].mean(axis=0)
            if not tex.is_float:mean=np.where(mean<=.04045,mean/12.92,((mean+.055)/1.055)**2.4)
            mat.diffuse_color=(*[float(v) for v in mean],1)
            print("  ",mat.name,"average colour",[round(float(v),3) for v in mean],flush=True)
    for c in list(ob.users_collection):c.objects.unlink(ob)
    ob.name="CC0 "+asset
    templates[asset]=ob
    print("CC0 asset",asset,count,"->",sum(len(p.vertices)-2 for p in ob.data.polygons),"triangles",flush=True)
    return ob

def plant(c,asset,triangles,base,height,turn=0.0,name=None):
    src=template(asset,triangles)
    corners=[Vector(v) for v in src.bound_box]
    lo=Vector((min(v.x for v in corners),min(v.y for v in corners),min(v.z for v in corners)))
    hi=Vector((max(v.x for v in corners),max(v.y for v in corners),max(v.z for v in corners)))
    s=height/max(hi.z-lo.z,1e-4)
    ob=src.copy();ob.data=src.data.copy();c.objects.link(ob)
    ob.name=name or src.name
    ob.rotation_euler=(0,0,turn);ob.scale=(s,s,s)
    centre=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    rotated=Matrix.Rotation(turn,3,"Z")@(centre*s)
    ob.location=Vector(base)-rotated
    return ob

# Real potted plants replace the three procedural pots on the window ledges.
for o in list(room.objects):
    if o.name.startswith(("Wheel-thrown pot","Potting soil","Fine stem","Lanceolate leaf")):
        bpy.data.objects.remove(o,do_unlink=True)
plant(room,"potted_plant_02",5000,(-7.15,1.15,2.215),1.30,.6,"Potted plant on the west ledge")
plant(room,"potted_plant_04",4500,(-2.1,4.16,2.215),1.05,2.1,"Potted plant by the pegboard")
plant(room,"potted_plant_02",5000,(2.94,4.14,2.215),.95,3.7,"Potted plant by the laptop")

# Understorey around the birches outside the west windows, and along the lakeside path.
rng_cc0=random.Random(26)
for x,y,h,a in ((-8.45,.15,1.55,.3),(-10.75,3.05,1.85,1.9),(-9.55,6.75,1.6,4.1),(-12.6,6.0,2.1,2.7),
                (1.7,13.4,1.45,2.3),(5.2,12.9,1.7,5.0)):
    plant(trees,"shrub_02",2200,(x,y,-.16),h,a,"CC0 shrub")
for x,y in ((-8.15,2.35),(-10.95,5.25),(-8.05,7.55),(-11.6,1.4),(-.9,15.35),(3.3,15.25)):
    plant(trees,"fern_02",900,(x,y,-.16),.75+rng_cc0.random()*.35,rng_cc0.random()*6.28,"CC0 fern")
for x,y,h,a in ((-9.25,4.05,.55,.4),(.4,15.55,.42,2.0),(4.9,15.6,.48,4.4)):
    plant(trees,"rock_moss_set_01",1500,(x,y,-.17),h,a,"CC0 mossy rocks")

# Hand tools hung on the empty pegboard hooks beside the CFD sheet.
grip_red=material("Pliers grip red",(.55,.07,.05),rough=.55)
grip_blue=material("Pliers grip blue",(.06,.16,.42),rough=.55)
amber_grip=material("Screwdriver amber handle",(.62,.31,.05),rough=.32)
tape_yellow=material("Tape measure housing",(.78,.56,.06),rough=.45)
lcd=material("Caliper display",(.33,.38,.32),rough=.3)
chrome=material("Polished tool steel",(.72,.74,.74),.92,.18)
Y=3.925
def pliers(hx,hz,grip,needle):
    pivot=hz-.21
    for s in (-1,1):
        cord(room,"Pliers handle",[(hx+s*.012,Y,pivot+.02),(hx+s*.032,Y,pivot+.10),(hx+s*.046,Y,hz+.015)],.0105,grip)
        cord(room,"Pliers steel shank",[(hx+s*.006,Y,pivot-.005),(hx+s*.012,Y,pivot+.035)],.0085,chrome)
        tip=pivot-(.13 if needle else .075)
        cord(room,"Pliers jaw",[(hx+s*.007,Y,pivot-.01),(hx+s*.005,Y,(pivot+tip)/2),(hx+s*.0015,Y,tip)],.0065 if needle else .0095,chrome)
    cyl(room,"Pliers pivot rivet",(hx,Y-.008,pivot),.011,.026,steel,(0,1,0),16)
def screwdriver(hx,hz,handle,length):
    top=hz-.025
    rings(room,"Screwdriver handle",(hx,Y,top),(0,0,-1),[(0,.012,.012),(.012,.021,.021),(.10,.019,.019),(.13,.013,.013)],handle,18)
    for i in range(6):
        a=i*math.tau/6
        tube(room,"Handle flute",(hx+.019*math.cos(a),Y+.019*math.sin(a),top-.02),(hx+.019*math.cos(a),Y+.019*math.sin(a),top-.10),.0035,handle,6)
    tube(room,"Screwdriver shaft",(hx,Y,top-.13),(hx,Y,top-.13-length),.0055,chrome,10)
    box(room,"Screwdriver tip",(hx,Y,top-.135-length),(.012,.003,.018),chrome,.001)
def caliper(hx,hz):
    box(room,"Caliper beam",(hx+.005,Y,hz-.25),(.026,.008,.44),chrome,.002)
    box(room,"Caliper fixed jaw",(hx-.045,Y,hz-.455),(.09,.008,.022),chrome,.002)
    box(room,"Caliper slider",(hx+.005,Y-.006,hz-.33),(.06,.016,.12),metal,.006)
    box(room,"Caliper moving jaw",(hx-.045,Y-.002,hz-.385),(.09,.008,.02),chrome,.002)
    box(room,"Caliper display",(hx+.006,Y-.0145,hz-.315),(.045,.002,.026),lcd,.002)
    label(room,"Caliper reading","12.70",(hx-.012,Y-.016,hz-.322),.012,black)
    for i in range(14):box(room,"Caliper scale tick",(hx+.016,Y-.0045,hz-.07-i*.014),(.007,.001,.0015),black,0)
def tape(hx,hz):
    box(room,"Tape measure case",(hx,Y-.01,hz-.075),(.105,.042,.10),tape_yellow,.03)
    cyl(room,"Tape measure side boss",(hx,Y-.032,hz-.075),.034,.006,black,(0,1,0),24)
    box(room,"Tape blade hook",(hx+.058,Y-.01,hz-.115),(.012,.02,.016),chrome,.002)
    box(room,"Tape belt clip",(hx,Y+.014,hz-.06),(.03,.006,.07),chrome,.003)
pliers(-3.03,3.8,grip_red,True)
pliers(-2.78,3.8,grip_blue,False)
screwdriver(-3.03,3.45,amber_grip,.16)
screwdriver(-2.78,3.45,grip_red,.11)
caliper(-3.03,3.1)
tape(-2.78,3.1)
# A spool of solder and hex keys on a small pegboard shelf under the hooks.
box(room,"Pegboard tool shelf",(-2.9,3.87,2.55),(.52,.2,.022),ash,.006)
for s in (-1,1):box(room,"Shelf bracket",(-2.9+s*.22,3.94,2.50),(.018,.07,.09),metal,.004)
cyl(room,"Solder spool flange",(-3.05,3.85,2.61),.052,.012,black,(1,0,0),28)
cyl(room,"Solder spool flange",(-2.99,3.85,2.61),.052,.012,black,(1,0,0),28)
cyl(room,"Solder wire winding",(-3.02,3.85,2.61),.043,.052,chrome,(1,0,0),28)
for i in range(6):
    l=.05+i*.012
    cord(room,"Hex key",[(-2.82+i*.022,3.86,2.566),(-2.82+i*.022,3.86,2.566+l),(-2.82+i*.022,3.83,2.566+l)],.0035,metal,False)

# Casement handles on the window jambs.
for y in (-3.53,-.87,1.77):
    box(room,"Casement handle rose",(west+.11,y,3.2),(.012,.05,.09),steel,.006)
    tube(room,"Casement lever",(west+.13,y,3.2),(west+.13,y-.12,3.12),.011,steel,10)
for x in (-5.2,-2.3,.50,3.30,6.18):
    box(room,"Casement handle rose",(x,back-.11,3.2),(.05,.012,.09),steel,.006)
    tube(room,"Casement lever",(x,back-.13,3.2),(x+.12,back-.13,3.12),.011,steel,10)

# Garden furniture in the open meadow behind the west birches, between the studio and the lake path.
cedar=material("Weathered cedar",(.36,.235,.14),rough=.82)
cedar_dark=material("Cedar end grain",(.22,.13,.07),rough=.9)
chair_paint=material("Adirondack chair paint",(.62,.64,.58),rough=.7)
canoe_red=material("Canoe hull red",(.46,.07,.045),rough=.42)
canoe_in=material("Canoe interior",(.30,.21,.12),rough=.75)
stone=material("Flagstone",(.42,.40,.36),rough=.93)
G=-.16
def tilt(o,x=0,y=0):o.rotation_euler.x=x;o.rotation_euler.y=y;return o
def picnic_table(cx,cy):
    for dy in (-.36,-.12,.12,.36):box(room,"Picnic table plank",(cx,cy+dy,G+2.0),(4.6,.22,.09),cedar,.01)
    for dx in (-1.6,1.6):
        for s in (-1,1):
            tilt(box(room,"Picnic table leg",(cx+dx,cy+s*.55,G+1.0),(.16,.12,2.25),cedar,.008),x=s*.52)
        box(room,"Picnic table cross brace",(cx+dx,cy,G+1.1),(.14,2.9,.12),cedar,.008)
        box(room,"Picnic table top cleat",(cx+dx,cy,G+1.9),(.14,1.0,.1),cedar_dark,.006)
    for s in (-1,1):
        for dy in (-.1,.1):box(room,"Picnic bench plank",(cx,cy+s*1.32+dy,G+1.18),(4.6,.2,.08),cedar,.01)
def adirondack(cx,cy):
    for dx in (-.34,-.17,0,.17,.34):
        box(room,"Adirondack seat slat",(cx+dx,cy,G+.92),(.13,1.05,.06),chair_paint,.01)
    for i,dx in enumerate((-.32,-.16,0,.16,.32)):
        h=1.75+.18*(2-abs(i-2))
        tilt(box(room,"Adirondack back slat",(cx+dx,cy-.62,G+1.55),(.13,.06,h),chair_paint,.01),x=-.32)
    for s in (-1,1):
        box(room,"Adirondack arm",(cx+s*.52,cy+.05,G+1.45),(.24,1.1,.06),chair_paint,.01)
        box(room,"Adirondack front leg",(cx+s*.46,cy+.42,G+.72),(.1,.1,1.45),chair_paint,.008)
        tilt(box(room,"Adirondack rear runner",(cx+s*.46,cy-.15,G+.55),(.1,1.35,.12),chair_paint,.008),x=-.38)
def canoe(cx,cy,length=7.6):
    st=[]
    for i in range(13):
        t=i/12;w=.62*math.sin(math.pi*t)**.62+.02;h=.40*math.sin(math.pi*t)**.5+.02
        st.append((-length/2+length*t,w,h))
    hull=rings(room,"Canoe hull",(cx,cy,G+.40),(1,0,0),st,canoe_red,24)
    for f in hull.data.polygons:f.use_smooth=True
    inner=[(x*.94,w*.86,h*.15) for x,w,h in st[1:-1]]
    rings(room,"Canoe open interior",(cx,cy,G+.78),(1,0,0),inner,canoe_in,24)
    for dx in (-1.6,0,1.6):box(room,"Canoe thwart",(cx+dx,cy,G+.80),(.1,1.0,.05),cedar,.004)
    box(room,"Canoe paddle shaft",(cx+.4,cy+.95,G+.04),(3.2,.07,.05),cedar,.01)
    box(room,"Canoe paddle blade",(cx+2.15,cy+.95,G+.04),(.85,.3,.03),cedar,.02)
def woodpile(cx,cy):
    for s in (-1,1):box(room,"Firewood rack post",(cx+s*1.3,cy,G+1.0),(.1,.1,2.0),cedar_dark,.006)
    box(room,"Firewood rack base",(cx,cy,G+.06),(2.8,.6,.08),cedar_dark,.006)
    r=random.Random(5)
    for row in range(4):
        for i in range(9-(row%2)):
            x=cx-1.12+i*.28+(row%2)*.14
            cyl(room,"Split firewood log",(x,cy,G+.25+row*.25),.12+r.uniform(-.015,.015),.55,cedar if r.random()<.7 else cedar_dark,(0,1,0),9)
picnic_table(-13.2,11.2)
adirondack(-10.6,14.3)
adirondack(-12.0,14.5)
canoe(-17.2,14.6)
woodpile(-16.2,7.2)
for i,(x,y) in enumerate(((-8.3,9.9),(-9.2,10.4),(-10.1,10.6),(-11.0,10.9))):
    o=cyl(room,"Flagstone step",(x,y,G+.02),.32+.04*(i%2),.05,stone,(0,0,1),10);o.rotation_euler.z=i
for x,y in ((-14.8,8.9),(-18.0,10.6),(-15.0,13.2)):
    plant(trees,"fern_02",900,(x,y,-.16),.85,x,"CC0 fern")
