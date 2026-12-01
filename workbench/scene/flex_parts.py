# The extraction hose and filament feed are exported as their own meshes.
# The browser bends each one so its free end follows the moving carriage.
hoseflex=collection("CNC extraction hose, bends with the carriage")
feedflex=collection("Printer filament feed, bends with the head")
for src,dst,prefixes in ((cnc,hoseflex,("Extraction duct","Corrugated duct ribs")),(printer,feedflex,("Filament feed",))):
    for ob in list(src.objects):
        if ob.name.startswith(prefixes):
            src.objects.unlink(ob);dst.objects.link(ob)
assert hoseflex.objects and feedflex.objects, "Flexible parts were not found"
# Positions the browser uses for the aircraft's lights and engine trails, relative to the flyby root.
bpy.context.view_layer.update()
inverse=flightroot.matrix_world.inverted()
def corners(ob):return [inverse@(ob.matrix_world@Vector(c)) for c in ob.bound_box]
def middle(ob):
    pts=corners(ob);return sum(pts,Vector())/len(pts)
flight_points={"exhaust":[],"wingtip":[],"tail":None,"belly":None}
for ob in fly.objects:
    if ob.type not in {"MESH","CURVE"}:continue
    if ob.name.startswith("Core exhaust and plug"):
        c=middle(ob);tip=max(corners(ob),key=lambda p:p.x)
        flight_points["exhaust"].append([tip.x,c.y,c.z])
    elif ob.name.startswith("Wingtip navigation lens"):
        c=middle(ob);flight_points["wingtip"].append([c.x,c.y,c.z])
    elif ob.name.startswith("Vertical stabilizer"):
        top=max(corners(ob),key=lambda p:p.z);flight_points["tail"]=[top.x,top.y,top.z]
everything=[p for ob in fly.objects if ob.type=="MESH" for p in corners(ob)]
low=min(p.z for p in everything);flight_points["belly"]=[0,0,low]
assert len(flight_points["exhaust"])==2 and len(flight_points["wingtip"])==2 and flight_points["tail"], flight_points
flightroot["flight_points"]=json.dumps(flight_points)
print("Flight points",flight_points,flush=True)
