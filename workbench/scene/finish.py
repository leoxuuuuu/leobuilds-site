"""Reference-based car assembly, machining stock and finishing touches."""
# Keep the native file intact and place it in the fixture, where the tabs read as stock.
stock=bpy.data.objects["PEAK PERFORMANCE V16 | original STL"]
stock.data.materials.clear()
stock.data.materials.append(edge)
for poly in stock.data.polygons: poly.material_index=0
stock.scale=(.0063,)*3
stock.location=(-4.25,1.07,2.351)
stock.rotation_euler.z=0
for ob in list(cnc.objects):
    if ob.name.startswith(("Prototype wheel","Axle end","Maple decal","Dark wheel spoke")):
        bpy.data.objects.remove(ob,do_unlink=True)
# A finished rolling prototype next to the clamped CAD study.
cx,cy,cz=-5.53,-.075,1.805
rings(cnc,"Final prototype / main shell",(cx,cy,cz+.149),(1,0,0),
      [(-.88,.047,.023),(-.68,.070,.04),(-.39,.091,.051),(-.10,.127,.082),(.13,.125,.113),(.49,.135,.131),(.79,.097,.091)],indigo,32)
for s in (-1,1):
    pts=[(cx-.44,cy+s*.072,cz+.15),(cx-.19,cy+s*.232,cz+.14),(cx+.23,cy+s*.249,cz+.14),(cx+.39,cy+s*.112,cz+.14)]
    pts+= [(x,y,z+.08+(x-cx)*.029) for x,y,z in pts]
    mesh(cnc,"Sidepod",pts,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],indigo,.018)
for dx in (-.54,.54):
    tube(cnc,"Hollow axle",(cx+dx,cy-.324,cz+.151),(cx+dx,cy+.324,cz+.151),.018,metal)
    for s in (-1,1):
        wy=cy+s*.308
        cyl(cnc,"Racing slick",(cx+dx,wy,cz+.15),.15,.117,black,(0,1,0),40)
        cyl(cnc,"Wheel centre",(cx+dx,wy+s*.061,cz+.15),.052,.009,metal,(0,1,0),20)
        cyl(cnc,"Hollow axle end",(cx+dx,wy+s*.071,cz+.15),.018,.008,steel,(0,1,0),12)
for z,dx,w,d in ((.080,-.82,.16,.75),(.142,-.77,.10,.67),(.37,.62,.18,.63)):
    box(cnc,"Airfoil element",(cx+dx,cy,cz+z),(w,d,.031),white_cool,.013)
for s in (-1,1):
    box(cnc,"Front wing endplate",(cx-.79,cy+s*.351,cz+.116),(.24,.021,.106),white_cool,.011)
    box(cnc,"Rear wing pylon",(cx+.64,cy+s*.24,cz+.248),(.09,.019,.22),white_cool,.009)
box(cnc,"Nose roundel",(cx-.50,cy,cz+.207),(.181,.126,.008),paper,.003)
label(cnc,"Race number","20",(cx-.563,cy-.043,cz+.213),.088,ink,False)
for dx in (.35,.49):
    box(cnc,"Race stripes",(cx+dx,cy,cz+.282),(.054,.117,.005),white_cool,.001)
# Low left and rear safety splash panels with folded edges and visible mounting screws.
box(cnc,"Router folded rear shield",(-4.77,2.38,2.47),(3.44,.048,.86),ivory,.012)
box(cnc,"Safety panel hem",(-4.77,2.351,2.91),(3.44,.074,.035),steel,.006)
for xx in (-6.42,-3.11):
    box(cnc,"Lateral swarf guard",(xx,1.42,2.30),(.045,1.68,.41),ivory,.016)
    for yy in (.69,1.33,1.98):
        cyl(cnc,"Guard rivet",(xx-.029,yy,2.43),.018,.014,steel,(1,0,0),10)
for i in range(3):
    zz=3.05+i*.066
    tube(cnc,"Spindle black flex",(-4.93,1.34,zz),(-4.93,1.54,zz+.1),.024,black)
# Keep the rear display in context. A task lamp illuminates the work directly in front.
anchor=Vector((.04,3.57,2.13))
bpy.context.view_layer.update()
for o in list(asic.objects):
    o.matrix_world=Matrix.Translation(anchor)@Matrix.Scale(.81,4)@Matrix.Translation(-anchor)@o.matrix_world
bpy.data.objects["hotspot_uwasic"].location.z=3.18
for dx in (-.09,.09):
    cord(room,"Articulated light parallel arm",[(2.50+dx,1.85,2.17),(2.50+dx,1.85,2.71),(2.21+dx,1.36,3.06),(1.72+dx,1.17,2.93)],.022,muted,False)
for x,y,z in ((2.50,1.85,2.71),(2.21,1.36,3.06),(1.72,1.17,2.93)):
    cyl(room,"Friction pivot",(x,y,z),.077,.242,muted,(1,0,0),24)
    cyl(room,"Pivot bolt",(x+.13,y,z),.031,.029,steel,(1,0,0),6)
rings(room,"Spun aluminium shade",(1.69,1.16,2.91),(0,-.14,-1),[(-.065,.053,.053),(0,.077,.077),(.13,.182,.182),(.154,.192,.192)],muted,36)
cyl(room,"Task lens",(1.69,1.138,2.749),.177,.016,strip_light,(0,-.14,-1),32)
light("Electronics work light",(1.69,1.13,2.72),(1.10,.06,1.80),22,.28,(1,.78,.51))
# Inscribed machine plaques, PCB package details and paper at the CNC bench.
box(cnc,"Machine serial plate",(-5.93,1.394,3.197),(.48,.015,.115),metal,.006)
label(cnc,"Machine maker line","X / Y   ROUTER",(-6.14,1.382,3.184),.051,paper)
for yy in (-.92,-.72):
    for xx in (-1.51,-1.43,-1.16):
        box(analyzer,"0402 passive",(xx,yy+.084,1.978),(.026,.014,.013),silver,.002)
# The scale of the bicycle fork and saddle follows the wheel reference.
saddle=bpy.data.objects.get("Saddle")
if saddle: bpy.data.objects.remove(saddle,do_unlink=True)
rings(bike,"Saddle leather",(4.58,by,2.005),(1,0,0),[(-.22,.075,.035),(-.16,.145,.050),(-.04,.128,.047),(.08,.059,.033),(.23,.04,.026)],black,24)
for s in (-1,1):
    cord(bike,"Saddle rail",[(4.42,by+s*.08,1.976),(4.49,by+s*.05,1.914),(4.66,by+s*.05,1.918),(4.75,by+s*.029,1.979)],.011,steel)
    tube(bike,"Brake lever",(5.72,by+s*.22,2.12),(5.80,by+s*.33,2.07),.016,steel)
for ratio in (.31,.49,.67):
    pos=Vector(bb).lerp(Vector(hb),ratio)
    tube(bike,"Cable tie band",pos-Vector((.015,0,.009)),pos+Vector((.015,0,.009)),.101,black)
def diagonal_decal(msg,p,a):
    o=label(bike,"Downtube screen print",msg,p,.058,ink)
    o.rotation_euler=(math.pi/2,-a,0)
diagonal_decal("ELECTRIUM",(5.13,by-.095,.96),.48)
for ob in list(bike.objects):
    if ob.name.startswith("Tire tread"):
        ob.scale.y=.77
        ob.scale.z=.68
# The aerial work light crosses a source of controlled daylight. Real rails cast the shadows.
light("Direct daylight through front west bay",(-7.55,-3.8,5.78),(1.2,2.1,1.12),1600,2.45,(1,.84,.62))
