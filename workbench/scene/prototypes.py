"""Small-scale fabrication details visible in station close-ups."""
# Move the articulated lamp to the electronics side of the laptop sight line.
for o in room.objects:
    if o.name.startswith(("Articulated light","Friction pivot","Pivot bolt","Spun aluminium","Task lens")):
        o.location.x-=1.10
for o in lights.objects:
    if o.name.startswith("Electronics work light"):o.location.x-=1.10
cyl(room,"Task lamp mounting shoe",(1.4,1.85,1.768),.126,.08,muted)
tube(room,"Task lamp mounting post",(1.4,1.85,1.79),(1.4,1.85,2.19),.053,muted)
for o in list(motion.objects):
    if o.name.startswith(("Wearable main shell","Raised shell","Tactile side","Wearable strap","Woven strap","Strap weft","OLED recess","OLED lit area","OLED glyph","Phone heading","Phone workout","iPhone display")):
        bpy.data.objects.remove(o,do_unlink=True)
filament=material("Ivory PLA with layer lines",(.73,.70,.60),rough=.54)
nd=filament.node_tree.nodes;ln=filament.node_tree.links
tc=nd.new("ShaderNodeTexCoord"); wave=nd.new("ShaderNodeTexWave"); wave.bands_direction="Z"; wave.inputs["Scale"].default_value=62.;ln.new(tc.outputs["Object"],wave.inputs["Vector"])
bump=nd.new("ShaderNodeBump");bump.inputs["Strength"].default_value=.16;bump.inputs["Distance"].default_value=.0015;ln.new(wave.outputs["Fac"],bump.inputs["Height"]);ln.new(bump.outputs[0],nd.get("Principled BSDF").inputs["Normal"])
# The stepped end, narrowing sides and rails follow the supplied enclosure photos and assembly animation.
outline=[(-.57,-.168),(-.51,-.249),(-.36,-.267),(-.23,-.228),(.13,-.216),(.33,-.256),(.49,-.247),(.57,-.134),(.57,.134),(.49,.247),(.33,.256),(.13,.216),(-.23,.228),(-.36,.267),(-.51,.249),(-.57,.168)]
def casing_shell(c,name,center,ringspec,mat):
    x,y=center;n=len(outline)
    points=[(x+a*s,y+b*s,z) for z,s in ringspec for a,b in outline]
    faces=[tuple(reversed(range(n)))]
    for j in range(len(ringspec)-1):
        for i in range(n):
            k=j*n+i; l=j*n+(i+1)%n
            faces.append((k,l,l+n,k+n))
    faces.append(tuple(range(len(points)-n,len(points))))
    return mesh(c,name,points,faces,mat,.009)
wx,wy=1.14,-.455
casing_shell(motion,"Printed enclosure bucket",(wx,wy),[(1.804,.91),(1.835,.99),(2.046,1)],filament)
casing_shell(motion,"Snap lid parting line",(wx,wy),[(2.045,1.003),(2.054,1.002)],muted)
casing_shell(motion,"Contoured lid",(wx,wy),[(2.055,1.012),(2.082,1.012),(2.103,.955)],filament)
for s in (-1,1):
    pts=[(wx-.50,wy+s*.168,2.11),(wx-.30,wy+s*.228,2.114),(wx+.22,wy+s*.197,2.114),(wx+.45,wy+s*.214,2.115)]
    cord(motion,"Raised printed perimeter rib",pts,.013,filament,False)
    cyl(motion,"Lid fastener",(wx-.38,wy+s*.150,2.108),.024,.013,metal,n=12)
    box(motion,"Fastener slot",(wx-.38,wy+s*.150,2.116),(.029,.005,.003),gray,0)
box(motion,"OLED aperture",(wx+.065,wy,2.107),(.273,.174,.018),black,.012)
box(motion,"OLED cover lens",(wx+.065,wy,2.117),(.219,.120,.009),screen,.005)
label(motion,"OLED status","REPS",(wx-.026,wy+.008,2.124),.039,cyan,False)
for i in range(6):box(motion,"OLED progress cell",(wx-.007+i*.023,wy-.023,2.124),(.016,.015,.004),cyan,.001)
# Nylon band feeding through the enclosure's underside.
for sign in (-1,1):
    v=[];f=[]
    for i in range(19):
        t=i/18; y=wy+sign*(.14+t*.41)
        x=wx+.046*math.sin(t*2.4)*sign;z=1.77+.044*(1-t)**2+.011*math.sin(t*3)
        v.extend([(x-.103,y,z),(x+.103,y,z)])
        if i:f.append((i*2-2,i*2-1,i*2+1,i*2))
        if i%2==0:box(motion,"Nylon weft",(x,y,z+.004),(.195,.005,.005),gray,.001)
    mesh(motion,"Nylon wristband",v,f,black)
    for side in (-1,1):cord(motion,"Band selvedge",[v[i*2+(side==1)] for i in range(19)],.005,gray)
# Real screenshot on the flat iPhone glass. UV corners are taken from the supplied demo frame.
im=bpy.data.images.load(str(ASSETS/"motion-log-frame.jpg"),check_existing=True);im.pack()
m=material("Motion Log | original demonstration frame",(.74,.74,.71),rough=.28)
tex=m.node_tree.nodes.new("ShaderNodeTexImage");tex.image=im
bs=m.node_tree.nodes.get("Principled BSDF");m.node_tree.links.new(tex.outputs[0],bs.inputs["Base Color"]);m.node_tree.links.new(tex.outputs[0],bs.inputs["Emission Color"]);bs.inputs["Emission Strength"].default_value=.31
deck=[(-.207,-.397),(.207,-.397),(.207,.397),(-.207,.397)]
co,si=math.cos(.18),math.sin(.18)
o=mesh(motion,"iPhone | Motion Log screen",[(1.96+x*co-y*si,-.95+x*si+y*co,1.874) for x,y in deck],[(0,1,2,3)],m)
uv=o.data.uv_layers.new()
for loop,(px,py) in zip(uv.data,[(201,313),(326,319),(370,52),(237,16)]):loop.uv=(px/576,1-py/324)
# Replace the solid stepped test print with the deposited perimeter of a wearable enclosure.
for o in list(printer.objects):
    if o.name.startswith(("Printed layer","Spool flange","Spool spindle","Blue filament winding")):
        bpy.data.objects.remove(o,do_unlink=True)
print_blue=material("Indigo PLA filament",(.035,.100,.245),rough=.40)
for i in range(28):
    z=2.456+i*.009
    for inset in (0,.025):
        pts=[(5.08+a*(.95-inset),2.95+b*(.99-inset),z) for a,b in outline]
        cord(printer,"Deposited perimeter "+str(i+1),pts+[pts[0]],.0058,print_blue,False)
for i in range(8):
    tube(printer,"Infill bead",(4.76+i*.083,2.773,2.458),(4.84+i*.083,3.12,2.462),.007,print_blue,8)
def rim(c,name,loc,r,wire,m,axis=(0,1,0),facets=50):
    x,y,z=loc
    bpy.ops.mesh.primitive_torus_add(major_segments=facets,minor_segments=8,major_radius=r,minor_radius=wire,location=loc)
    o=bpy.context.object;o.rotation_euler=Vector(axis).to_track_quat("Z","Y").to_euler();return place(o,name,c,m)
# Reorient reel so its open flange, hub and spokes are visible from the front.
sx,sy,sz=5.73,3.44,3.37
cyl(printer,"Wound filament core",(sx,sy,sz),.257,.29,print_blue,(0,1,0),64)
for i in range(12):
    rim(printer,"Visible filament winding",(sx,sy-.135+i*.023,sz),.253,.008,blue)
for side in (-1,1):
    y=sy+side*.163
    rim(printer,"Perforated spool lip",(sx,y,sz),.304,.027,metal)
    cyl(printer,"Spool hub",(sx,y,sz),.066,.055,metal,(0,1,0),32)
    for i in range(6):
        a=i*math.tau/6
        tube(printer,"Radial spool web",(sx+.063*math.cos(a),y,sz+.063*math.sin(a)),(sx+.293*math.cos(a+.22),y,sz+.293*math.sin(a+.22)),.023,gray,10)
cyl(printer,"Spool axle",(sx,sy,sz),.03,.41,steel,(0,1,0),20)
# Extruder fan guard, cooling fins, heater block and nozzle taper.
for o in list(heads.objects):
    if o.name.startswith(("Nozzle","Extruder fan blade")):bpy.data.objects.remove(o,do_unlink=True)
scene.frame_set(1);bpy.context.view_layer.update()
for o in [cyl(heads,"Cooling fan interior",(5.05,2.46,3.08),.085,.035,black,(0,1,0),32),
          cyl(heads,"Fan centre label",(5.05,2.434,3.08),.029,.015,steel,(0,1,0),24),
          box(heads,"Heater block",(5.05,2.66,2.866),(.125,.12,.07),metal,.008)]:
    parent_world(o,head)
for i in range(6):
    a=i*math.tau/6
    o=tube(heads,"Fan grille wire",(5.05+.025*math.cos(a),2.424,3.08+.025*math.sin(a)),(5.05+.08*math.cos(a+.30),2.424,3.08+.08*math.sin(a+.30)),.005,steel,8);parent_world(o,head)
for i in range(5):parent_world(cyl(heads,"Hotend fin",(5.05,2.66,2.91+i*.018),.07,.007,steel,n=20),head)
bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=.013,radius2=.046,depth=.077,location=(5.05,2.66,2.796))
parent_world(place(bpy.context.object,"Brass nozzle taper",heads,gold),head)
for x in (4.08,6.06):
    for z in (2.30,3.71):
        box(printer,"Extrusion gusset",(x,2.435,z),(.207,.028,.150),metal,.005)
        for dx in (-.059,.059):cyl(printer,"Gusset bolt",(x+dx,2.417,z),.017,.013,steel,(0,1,0),8)
for i in range(3):
    box(printer,"Screen parameter",(5.75,2.178,2.36-i*.025),(.099-i*.011,.004,.005),white_cool,0)
for o in printer.objects:
    if o.name.startswith("Filament feed"):
        pts=o.data.splines[0].bezier_points;pts[0].co=(5.73,3.44,3.63)
# Supply a more faithful rear hub and tensioned motor cable to the e-bike station.
cyl(bike,"Rear hub motor shell",(3.98,by,.78),.231,.223,metal,(0,1,0),48)
for i in range(9):
    a=i*math.tau/9
    cyl(bike,"Hub cover fastener",(3.98+.190*math.cos(a),by-.12,.78+.190*math.sin(a)),.014,.012,steel,(0,1,0),6)
