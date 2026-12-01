"""Timber garden studio, reference-built prototypes and the moving assemblies."""
import bmesh
from mathutils.geometry import tessellate_polygon

delete_named("Cast concrete","Concrete saw","Concrete transverse","Rear masonry","Painted wainscot","Wainscot","Coving","Clerestory","Rolled steel sash","Courtyard","Factory window","West steel","West sash","West continuous","West window","West brick","Roof beam","Rolled column","Base shoe","Column web","Structural hex","Galvanized electrical","Two-hole conduit","Bend to outlet","Outlet box","Outlet socket","Door frame","Steel service","Door vision","Wired safety","Lever handle","Extraction header","Duct hoop","Machine extraction","Paper mount","Bench reference","Strip of masking")
outer=collection("Lake and garden")
marker=collection("IMPO marker and pencil cup")
mill=collection("CNC moving spindle")
fly=collection("Livery flyby")
ash=material("Satin oiled ash",(.37,.245,.145),rough=.52)
finish(ash,3.6,(.27,.147,.073),(.60,.405,.218),(.6,11,4),.095,.004,.7)
planks=material("Smoked oak boards",(.37,.275,.188),rough=.67)
finish(planks,3,(.255,.161,.092),(.50,.35,.22),(.23,12,4),.13,.009,.7)
sage=material("Clay plaster",(.49,.53,.43),rough=.85)
west,east,back=-7.36,8.5,4.32
floor_width=east-west
room_center=(west+east)/2
box(room,"Oak floor",(room_center,(back-8)/2,-.099),(floor_width,back+8,.19),planks,.006)
for j in range(-9,7):
    y=j*.60
    box(room,"Floor board seam",(room_center,y,-.003),(floor_width-.16,.009,.003),walnut,0)
    for k in range(-2,3):
        box(room,"Staggered board end",(k*3.3+(j%3)*1.08,y+.30,-.003),(.008,.60,.003),walnut,0)
box(room,"Garden wall below sill",(room_center,back,1.07),(floor_width,.28,2.14),sage,.008)
box(room,"Garden window ledge",(room_center,back,2.16),(floor_width,.45,.105),ash,.012)
box(room,"Window head beam",(room_center,back,6.49),(floor_width,.32,.27),ash,.012)
box(room,"Timber transom above the glass",(room_center,back,6.78),(floor_width,.26,.53),ash,.008)
west_span=back+6.3
west_mid=(back-6.3)/2
box(room,"West window head",(west,west_mid,6.69),(.32,west_span,.71),ash,.008)
box(room,"West wall below sill",(west,west_mid,1.07),(.28,west_span,2.14),sage,.008)
box(room,"West timber ledge",(west,west_mid,2.16),(.45,west_span,.105),ash,.012)
box(room,"Shared ash corner post",(west,back,4.28),(.24,.24,4.15),ash,.010)
for x in (-5.2,-2.3,.50,3.30,6.18):
    box(room,"Garden ash jamb",(x,back,4.28),(.116,.19,4.15),ash,.008)
    for side in (-1,1):
        box(room,"Garden glazing stop",(x+side*.067,back+.034,4.28),(.019,.038,4.13),ash,.003)
for y in (-6.17,-3.53,-.87,1.77):
    box(room,"West ash jamb",(west,y,4.28),(.19,.116,4.15),ash,.008)
    for side in (-1,1):
        box(room,"West glazing stop",(west-.034,y+side*.067,4.28),(.038,.019,4.13),ash,.003)
# Low shelves and leaves soften the window line while leaving the central view open.
leaf=material("Olive leaves",(.080,.165,.064),rough=.65)
newleaf=material("New leaf",(.21,.32,.105),rough=.60)
clay=material("Terracotta",(.47,.19,.099),rough=.84)
def potplant(x,y,z,scale):
    def p(a,b,c):return (x+a*scale,y+b*scale,z+c*scale)
    rings(room,"Wheel-thrown pot",p(0,0,.17),(0,0,1),[(-.17*scale,.12*scale,.12*scale),(.12*scale,.176*scale,.176*scale),(.15*scale,.18*scale,.18*scale)],clay,30)
    cyl(room,"Potting soil",p(0,0,.322),.154*scale,.012*scale,ink)
    for j in range(11):
        a=j*2.399; dx,dy=math.cos(a),math.sin(a);h=.46+rng.random()*.36
        end=p(.20*dx,.20*dy,h)
        cord(room,"Fine stem",[p(0,0,.32),p(.045*dx,.045*dy,.48),end],.007*scale,leaf)
        for side in (-1,1):
            t=.62 if side<0 else .81
            origin=Vector(p(.18*dx*t,.18*dy*t,.34+(h-.34)*t))
            axis=Vector((dx*.11-side*dy*.14,dy*.11+side*dx*.14,.075))*scale
            width=Vector((-axis.y,axis.x,0)).normalized()*.048*scale
            mid=origin+axis*.53
            mesh(room,"Lanceolate leaf",[origin,mid+width,mid+Vector((0,0,.021*scale)),mid-width,origin+axis],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],newleaf if j%3==0 else leaf)
potplant(-2.1,4.16,2.22,1.35)
potplant(2.94,4.14,2.22,1.05)
potplant(-7.15,1.15,2.17,1.65)
# A curved scenic backing encloses both window walls; its UVs stay fixed in world space.
bg=material("Lakeshore panorama",(1,1,1))
nd=bg.node_tree.nodes;ln=bg.node_tree.links;im=bpy.data.images.load(str(ASSETS/"lakeside.jpg"));im.pack()
tx=nd.new("ShaderNodeTexImage");tx.image=im
em=nd.new("ShaderNodeEmission");ln.new(tx.outputs[0],em.inputs[0]);em.inputs[1].default_value=.83
ln.new(em.outputs[0],nd.get("Material Output").inputs[0])
v=[];f=[];coords=[]
for j in range(65):
    a=math.radians(-108+178*j/64)
    for z in (-3.2,12.8):v.append((27*math.sin(a),27*math.cos(a)-1,z))
    if j: f.append((2*j-2,2*j,2*j+1,2*j-1))
lake=mesh(outer,"landscape",v,f,bg);uv=lake.data.uv_layers.new()
for q in lake.data.loops:
    idx=q.vertex_index;uv.data[q.index].uv=(idx//2/64,idx%2)
lake.visible_shadow=False;lake.visible_diffuse=False;lake.visible_glossy=False
# A shallow display cup holds the marker from the IMPO concept beside ordinary pencils.
mx,my,mz=-2.05,.55,1.727
glaze=material("Celadon ceramic",(.23,.40,.335),rough=.27)
def revolve(c,name,point,profile,m):
    x,y,z=point; n=48
    vs=[(x+r*math.cos(i*math.tau/n),y+r*math.sin(i*math.tau/n),z+h) for r,h in profile for i in range(n)]
    fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(profile)-1) for i in range(n)]
    ob=mesh(c,name,vs,fs,m)
    for q in ob.data.polygons:q.use_smooth=True
    return ob
revolve(marker,"Glazed stoneware pencil cup",(mx,my,mz),[(.11,0),(.146,.025),(.151,.11),(.148,.34),(.14,.364),(.128,.364),(.121,.341),(.12,.045),(0,.045)],glaze)
def writing_tool(name,start,axis,parts):
    axis=Vector(axis).normalized();pt=Vector(start)
    for title,length,radius,mat in parts:
        cyl(marker,name+" "+title,pt+axis*length*.5,radius,length,mat,axis,28)
        pt+=axis*length
writing_tool("IMPO refillable marker",(mx-.037,my-.046,mz+.04),(-.18,-.085,1),[("rear refill plug",.045,.042,gray),("white barrel",.52,.046,white_cool),("collar",.021,.05,steel),("black cap",.172,.051,black),("cap finial",.014,.041,ink)])
for i,(dx,dy) in enumerate(((.06,.03),(.015,.077),(-.06,.064))):
    axis=(dx*4,dy*3,1)
    writing_tool("Drafting pencil",(mx+dx,my+dy,mz+.04),axis,[("lacquer",.55+i*.035,.025,(ochre,muted,navy)[i]),("ferrule",.052,.026,silver),("eraser",.031,.025,clay)])
empty(nav,"hotspot_marker",(mx,my,mz+.55))
# Replace the earlier rolling study with Leo's actual v16 body. The only changed
# vertices are the sacrificial milling tabs, lowered to their native root heights.
for ob in list(cnc.objects):
    if ob.name.startswith(("Final prototype","Sidepod","Hollow axle","Racing slick","Wheel centre","Airfoil element","Front wing endplate","Rear wing pylon","Nose roundel","Race number","Race stripes")):bpy.data.objects.remove(ob,do_unlink=True)
for ob in cnc.objects:
    if ob.name.startswith(("Machine keypad","Machine control")):ob.location.y+=.35
cx,cy,cz=-4.65,-.465,1.785
sc=.0100
race=stock.copy();race.data=stock.data.copy();cnc.objects.link(race);race.name="Race body | v16 display trim"
race.data.materials.clear()
racepaint=material("Deep indigo race lacquer",(.008,.012,.081),.24,.26)
race.data.materials.append(racepaint)
vertices=list(race.data.vertices)
for vt in [v for v in vertices if v.co.z>49.98]:
    x,y,z=vt.co
    candidates=[v.co for v in vertices if v.co.z<49 and abs(v.co.x-x)<.04 and abs(v.co.y-y)<.04]
    if not candidates:
        candidates=sorted([v.co for v in vertices if v.co.z<49 and v.co.z>10],key=lambda p:(p.x-x)**2+(p.y-y)**2)[:4]
    vt.co.z=max(p.z for p in candidates)
race.scale=(sc,)*3;race.rotation_euler=(0,0,0);race.location=(cx+.91,cy,cz+.039)
for q in race.data.polygons:q.use_smooth=True
race.data.update();bpy.context.view_layer.update()
# The source body has no rolling hardware. Wheels and aerofoils follow the team render.
for dx in (-.59,.56):
    tube(cnc,"Exposed axle",(cx+dx,cy-.484,cz+.138),(cx+dx,cy+.484,cz+.138),.021,steel)
    for s in (-1,1):
        yy=cy+s*.457
        tyre=cyl(cnc,"Printed racing wheel",(cx+dx,yy,cz+.138),.138,.129,black,(0,1,0),56)
        bevel(tyre,.010)
        cyl(cnc,"Stepped wheel hub",(cx+dx,yy+s*.062,cz+.138),.075,.012,gray,(0,1,0),32)
        cyl(cnc,"Axle bore rim",(cx+dx,yy+s*.071,cz+.138),.023,.013,metal,(0,1,0),20)
for dx,h,span,chord in ((-.861,.124,.79,.17),(-.786,.168,.72,.12),(.65,.509,.64,.20)):
    box(cnc,"White printed airfoil",(cx+dx,cy,cz+h),(chord,span,.026),white_cool,.011)
for s in (-1,1):
    box(cnc,"Front wing fence",(cx-.835,cy+s*.385,cz+.145),(.24,.016,.116),white_cool,.010)
    box(cnc,"Tail wing upright",(cx+.64,cy+s*.177,cz+.415),(.105,.02,.175),white_cool,.009)
def car_decal(number,x,y,w,h):
    # Subdivide each decal so it sits against the convex shell.
    path=ROOT/"scene"/("car-decal-"+str(number)+".jpg"); mat=material("Fusion decal "+str(number),(1,1,1),rough=.37)
    tex=mat.node_tree.nodes.new("ShaderNodeTexImage");tex.image=bpy.data.images.load(str(path),check_existing=True);tex.image.pack()
    mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    vs=[];fs=[];uvs=[]
    for j in range(7):
        for i in range(11):
            px=x+w*(i/10-.5);py=y+h*(j/6-.5)
            hit,p,_,_=race.ray_cast((px,py,65),(0,0,-1))
            if not hit:return
            vs.append(race.matrix_world @ (p+Vector((0,0,.15))))
            uvs.append((i/10,j/6))
            if i and j:
                k=len(vs)-1;fs.append((k-12,k-11,k,k-1))
    o=mesh(cnc,"Original Fusion artwork",vs,fs,mat);u=o.data.uv_layers.new()
    for l in o.data.loops:u.data[l.index].uv=uvs[l.vertex_index]
for parts in [(6,-169,0,11,8),(2,-149,0,9,5.5),(4,-57,0,20,12),(3,-27,0,15,10),(0,-95,-17,13,7),(1,-95,17,13,7),(7,-39,0,13,10)]:car_decal(*parts)
# Use boundary loops recovered from the Fusion B-rep. The OLED sits in the lid pocket.
for ob in list(motion.objects):
    if ob.name.startswith(("Printed enclosure","Snap lid","Contoured lid","Raised printed","Lid fastener","Fastener slot","OLED aperture","OLED cover","OLED status","OLED progress","iPhone |")):bpy.data.objects.remove(ob,do_unlink=True)
bodymat=material("Charcoal FDM nylon",(.058,.064,.066),rough=.62)
lidmat=material("Graphite enclosure lid",(.164,.177,.180),rough=.51)
for key,faces in json.loads((ROOT/"scene"/"motiontrack-case.json").read_text()).items():
    is_lid=key.startswith("case") and not key.startswith("case-base")
    verts=[];polys=[]
    for face in faces:
        loops=[[Vector(p) for p in loop] for loop in face]
        if not loops:continue
        ix=len(verts); pts=[p for loop in loops for p in loop]
        verts.extend([(1.13+(v.y-4.5)*.126,-.46-(v.x-2.75)*.126,1.773+v.z*.126) for v in pts])
        if len(loops)==1:polys.append(tuple(ix+i for i in range(len(pts))))
        else:
            for tri in tessellate_polygon(loops):polys.append(tuple(ix+i for i in tri))
    m=mesh(motion,"Fusion "+key,verts,polys,lidmat if is_lid else bodymat)
# Original display occupies the recessed opening in the top surface.
box(motion,"Recessed OLED bezel",(1.258,-.464,2.216),(.309,.184,.014),black,.010)
box(motion,"OLED active area",(1.258,-.464,2.225),(.266,.149,.005),screen,.006)
label(motion,"OLED lettering","REPS",(1.145,-.448,2.229),.046,cyan,False)
for i in range(6):box(motion,"OLED ticks",(1.166+i*.031,-.492,2.23),(.020,.014,.003),cyan,.001)
# Inset the phone glass and trim all four corners in the screen's local plane.
im=bpy.data.images.load(str(ASSETS/"phone-ui.png"));im.pack()
m=material("Motion Log glass",(1,1,1),rough=.31)
tx=m.node_tree.nodes.new("ShaderNodeTexImage");tx.image=im
p=m.node_tree.nodes.get("Principled BSDF");m.node_tree.links.new(tx.outputs[0],p.inputs["Base Color"])
m.node_tree.links.new(tx.outputs[0],p.inputs["Emission Color"]);p.inputs["Emission Strength"].default_value=.24
coords=[];w,h,r=.213,.409,.032
for x,y,a in [(w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)]:
    for j in range(9):
        t=math.radians(a+j*90/8);coords.append((x+r*math.cos(t),y+r*math.sin(t)))
co,si=math.cos(.18),math.sin(.18)
o=mesh(motion,"iPhone inset display",[(1.96+x*co-y*si,-.95+x*si+y*co,1.868) for x,y in coords],[tuple(range(len(coords)))],m)
u=o.data.uv_layers.new()
for l in o.data.loops:
    x,y=coords[l.vertex_index];u.data[l.index].uv=((x/w+1)/2,(y/h+1)/2)
for i in range(2):cyl(laptop,"Display hinge",(1.54+i*.83,2.825,2.22),.035,.181,metal,(1,0,0),24)
o=image_panel(laptop,"About me on laptop",ASSETS/"laptop-screen.png",(0,0,0),1.088,.618)
o.location=(1.96,2.798,2.62);o.rotation_euler.x=-.20
p=o.data.materials[0].node_tree.nodes.get("Principled BSDF");n=o.data.materials[0].node_tree
n.links.new(p.inputs["Base Color"].links[0].from_socket,p.inputs["Emission Color"]);p.inputs["Emission Strength"].default_value=.38
for j,row in enumerate(["ZXCVBNM,./","ASDFGHJKL;","QWERTYUIOP","1234567890"]):
    for i,ch in enumerate(row):label(laptop,"Key legend",ch,(1.465+i*.095,2.40+j*.077,2.230),.027,paper,False)
for i in range(11):cyl(laptop,"Speaker perforation",(1.38,2.405+i*.023,2.213),.005,.002,ink,n=8)
# Separate moving assemblies. The flyby reuses only the painted aircraft, with its stand left on the shelf.
def animate(obj,clip,keys):
    for frame,xyz in keys:
        obj.location=xyz;obj.keyframe_insert(data_path="location",frame=frame)
    obj.animation_data.action.name=clip
millroot=empty(mill,"cnc_carriage",(0,0,0));bpy.context.view_layer.update()
for ob in list(cnc.objects):
    if ob.name.startswith(("Red spindle","Router motor","Spindle collet","End mill","Spindle clamp","Spindle cooling","Split clamp","Clamp screw","Spindle black flex")):
        cnc.objects.unlink(ob);mill.objects.link(ob);parent_world(ob,millroot)
animate(millroot,"CNC finishing pass",[(1,(0,0,0)),(59,(.24,0,0)),(146,(-.22,0,0)),(201,(0,0,0))])
source=ROOT/"scene"/"aircraft.py"
exec(compile(source.read_text(encoding="utf-8"),str(source),"exec"),globals())
flightroot=empty(fly,"livery_flyby",(0,0,0));bpy.context.view_layer.update()
for ob in list(air.objects):
    if ob.name.startswith(("Display base","Airliner display mount")):continue
    copy=ob.copy();copy.data=ob.data.copy();fly.objects.link(copy)
    copy.matrix_world=Matrix.Scale(1.10,4) @ Matrix.Translation(-Vector(ac)) @ ob.matrix_world
    parent_world(copy,flightroot)
animate(flightroot,"Lakeshore flyby",[(1,(35,14,5.76)),(1801,(-35,14,5.60))])
scene.frame_set(1)

