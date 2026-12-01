"""Final work surfaces, aircraft paint and architectural daylight details."""
# Window openings and the sun share the same footprint.
roof=bpy.data.objects["Roof underside"]
roof.dimensions.x=16.2
roof.location.x=.47
# Doors and an additional board of drawings give the far wall a human scale.
for x in (7.39,-8.5):
    box(room,"Door frame",(x,4.11,1.89),(1.20,.18,3.78),metal,.012)
    box(room,"Steel service door",(x,4.00,1.83),(1.10,.10,3.66),muted,.012)
    box(room,"Door vision frame",(x,3.94,2.75),(.68,.033,.83),steel,.008)
    box(room,"Wired safety glass",(x,3.919,2.75),(.61,.019,.76),shade,.005)
    tube(room,"Lever handle",(x+.29,3.90,1.49),(x+.44,3.90,1.49),.018,steel)
# Retain the analyzer under the camera while also staging the assembled PCB behind it.
# The smaller board on brass standoffs is a display sample of the same layout.
center=Vector((-.99,-.82,1.800))
dest=Vector((-.42,.24,1.79))
scale=.67
for obj in list(pcb.objects):
    duplicate=obj.copy()
    duplicate.data=obj.data
    duplicate.name="PCB display sample | "+obj.name
    room.objects.link(duplicate)
    duplicate.matrix_world=Matrix.Translation(dest) @ Matrix.Scale(scale,4) @ Matrix.Translation(-center) @ obj.matrix_world
    duplicate.hide_render=False
for dx in (-.44,.44):
    for dy in (-.27,.27): cyl(room,"Prototype spacer",(dest.x+dx,dest.y+dy,1.753),.025,.065,gold,n=6)
# Livery as painted surface patches on the actual miniature fuselage.
import bisect
profile=[(-1.36,.025,.027),(-1.27,.105,.111),(-1.06,.149,.151),(.82,.15,.151),(1.12,.10,.11),(1.39,.009,.012)]
def hull(s,theta,offset):
    j=min(len(profile)-2,max(0,bisect.bisect_right([row[0] for row in profile],s)-1))
    a,b=profile[j:j+2]; t=(s-a[0])/(b[0]-a[0])
    ry=a[1]+(b[1]-a[1])*t+offset
    rz=a[2]+(b[2]-a[2])*t+offset
    return (ac[0]+s,ac[1]+ry*math.cos(theta),ac[2]+rz*math.sin(theta))
def stripe(name,mat,lower,upper,delta):
    vs=[]; fs=[]
    for i in range(83):
        s=-1.349+i*2.726/82
        a,b=lower(s),upper(s)
        for k in range(15):
            vs.append(hull(s,a+(b-a)*k/14,delta))
            if i and k:
                n=len(vs)-1;fs.append((n-16,n-15,n,n-1))
    obj=mesh(air,name,vs,fs,mat)
    for f in obj.data.polygons:f.use_smooth=True
edge_angle=lambda s:-.35+.14*math.sin(s*4.3)+.41*max(0,(s-.34))
stripe("Green belly sweep",livery_green,lambda s:-math.pi-edge_angle(s),edge_angle,.0042)
stripe("Navy pinstripe starboard",navy,lambda s:edge_angle(s)+.006,lambda s:edge_angle(s)+.105,.0053)
stripe("Navy pinstripe port",navy,lambda s:-math.pi-edge_angle(s)-.105,lambda s:-math.pi-edge_angle(s)-.006,.0053)
for old in [o for o in air.objects if o.name.startswith("Livery navy sweep")]:
    bpy.data.objects.remove(old,do_unlink=True)
label(air,"Fuselage titles","STRATHCONA-TWEEDSMUIR",(4.23,3.024,4.617),.041,livery_green)
label(air,"Nose titles","NIL NISI OPTIMUM",(4.22,3.025,4.534),.022,navy)
label(air,"Tail monogram","STS",(6.144,3.168,4.80),.074,navy)
# A source photo of Leo's enclosure and technical drawings pinned above the rear bench.
for name,center,w,h in (("motiontrack.jpg",(2.17,4.111,3.78),.69,.48),("kicad-routing.jpg",(1.36,4.109,3.87),.72,.48)):
    x,y,z=center
    box(room,"Paper mount",(x,y+.011,z),(w+.07,.014,h+.09),paper,.003)
    image_panel(room,"Bench reference "+name,ASSETS/name,center,w,h)
    for xx in (x-w*.38,x+w*.38):
        box(room,"Strip of masking tape",(xx,y-.012,z+h*.5),(.11,.007,.036),edge,.002)
# Cotton-covered flexible leads, compact connectors and unequal routes as in the prototype.
for ob in list(analyzer.objects):
    if ob.name.startswith("Jumper"): bpy.data.objects.remove(ob,do_unlink=True)
for i,(f,t,m,h,via) in enumerate([
    ((-1.45,-.75),(-.65,-.64),red,2.13,-.36),((-1.35,-.82),(-.54,-.99),black,2.065,-.61),
    ((-1.25,-.76),(-.61,-1.05),yellow,2.15,-.40),((-1.22,-.82),(-.55,-1.04),pico,2.14,-.48),
    ((-1.19,-.68),(-.73,-.61),white,2.09,-.46),((-.70,-.74),(-.69,-1.04),blue,2.04,-.79),
    ((-1.43,-.83),(-1.60,-1.11),red,2.045,-.94),((-.66,-.60),(-1.18,-.48),black,2.04,-.43)]):
    x,y=f; xx,yy=t
    cord(analyzer,"Signal jumper",[(x,y,1.918),(x+.012,y+.018,h-.056),((2*x+xx)/3,via,h),((x+2*xx)/3,via+.029,h-.014),(xx,yy,1.922)],.0105,m)
    for a,b in (f,t):
        box(analyzer,"Dupont socket",(a,b,1.94),(.033,.039,.079),black,.005)
for i in range(2):
    box(analyzer,"OLED header line",(-.60,-1.05+i*.033,1.992),(.16,.007,.002),cyan,0)
# Irregular cord bundle and strain relief on the staged controller.
for i,m in enumerate((black,red,blue,pico,yellow)):
    cord(bike,"Hall harness conductor",[(5.32,-1.91+i*.014,.40),(5.57,-1.83+i*.014,.42),(5.70,-1.85+i*.012,.28),(5.78,-1.85+i*.012,.275)],.008,m)
box(bike,"Hall connector housing",(5.82,-1.821,.277),(.11,.095,.068),ivory,.008)
for n in range(3):
    m=(blue,yellow,pico)[n]
    cyl(bike,"Phase bullet connector",(5.87,-2.24+n*.12,.28),.03,.091,gold,(1,0,0),16)
    cyl(bike,"Heat shrink sleeve",(5.815,-2.24+n*.12,.28),.032,.074,m,(1,0,0),16)
# Upright filament reels in a lower bin.
for j,mat in enumerate((ivory,black,ochre)):
    x=6.01+j*.239
    for dx in (-.097,.097):
        cyl(room,"Reel flange",(x+dx,2.87,1.19),.267,.026,gray,(1,0,0),40)
    cyl(room,"Wound filament",(x,2.87,1.19),.238,.178,mat,(1,0,0),48)
# Surface-mounted steel trunking and clamps.
tube(room,"Extraction header",(-8,3.74,4.38),(-2.98,3.74,4.38),.087,silver,36)
for i in range(10):
    x=-7.77+i*.48
    cyl(room,"Duct hoop",(x,3.74,4.38),.093,.036,metal,(1,0,0),24)
cord(room,"Machine extraction downpipe",[(-3.0,3.74,4.38),(-2.87,3.74,4.35),(-2.81,3.74,4.16),(-2.81,3.74,3.41),(-3.0,3.74,3.25),(-3.24,3.81,3.22)],.085,silver)
# Work in progress on the table: a woven USB lead, test probes and translucent organizer.
cord(room,"USB lead",[(1.63,2.45,2.19),(1.35,2.42,2.17),(.95,2.60,2.17),(.72,2.46,2.175),(.92,2.32,2.19),(1.15,2.38,2.17)],.016,black)
for i,m in enumerate((red,black)):
    x=2.02+i*.14
    cord(room,"Test lead",[(x,.54,1.755),(x+.15,.48,1.751),(x+.18,.82,1.748),(x-.14,1.10,1.736),(x-.23,1.00,1.741)],.012,m)
    tube(room,"Probe shank",(x-.23,1,1.759),(x-.44,.84,1.759),.027,m)
    tube(room,"Probe needle",(x-.44,.84,1.759),(x-.53,.78,1.759),.008,steel)
# A vise on the free end of the machining bench.
vx,vy=-6.30,2.23
cyl(cnc,"Tool base swivel",(vx,vy,1.843),.197,.10,metal)
box(cnc,"Soft-jaw fixture",(vx,vy,1.975),(.43,.28,.21),denim,.023)
for dx in (-.145,.155):
    box(cnc,"Ground vise jaw",(vx+dx,vy,2.098),(.09,.32,.09),steel,.009)
tube(cnc,"T handle spindle",(vx-.35,vy,1.964),(vx-.18,vy,1.964),.031,steel)
tube(cnc,"Sliding T handle",(vx-.35,vy-.045,1.85),(vx-.35,vy+.045,2.07),.012,steel)
