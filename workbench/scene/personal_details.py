"""Lakeshore planting, the framed first aid certificate and laptop details."""
from mathutils import Matrix
certificate = collection("First aid and CPR")
certificate_center = (8.32,2.68,3.79)
def framed_certificate():
    x,y,z=certificate_center
    width,height=1.68,1.00
    frame=material("Certificate frame | walnut",(.13,.072,.042),rough=.36)
    mount=material("Certificate frame | linen mat",(.78,.74,.64),rough=.82)
    box(certificate,"First aid certificate backing",(x,y,z),(.054,width,height),mount,.008)
    for edge_sign in (-1,1):
        box(certificate,"Certificate frame rail",(x-.037,y,z+height*.5*edge_sign),(.082,width+.105,.057),frame,.007)
        box(certificate,"Certificate frame stile",(x-.037,y+width*.50*edge_sign,z),(.082,.057,height),frame,.007)
    cert=image_panel(certificate,"Canadian Red Cross certificate",ASSETS/"cpr-redacted.png",(0,0,0),1.47,.797)
    cert.location=(x-.037,y,z)
    cert.rotation_euler.z=-math.pi/2
framed_certificate()
empty(nav,"hotspot_cpr",(8.24,2.68,3.79))

alloy=material("Laptop | polished aluminum",(.56,.58,.57),.78,.23)
dark_key=material("Laptop | keyboard well",(.033,.040,.049),rough=.63)
speaker=material("Laptop | perforated speaker grille",(.052,.059,.067),.26,.42)
indicator=material("Laptop | status LED",(.13,.58,.32),rough=.20,glow=.65)
for obj in [o for o in laptop.objects if o.name.startswith("Speaker perforation")]:
    bpy.data.objects.remove(obj,do_unlink=True)
box(laptop,"Inset keyboard surround",(1.951,2.530,2.210),(1.040,.38,.009),dark_key,.018)
box(laptop,"Glass trackpad surround",(1.96,2.213,2.213),(.419,.231,.009),alloy,.019)
box(laptop,"Space bar",(1.96,2.332,2.222),(.365,.042,.014),navy,.005)
for x in (1.387,2.539):
    box(laptop,"Speaker grille",(x,2.575,2.212),(.047,.390,.008),speaker,.008)
    for i in range(20):
        for j in (-1,0,1):
            cyl(laptop,"Laser drilled speaker opening",(x+j*.012,2.404+i*.018,2.217),.0028,.001,black,n=8)
for y,width in [(2.485,.075),(2.63,.089),(2.747,.056)]:
    box(laptop,"I/O port recess",(1.333,y,2.170),(.008,width,.027),black,.004)
    box(laptop,"I/O port contact",(1.328,y,2.166),(.003,width*.64,.004),alloy,.001)
box(laptop,"Front lid relief",(1.96,2.073,2.182),(.244,.012,.022),speaker,.005)
box(laptop,"Charging indicator",(1.494,2.069,2.168),(.035,.007,.007),indicator,.003)
bezel=Matrix.Translation(Vector((1.96,2.799,2.62))) @ Matrix.Rotation(-.20,4,'X')
for label_text,position,radius,depth,mat in [
    ("Webcam lens",(0,-.004,.351),.015,.009,black),
    ("Webcam glass",(0,-.011,.351),.008,.005,alloy),
    ("Camera indicator",(.034,-.006,.351),.004,.005,indicator)]:
    pos=bezel@Vector(position)
    cyl(laptop,label_text,pos,radius,depth,mat,bezel.to_3x3()@Vector((0,1,0)),20)
