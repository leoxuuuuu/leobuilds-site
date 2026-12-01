"""Product model of the school-livery 737-800, in the coordinate system of the display stand."""
def build_aircraft():
    for obj in list(air.objects):
        if not obj.name.startswith(("Display base","Airliner display mount")):
            bpy.data.objects.remove(obj,do_unlink=True)
    import bisect
    center=Vector(ac)
    shell=material("School livery | enamel",(.80,.82,.81),.16,.27)
    paint_image=bpy.data.images.load(str(ROOT/"scene"/"737-fuselage.jpg"));paint_image.pack()
    nodes=shell.node_tree.nodes
    tex=nodes.new("ShaderNodeTexImage");tex.image=paint_image
    shell.node_tree.links.new(tex.outputs["Color"],nodes.get("Principled BSDF").inputs["Base Color"])
    wing=material("Boeing grey wing finish",(.52,.56,.57),.43,.32)
    lip=material("Polished leading edges",(.64,.70,.72),.77,.22)
    seam=material("Aircraft access seams",(.18,.22,.23),.20,.5)
    window=material("Flight deck glazing",(.022,.061,.081),.47,.14)
    tire=material("Engine intake shadow",(.023,.028,.031),.42,.32)
    emerald=material("School green nacelles",(.029,.115,.073),.33,.24)
    amber=material("School gold fin",(.54,.36,.135),.29,.29)
    def world(x,y,z):return center+Vector((x,y,z))
    def geom(name,vertices,faces,m,smooth=False):
        ob=mesh(air,name,[center+Vector(v) for v in vertices],faces,m)
        if smooth:
            for p in ob.data.polygons:p.use_smooth=True
        return ob
    # The section centres rise through the tailcone. Cockpit height changes independently of the nose radius.
    sections=[(-1.46,.003,.003,-.039),(-1.448,.029,.025,-.041),(-1.423,.049,.041,-.038),
              (-1.37,.078,.064,-.031),(-1.30,.103,.084,-.026),(-1.23,.122,.108,-.015),
              (-1.15,.133,.139,-.001),(-1.06,.141,.149,.002),(-.93,.143,.151,.003),
              (.77,.143,.151,.003),(.91,.138,.146,.006),(1.03,.121,.129,.020),
              (1.17,.093,.102,.038),(1.30,.061,.071,.061),(1.414,.025,.032,.088),(1.49,.004,.006,.104)]
    limits=[r[0] for r in sections]
    def radius(x):
        j=max(0,min(len(limits)-2,bisect.bisect_right(limits,x)-1))
        a,b=sections[j:j+2];t=(x-a[0])/(b[0]-a[0])
        return [a[i]+t*(b[i]-a[i]) for i in (1,2,3)]
    def skin(x,t,side=-1,offset=0):
        ry,rz,z=radius(x)
        return (x,side*(ry+offset)*math.cos(t),z+(rz+offset)*math.sin(t))
    xs=sorted(set(limits+[round(-1.46+2.95*k/104,6) for k in range(1,104)]))
    n=72;vs=[];fs=[]
    for i,x in enumerate(xs):
        for j in range(n):
            vs.append(skin(x,-math.pi/2+j*math.tau/n))
            if i:
                a=(i-1)*n+j;b=(i-1)*n+(j+1)%n
                fs.append((a,a+n,b+n,b))
    hull=geom("737-800 | painted fuselage",vs,fs,shell,True)
    uv=hull.data.uv_layers.new(name="Livery wrap")
    for f in hull.data.polygons:
        seam_wrap=any(v%n==0 for v in f.vertices) and any(v%n==n-1 for v in f.vertices)
        for l in f.loop_indices:
            v=hull.data.loops[l].vertex_index;j=v%n
            uv.data[l].uv=((xs[v//n]+1.46)/2.95,1 if seam_wrap and j==0 else j/n)
    for sign in (-1,1):
        panes=[[(-1.30,1.47),(-1.257,1.46),(-1.207,.91),(-1.262,.85)],
               [(-1.258,.819),(-1.202,.872),(-1.143,.64),(-1.200,.49)],
               [(-1.193,.465),(-1.134,.614),(-1.094,.557),(-1.112,.40)]]
        for pane in panes:
            verts=[];faces=[]
            for j in range(7):
                for i in range(7):
                    u=i/6;v=j/6
                    a,b,c,d=pane
                    x,t=[(1-v)*((1-u)*a[k]+u*b[k])+v*((1-u)*d[k]+u*c[k]) for k in (0,1)]
                    verts.append(skin(x,t,sign,.0025))
                    if i and j:
                        h=j*7+i;faces.append((h-8,h-7,h,h-1))
            geom("737 flight deck | windscreen",verts,faces,window,True)
        def airfoil(name,stations,material):
            # Each span station is a closed airfoil loop, including the upturned tip.
            profile=[(0,0),(.032,.52),(.12,.91),(.30,1),(.62,.57),(.88,.22),(1,.04),(1,-.035),(.67,-.17),(.33,-.32),(.10,-.44),(.025,-.31)]
            pts=[];faces=[];k=len(profile)
            for j,(y,x,ch,z,h) in enumerate(stations):
                for u,v in profile:pts.append((x+ch*u,sign*y,z+h*v))
                if j:
                    for i in range(k):
                        a=(j-1)*k+i;b=(j-1)*k+(i+1)%k;faces.append((a,b,b+k,a+k))
            faces.append(tuple(range(len(pts)-k,len(pts))))
            ob=geom(name,pts,faces,material,True);ob.data.materials.append(lip)
            for p in ob.data.polygons:
                if p.index%k in (0,11) and p.index<len(faces)-1:p.material_index=1
            return ob
        stations=[(.083,-.36,.79,-.070,.054),(.23,-.302,.67,-.067,.046),
                  (.59,-.107,.44,-.032,.034),(1.03,.145,.26,.031,.018),
                  (1.23,.265,.154,.065,.010),(1.28,.293,.126,.08,.008),
                  (1.307,.313,.109,.131,.007),(1.34,.363,.085,.242,.006),(1.35,.395,.062,.281,.005)]
        airfoil("737 wing | blended winglet",stations,wing)
        for fraction,rows in ((.17,stations[1:5]),(.74,stations[:6])):
            pts=[world(x+ch*fraction,sign*y,z+h*(.93 if fraction<.2 else .42)+.0016) for y,x,ch,z,h in rows]
            cord(air,"Wing skin | slat and flap joint",pts,.0012,seam,False)
        for y in (.39,.73,.99):
            x=-.30+(y-.23)*.56;ch=.67-(y-.23)*.55;z=-.065+.12*(y-.23)
            rings(air,"Flap track fairing",world(x+ch*.78,sign*y,z-.040),(1,0,0),
                  [(-.09,.002,.003),(-.05,.022,.026),(.025,.029,.033),(.11,.020,.016),(.20,.002,.002)],wing,20)
        airfoil("Horizontal stabilizer",[(.047,.937,.40,.073,.024),(.30,1.04,.27,.117,.016),(.52,1.18,.115,.161,.008),(.54,1.20,.085,.165,.005)],wing)
        ey=sign*.414;ez=-.139
        # The CFM56 has a flattened lower lip, a recessed fan and a stepped exhaust cone.
        ex=-.32
        ep=[(-.205,.103),(-.197,.110),(-.176,.115),(-.106,.119),(.032,.112),(.097,.099),(.121,.085),
            (.121,.077),(.098,.078),(-.16,.084),(-.194,.091),(-.205,.098)]
        n=44;pts=[];faces=[]
        for j,(x,r) in enumerate(ep):
            for i in range(n):
                a=math.tau*i/n;v=max(-.84,math.sin(a))
                pts.append((ex+x,ey+r*math.cos(a),ez+r*v))
                b=j*n+i;c=j*n+(i+1)%n;faces.append((b,c,((j+1)%len(ep))*n+(i+1)%n,((j+1)%len(ep))*n+i))
        cowling=geom("CFM56 | inlet and green cowling",pts,faces,emerald,True)
        cowling.data.materials.append(lip);cowling.data.materials.append(tire)
        for face in cowling.data.polygons:
            band=face.index//n;face.material_index=1 if band in (0,1,10,11) else (2 if band in (6,7,8,9) else 0)
        cyl(air,"Fan disk",world(ex-.139,ey,ez),.088,.008,tire,(1,0,0),44)
        blades=[];faces=[]
        for i in range(24):
            a=math.tau*i/24
            for r,b,ax in ((.018,0,-.157),(.08,.16,-.164),(.085,.29,-.153),(.026,.19,-.151)):
                blades.append((ex+ax,ey+r*math.cos(a+b),ez+r*math.sin(a+b)))
            j=4*i;faces.append((j,j+1,j+2,j+3))
        geom("CFM56 | swept fan blades",blades,faces,seam)
        rings(air,"Fan spinner",world(ex-.158,ey,ez),(1,0,0),[(-.035,.003,.003),(-.027,.016,.016),(.014,.029,.029)],tire,30)
        rings(air,"Core exhaust and plug",world(ex+.129,ey,ez),(1,0,0),[(-.04,.073,.073),(.047,.068,.068),(.07,.056,.056),(.074,.032,.032),(.15,.003,.003)],gray,36)
        airfoil("Engine pylon",[(.38,-.43,.36,-.047,.041),(.448,-.43,.34,-.049,.030)],wing)
        cyl(air,"Wingtip navigation lens",world(.322,sign*1.294,.095),.007,.014,red if sign<0 else livery_green,(1,0,0),12)
    # The vertical fin is thickest at its root. Both painted faces have a rudder hinge.
    fin=[(.078,.61,.68,.030),(.134,.77,.53,.026),(.202,.857,.438,.021),(.493,1.106,.214,.009),(.536,1.144,.158,.004)]
    pts=[];faces=[];profile=[(0,0),(.13,-.76),(.31,-1),(1,-.055),(1,.055),(.31,1),(.13,.76)]
    k=len(profile)
    for j,(z,x,ch,th) in enumerate(fin):
        pts.extend([(x+ch*u,th*v,z) for u,v in profile])
        if j:
            for i in range(k):
                a=(j-1)*k+i;b=(j-1)*k+(i+1)%k;faces.append((a,a+k,b+k,b))
    faces.append(tuple(range(len(pts)-k,len(pts))))
    tailmark=amber.node_tree.nodes.new("ShaderNodeTexImage")
    tailmark.image=bpy.data.images.load(str(ROOT/"scene"/"737-tail.jpg"));tailmark.image.pack()
    amber.node_tree.links.new(tailmark.outputs['Color'],amber.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    fin_obj=geom("Vertical stabilizer | school gold",pts,faces,amber,True)
    uv=fin_obj.data.uv_layers.new()
    for loop in fin_obj.data.loops:
        idx=loop.vertex_index;u=profile[idx%k][0];z=fin[idx//k][0]
        uv.data[loop.index].uv=(u,(z-.078)/(.536-.078))
    for sign in (-1,1):
        cord(air,"Rudder hinge",[world(x+.75*ch,sign*th*.43,z) for z,x,ch,th in fin[1:]],.0018,seam,False)
    for x in (-.48,.53):
        geom("Dorsal antenna",[(x,0,.15),(x+.038,0,.149),(x+.024,0,.193),(x+.015,0,.19)],[(0,1,2,3)],white_cool)
    bpy.context.view_layer.update()
build_aircraft()
