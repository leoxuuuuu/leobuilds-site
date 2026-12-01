"""Grade around the studio, a limestone cycle path, and an articulated outdoor rider."""
garden=collection("Lakeside garden and cycle path")
cycling=collection("Lakeside cyclist")
def garden_and_rider():
    grass=material("Meadow turf",(.15,.215,.093),rough=.96)
    gravel=material("Compacted limestone",(.43,.37,.26),rough=.95)
    shoulder=material("Trail shoulder",(.25,.27,.15),rough=.94)
    verge=material("Fine grass at trail edge",(.21,.28,.117),rough=.9)
    for mat,file in ((grass,"meadow.jpg"),(gravel,"limestone.jpg")):
        tex=mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image=bpy.data.images.load(str(ROOT/"scene"/file));tex.image.pack()
        mat.node_tree.links.new(tex.outputs["Color"],mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
    def make_strip(name,rows,mat):
        strips=12 if mat==grass else 1
        verts=[(x,lo+(hi-lo)*j/strips,z) for x,lo,hi,z in rows for j in range(strips+1)]
        faces=[]
        for i in range(len(rows)-1):
            for j in range(strips):
                a=i*(strips+1)+j;b=a+strips+1;faces.append((a,b,b+1,a+1))
        ob=mesh(garden,name,verts,faces,mat);uv=ob.data.uv_layers.new()
        for face in ob.data.polygons:
            col=face.index//strips
            for l,(s,t) in zip(face.loop_indices,((0,0),(1,0),(1,1),(0,1))):
                uv.data[l].uv=((col%4+s)/4,t)
        return ob
    # The workshop floor meets the same grade that carries the trail. The uneven far bank meets the panorama.
    xs=[-44+i for i in range(89)]
    bank=lambda x:22.2+.68*math.sin(x*.16)+.40*math.sin(x*.41)
    make_strip("Ground at workshop threshold",[(x,-18,bank(x),-.16) for x in xs],grass)
    path_y=17.0
    make_strip("Limestone bicycle path",[(x,path_y-1.13+.10*math.sin(.24*x),path_y+1.13+.10*math.sin(.24*x),-.149) for x in xs],gravel)
    for sign in (-1,1):
        pts=[(x,path_y+sign*w+.10*math.sin(.24*x),z) for x in xs for w,z in [(1.13,-.149),(1.31,-.161)]]
        mesh(garden,"Shoulder graded into meadow",pts,[(j,j+2,j+3,j+1) for j in range(0,len(pts)-2,2)],shoulder)
    r=random.Random(43);v=[];f=[]
    for _ in range(1100):
        x=r.uniform(-32,32);y=r.choice([r.uniform(13.6,15.64),r.uniform(18.4,bank(x))])
        h=r.uniform(.031,.145);w=.014;idx=len(v)
        v.extend([(x-w,y,-.157),(x+w,y,-.157),(x+.026,y+.013,h-.16)])
        f.append((idx,idx+1,idx+2))
    mesh(garden,"Meadow blades along the shoreline",v,f,verge)
    # One static bicycle and torso batch follows the route. The wheels, legs, and shoes retain independent pivots.
    jersey=material("Cyclist | ochre windbreaker",(.54,.248,.063),rough=.77)
    shorts=material("Cyclist | navy fabric",(.023,.046,.059),rough=.79)
    skinmat=material("Cyclist | warm complexion",(.38,.19,.109),rough=.74)
    helmet=material("Cyclist | chalk helmet",(.78,.76,.66),rough=.39)
    framepaint=material("Trail bike | moss enamel",(.122,.23,.16),.25,.34)
    root=empty(cycling,"shore_cyclist",(0,0,0))
    def oval(name,p,extent,mat,tilt=0):
        verts=[];faces=[];n=16
        for j in range(13):
            a=-math.pi/2+j*math.pi/12
            verts.extend([(extent[0]*math.cos(a)*math.cos(i*math.tau/n),extent[1]*math.cos(a)*math.sin(i*math.tau/n),extent[2]*math.sin(a)) for i in range(n)])
            if j:
                for i in range(n):
                    k=(j-1)*n+i;l=(j-1)*n+(i+1)%n;faces.append((k,l,l+n,k+n))
        o=mesh(cycling,name,verts,faces,mat);o.location=p;o.rotation_euler.y=tilt
        for f in o.data.polygons:f.use_smooth=True
        return o
    def rod(name,a,b,r,m):return tube(cycling,name,a,b,r,m,12)
    R=.46;rear=(-.79,0,R);front=(.79,0,R);crank=(-.07,0,.46);seat=(-.31,0,1.00);head=(.47,0,1.04)
    for a,b,th in [(rear,seat,.028),(rear,crank,.032),(seat,crank,.045),(seat,head,.044),(crank,(.52,0,.87),.064),(head,(.52,0,.87),.041)]:
        rod("Trail frame",a,b,th,framepaint)
    for s in (-1,1):
        rod("Fork",(.50,s*.068,.94),(.79,s*.068,.46),.029,gray)
    rod("Seat post",seat,(-.34,0,1.17),.029,gray)
    oval("Saddle",(-.31,0,1.167),(.16,.087,.043),black)
    rod("Stem",head,(.51,0,1.16),.027,gray)
    rod("Handlebar",(.51,-.242,1.16),(.51,.242,1.16),.022,gray)
    oval("Cyclist | jacket",(-.083,0,1.42),(.164,.193,.348),jersey,.64)
    oval("Cyclist | bib shorts",(-.269,0,1.175),(.17,.149,.148),shorts,.84)
    oval("Cyclist | collar",(.094,0,1.646),(.099,.104,.066),shorts)
    oval("Cyclist | face",(.142,0,1.768),(.108,.096,.132),skinmat,.10)
    oval("Cyclist | nose",(.239,0,1.764),(.032,.032,.032),skinmat)
    oval("Cyclist | helmet shell",(.133,0,1.854),(.147,.11,.082),helmet,-.08)
    oval("Helmet brim",(.224,0,1.84),(.091,.10,.015),helmet,-.12)
    oval("Riding glasses",(.221,0,1.801),(.04,.10,.028),gray,-.07)
    for y in (-.052,0,.052):oval("Helmet vent",(.14,y,1.922-abs(y)*.40),(.071,.010,.010),gray,-.08)
    for s in (-1,1):
        rod("Cyclist | upper sleeve",(.067,s*.145,1.608),(.192,s*.202,1.353),.062,jersey)
        rod("Cyclist | forearm",(.192,s*.202,1.353),(.492,s*.222,1.185),.044,skinmat)
        oval("Cyclist | glove",(.508,s*.226,1.173),(.049,.039,.042),shorts)
        rod("Helmet strap",(.122,s*.092,1.851),(.181,s*.075,1.69),.006,gray)
        oval("Ear",(.116,s*.090,1.764),(.026,.013,.037),skinmat)
    for x,z,rad in ((crank[0],crank[2],.118),(rear[0],rear[2],.052)):
        cyl(cycling,"Drivetrain sprocket",(x,-.076,z),rad,.011,gray,(0,1,0),32)
    for sg in (-1,1):
        rod("Chain run",(crank[0],-.08,crank[2]+sg*.115),(rear[0],-.08,rear[2]+sg*.05),.007,gray)
    static=[o for o in cycling.objects if o!=root]
    bpy.context.view_layer.update()
    for o in static:parent_world(o,root)
    action=bpy.data.actions.new("Pedal cadence")
    def articulated(obj):
        obj.parent=root
        anim=obj.animation_data_create();anim.action=action
        anim.action_slot=action.slots.new('OBJECT',obj.name)
        obj["rider_joint"]=True
        return obj
    def wheel(label,x):
        pts=[];faces=[];ids=[]
        for rad,thick,side,mat in [(R-.029,.029,.037,0),(R-.069,.011,.020,1)]:
            start=len(pts)
            for i in range(48):
                a=i*math.tau/48
                for j in range(8):
                    b=j*math.tau/8;rr=rad+thick*math.cos(b)
                    pts.append((rr*math.cos(a),side*math.sin(b),rr*math.sin(a)))
                    k=start+i*8+j;l=start+i*8+(j+1)%8;h=start+((i+1)%48)*8
                    faces.append((k,l,h+(j+1)%8,h+j));ids.append(mat)
        for j in range(24):
            a=j*math.tau/24;dx,dz=math.cos(a),math.sin(a);h=len(pts)
            pts.extend([(-dz*.004,.014*(-1)**j,dx*.004),(dz*.004,.014*(-1)**j,-dx*.004),((R-.07)*dx,0,(R-.07)*dz)])
            faces.append((h,h+1,h+2));ids.append(1)
        ob=mesh(cycling,label,pts,faces,black);ob.data.materials.append(silver);ob.location=(x,0,R)
        for f,mi in zip(ob.data.polygons,ids):f.material_index=mi;f.use_smooth=True
        return articulated(ob)
    wheels=[wheel("Trail front wheel",front[0]),wheel("Trail rear wheel",rear[0])]
    legs=[];cranks=[]
    for sign in (-1,1):
        bones=[]
        for name,length,width,mat in [("Cycling shorts",.444,.081,shorts),("Lower leg",.463,.054,skinmat)]:
            obj=oval(name,(0,0,0),(width,width*.88,length*.53),mat)
            bones.append(articulated(obj))
        shoe=articulated(oval("Cycling shoe",(0,0,0),(.113,.061,.048),shorts))
        pedal=box(cycling,"Trail pedal",(-.05,0,-.044),(.136,.107,.020),gray,.008)
        pedal.parent=shoe
        arm=cyl(cycling,"Trail crank arm",(0,0,0),.016,.185,silver,n=12)
        for v in arm.data.vertices:v.co.z+=.0925
        arm.location=(crank[0],sign*.108,crank[2]);cranks.append((sign,articulated(arm)))
        legs.append((sign,bones,shoe))
    for i in range(33):
        f=i+1;phase=math.tau*i/32
        for wheel_ob in wheels:
            wheel_ob.rotation_euler.y=phase
            wheel_ob.keyframe_insert(data_path="rotation_euler",frame=f,group="Wheel rotation")
        for sign,arm in cranks:
            arm.rotation_euler.y=phase+(math.pi if sign>0 else 0)
            arm.keyframe_insert(data_path="rotation_euler",frame=f)
        for sign,bones,shoe in legs:
            a=phase+(math.pi if sign>0 else 0)
            hx,hz=-.27,1.187
            ex=crank[0]+.185*math.sin(a);ez=crank[2]+.185*math.cos(a)+.053
            dx,dz=ex-hx,ez-hz;dist=math.hypot(dx,dz);l1,l2=.444,.463
            at=(l1*l1-l2*l2+dist*dist)/(2*dist);offset=math.sqrt(max(0,l1*l1-at*at))
            kx=hx+(dx*at-dz*offset)/dist;kz=hz+(dz*at+dx*offset)/dist
            for ob,(x0,z0,x1,z1) in zip(bones,[(hx,hz,kx,kz),(kx,kz,ex,ez)]):
                ob.location=((x1+x0)/2,sign*.108,(z1+z0)/2)
                ob.rotation_mode='QUATERNION';ob.rotation_quaternion=Vector((x1-x0,0,z1-z0)).to_track_quat('Z','Y')
                ob.keyframe_insert(data_path="location",frame=f);ob.keyframe_insert(data_path="rotation_quaternion",frame=f)
            shoe.location=(ex+.05,sign*.118,ez-.02);shoe.keyframe_insert(data_path="location",frame=f)
    # Cycles in Blender continue pedalling for the full crossing.
    for slot in action.slots:
        channelbag=action.layers[0].strips[0].channelbag(slot)
        if channelbag:
            for fc in channelbag.fcurves:
                for key in fc.keyframe_points:key.interpolation='LINEAR'
                fc.modifiers.new("CYCLES")
    for frame,x in [(1,-2.1),(379,32),(380,-37),(769,-2.1)]:
        root.location=(x,path_y,-.149);root.keyframe_insert(data_path="location",frame=frame)
    action2=root.animation_data.action;action2.name="Lakeside ride"
    for fc in action2.layers[0].strips[0].channelbag(root.animation_data.action_slot).fcurves:
        for key in fc.keyframe_points:key.interpolation='CONSTANT' if key.co.x==379 else 'LINEAR'
    scene.frame_set(1)
    return root,static
rider_root,rider_static=garden_and_rider()
