"""Photographic plates and matching camera data for the real-time scene."""
def aim(cam,eye,point,lens):
    cam.location=eye
    cam.rotation_euler=(Vector(point)-cam.location).to_track_quat("-Z","Y").to_euler()
    cam.data.lens=lens
    bpy.context.view_layer.update()

def camera_record(eye,target,lens):
    web=lambda p:[p[0],p[2],-p[1]]
    return dict(eye=web(eye),target=web(target),lens=lens,aspect=scene.render.resolution_x/scene.render.resolution_y)

light("North windows",(-6.99,-.95,4.7),(1.5,1.25,1.5),740,4.5,(.77,.89,1))
light("South window fill",(1,-5.8,5.3),(-1.8,1.0,2.2),470,6,(.90,.94,1))
light("Rim on shelf",(6.85,1.43,4.9),(4.34,2.7,2.45),100,2,(1,.86,.66))
sun_data=bpy.data.lights.new("Late morning through the west sash","SUN")
sun_data.energy=1.45
sun_data.color=(1,.86,.67)
sun_data.angle=math.radians(5.2)
sun=place(bpy.data.objects.new("Late morning sun",sun_data),"Late morning sun",lights)
sun.rotation_euler=Vector((.85,.43,-.51)).to_track_quat("-Z","Y").to_euler()
scene.world=bpy.data.worlds.new("Daylight")
scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(.67,.78,.95,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=.56
camera_data=bpy.data.cameras.new("Workshop photography")
camera=place(bpy.data.objects.new("Workshop photography",camera_data),"Workshop photography",lights)
camera_data.sensor_fit="HORIZONTAL"
camera_data.sensor_width=36
camera_data.clip_end=120
scene.camera=camera
scene.render.engine="CYCLES"
scene.cycles.samples=56
scene.cycles.use_denoising=True
scene.cycles.max_bounces=7
scene.cycles.transparent_max_bounces=4
try:
    prefs=bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX","CUDA","HIP","METAL","ONEAPI"):
        try:
            prefs.compute_device_type=backend
            prefs.refresh_devices()
            gpus=[d for d in prefs.devices if d.type==backend]
            if gpus:
                for d in prefs.devices: d.use=d.type==backend
                scene.cycles.device="GPU"
                print("Cycles device:",[(d.name,d.type) for d in gpus],flush=True)
                break
        except (TypeError,RuntimeError):
            continue
except (KeyError,AttributeError):
    pass
scene.render.fps=24
scene.frame_end=1801
scene.frame_set(1)
scene.view_settings.view_transform="AgX"
scene.view_settings.look="AgX - Medium High Contrast"
scene.render.image_settings.file_format="PNG"
scene.render.resolution_x=2160
scene.render.resolution_y=1215
scene.render.resolution_percentage=100
overview=((2.16,-14.12,5.35),(.02,1.13,2.51),31.4)
aim(camera,*overview)
layout={}
for o in nav.objects:
    coords=world_to_camera_view(scene,camera,o.location)
    layout[o.name.removeprefix("hotspot_")]=[round(coords.x*100,4),round((1-coords.y)*100,4)]
(ASSETS/"hotspots.json").write_text(json.dumps(layout),encoding="utf-8")
scene.render.filepath=str(ASSETS/"workshop.png")
bpy.context.preferences.filepaths.save_version=0
shots={
 "overview":overview,
 "wide":overview,
 "left":((-0.18,-12.53,5.45),(.35,1.06,2.34),30.5),
 "right":((4.22,-12.10,4.84),(.35,1.06,2.34),30.5),
 "stem":((-6.61,-2.61,4.35),(-4.63,-.43,2.012),51),
 "ftc":((-3.53,-4.94,1.69),(-5.24,-2.04,.58),52),
 "marker":((-2.86,-1.27,2.86),(-2.03,.54,2.09),58),
 "analyzer":((-.10,-3.40,3.93),(-.96,-.71,1.89),58),
 "pcb":((-.10,-3.40,3.93),(-.96,-.71,1.89),58),
 "motiontrack":((2.49,-2.85,3.68),(1.24,-.32,1.94),51),
 "printer":((3.72,-1.48,3.55),(5.08,3.08,2.94),58),
 "bike":((6.45,-6.66,2.80),(5.11,-1.07,1.08),47),
 "trail":((-2.55,4.78,3.05),(-2.10,17,1.02),65),
 "uwasic":((-.28,.33,3.70),(.04,3.53,3.14),35),
 "livery":((2.71,-.72,6.18),(5.07,3.16,4.63),50),
 "profile":((2.27,.13,3.51),(1.96,2.65,2.49),52),
 "cpr":((6.99,2.51,3.92),(8.28,2.68,3.79),20.5)
}
source=ROOT/"scene"/"aircraft_photograph.py"
exec(compile(source.read_text(encoding="utf-8"),str(source),"exec"),globals())
aim(camera,*overview)
if "--draft" in sys.argv:
    scene.render.resolution_percentage=48
    scene.cycles.samples=10
    scene.render.filepath=str(ROOT.parent/"work"/"overview-draft.png")
    bpy.ops.render.render(write_still=True)
    sys.exit()
data={}
only_station=next((arg.split("=",1)[1] for arg in sys.argv if arg.startswith("--render-station=")),None)
if only_station is not None and only_station not in shots:
    raise ValueError("Unknown camera station: "+only_station)
for key,shot in shots.items():
    if key=="overview":
        w,h=2160,1215
    elif key in ("wide","left","right"):
        w,h=(2160,1620) if key=="wide" else (1560,1170)
    else:
        w,h=1320,1090
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    aim(camera,*shot)
    data[key]=camera_record(*shot)
    if "--no-render" in sys.argv or (only_station is not None and key!=only_station): continue
    for o in pcb.objects: o.hide_render=key!="pcb"
    for o in analyzer.objects: o.hide_render=key=="pcb"
    scene.cycles.samples=56 if key=="overview" else 32
    scene.render.image_settings.file_format="PNG" if key=="overview" else "JPEG"
    scene.render.image_settings.quality=91
    scene.render.filepath=str(ASSETS/("workshop.png" if key=="overview" else "view-"+key+".jpg"))
    print("Rendering",key,flush=True)
    bpy.ops.render.render(write_still=True)
(ASSETS/"cameras.json").write_text(json.dumps(data),encoding="utf-8")
aim(camera,*overview)
