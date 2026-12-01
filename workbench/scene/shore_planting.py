"""Birch branches, leaf clusters, and small details around the west windows."""
trees = collection("Seasonal planting")


def plant_shore():
    randomizer = random.Random(71)
    bark = material("Silver birch bark", (.42, .39, .32), rough=.85)
    fleck = material("Charcoal bark lenticels", (.095, .087, .073), rough=.93)
    twig = material("Birch twigs", (.19, .136, .08), rough=.9)
    leaves = [material("Birch leaf " + name, color, rough=.74) for name, color in [
        ("shadow", (.041, .104, .024)), ("olive", (.088, .179, .037)),
        ("green", (.113, .248, .055)), ("sunlit", (.232, .348, .075)),
        ("new growth", (.282, .365, .108)),
    ]]
    up = Vector((0, 0, 1))

    def leaf(point, direction, size, verts, faces):
        axis = direction.normalized() * size
        side = axis.cross(up).normalized() * size * .28
        ridge = side.cross(axis).normalized() * size * .085
        mid = point + axis * .44
        i = len(verts)
        verts.extend((point, mid + side, point + axis, mid - side, mid + ridge))
        faces.extend(tuple(i+j for j in face) for face in ((0,1,4),(0,4,3),(1,2,4),(2,3,4)))

    def tapered(name, a, b, start_radius, end_radius, mat, sides=7):
        axis = (b-a).normalized()
        right = axis.cross(Vector((0, 1, 0))).normalized()
        across = axis.cross(right)
        offsets = [right * math.cos(i*math.tau/sides) + across * math.sin(i*math.tau/sides) for i in range(sides)]
        verts = [p + d*r for p,r in ((a,start_radius),(b,end_radius)) for d in offsets]
        obj = mesh(trees, name, verts, [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)], mat)
        for face in obj.data.polygons:
            face.use_smooth = True

    for number, (x,y,h,spread) in enumerate(((-9.72,1.33,4.8,1.27),(-11.96,4.35,5.35,1.54),(-8.94,8.36,4.45,1.14)), 1):
        base = Vector((x,y,-.16))
        def stem(t):
            return base + Vector((.28*t+.09*math.sin(t*4), .14*t*t, h*t))
        radii = (.102,.083,.069,.055,.043,.032,.021,.010,.003)
        for j in range(8):
            tapered("Birch trunk",stem(j/8),stem((j+1)/8),radii[j],radii[j+1],bark,11)
        points, scars = [], []
        for _ in range(110):
            t = randomizer.uniform(.035,.69)
            angle = randomizer.uniform(0,math.tau)
            k = min(7,int(t*8))
            r = 1.025*(radii[k]+(radii[k+1]-radii[k])*(t*8-k))
            w = randomizer.uniform(.07,.22)
            p = stem(t)
            start = len(points)
            for a,dz in ((angle-w,0),(angle,-.006),(angle+w,.001),(angle,.009)):
                points.append(p+Vector((r*math.cos(a),r*math.sin(a),dz)))
            scars.append(tuple(range(start,start+4)))
        mesh(trees,"Broken birch bark markings",points,scars,fleck)
        clusters = [([],[]) for _ in leaves]
        for j in range(19):
            t = .38+j*.030
            angle = j*2.399 + randomizer.uniform(-.31,.31)
            out = Vector((math.cos(angle),math.sin(angle),0))
            side = Vector((-out.y,out.x,0))
            reach = spread*(math.sin(math.pi*(t-.20)/.95)**.68)*randomizer.uniform(.69,1.17)
            a = stem(t)
            b = a + out*reach*.58 + up*randomizer.uniform(.11,.35)
            tip = a + out*reach + side*randomizer.uniform(-.23,.23) + up*randomizer.uniform(.40,.72)
            tapered("Birch scaffold branch",a,b,.035*(1-.68*j/19),.013,twig)
            tapered("Birch branch tip",b,tip,.013,.0028,twig)
            for k in range(6):
                root = a.lerp(b,.64+k*.12) if k<3 else b.lerp(tip,(k-2)*.27)
                drift = (-1 if k%2 else 1)*randomizer.uniform(.22,.54)
                end = root + side*drift + out*randomizer.uniform(.15,.47) + up*randomizer.uniform(-.05,.30)
                tapered("Fine birch twig",root,end,.005,.0012,twig,5)
                for q in range(19):
                    dist = randomizer.uniform(.23,1.18)
                    offset = Vector(tuple(randomizer.uniform(-1,1) for _ in range(3)))
                    pt = root.lerp(end,dist)+offset*randomizer.uniform(.025,.19)
                    axis = out*.37+offset+up*.16
                    verts, faces = randomizer.choice(clusters)
                    leaf(pt,axis,randomizer.uniform(.091,.188),verts,faces)
        for mat,(verts,faces) in zip(leaves,clusters):
            mesh(trees,f"Birch {number} | {mat.name}",verts,faces,mat)

    grasses = [material("Sedge blade "+str(i),col,rough=.91) for i,col in enumerate(((.108,.165,.039),(.215,.266,.075),(.29,.30,.106)))]
    for mat in grasses:
        verts, faces = [], []
        for x,y in ((-8.5,-1.5),(-9,2.85),(-8.27,4.88),(-10,6.15),(-6.45,6.75),(-5.14,6.98)):
            for _ in range(25):
                p=Vector((x+randomizer.uniform(-.40,.40),y+randomizer.uniform(-.31,.31),-.16))
                leaf(p,Vector((randomizer.uniform(-.62,.62),randomizer.uniform(-.6,.6),1)),
                     randomizer.uniform(.16,.60),verts,faces)
        mesh(trees,"Sedge and meadow grass",verts,faces,mat)


plant_shore()

# A latch straddles one rail. A few everyday objects give the window ledge a use.
for y in (-.87,1.77):
    box(room,"Casement latch backplate",(-7.248,y,3.11),(.020,.073,.175),metal,.006)
    tube(room,"Casement latch lever",(-7.230,y,3.14),(-7.212,y+.112,3.13),.017,silver,12)
for z in (.17,1.86):
    box(room,"West wall oak trim",(-7.214,-.98,z),(.024,10.48,.064),ash,.006)
box(room,"Garden wall oak baseboard",(.57,4.174,.17),(15.56,.024,.064),ash,.006)
cyl(room,"Ceramic mug coaster",(-7.17,-.20,2.224),.11,.015,walnut,n=40)
revolve(room,"Stoneware coffee mug",(-7.17,-.20,2.233),
        [(.068,0),(.078,.014),(.079,.162),(.075,.173),(.067,.17),(.068,.022),(0,.022)],glaze)
cord(room,"Mug handle",[(-7.17,-.128,2.366),(-7.17,-.081,2.364),(-7.17,-.065,2.323),(-7.17,-.117,2.283)],.012,glaze)
for name,dz,depth,mat in (("Linen notebook back",0,.017,denim),("Notebook paper",.024,.030,paper),("Linen notebook cover",.046,.016,denim)):
    detail=box(room,name,(-7.19,.32,2.225+dz),(.231,.306,depth),mat,.008)
    detail.rotation_euler.z=.18

# Place the house at the edge of the view, clear of the cyclist and lake.
bird_x,bird_y=-8.44,8.08
box(garden,"Birdhouse cedar post",(bird_x,bird_y,.80),(.104,.104,1.91),walnut,.012)
box(garden,"Birdhouse cedar nest box",(bird_x,bird_y,1.86),(.35,.33,.408),ash,.012)
box(garden,"Birdhouse face",(bird_x,bird_y-.176,1.86),(.325,.024,.38),wood,.008)
cyl(garden,"Birdhouse entry",(bird_x,bird_y-.191,1.914),.062,.009,ink,(0,1,0),28)
for side in (-1,1):
    panel=box(garden,"Birdhouse roof",(bird_x+side*.099,bird_y,2.10),(.234,.46,.037),walnut,.007)
    panel.rotation_euler.y=side*.42
for i,(x,y) in enumerate(((-8.42,-1.51),(-8.65,-1.84),(-8.8,2.72),(-8.47,3.38),(-7.07,6.16),(-6.74,6.20))):
    r=.19+(i%3)*.068
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=(x,y,-.11))
    stone=place(bpy.context.object,"Weathered shore stone",garden,gray)
    stone.scale=(1.42,1,.51)
    stone.rotation_euler.z=i*.78
    for face in stone.data.polygons:
        face.use_smooth=True
