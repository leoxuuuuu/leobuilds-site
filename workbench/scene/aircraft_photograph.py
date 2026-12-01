"""Studio photograph of the same miniature displayed on the workshop shelf."""
def photograph_aircraft():
    studio=bpy.data.scenes.new("737 product photograph")
    bpy.context.window.scene=studio
    studio.collection.children.link(air)
    setting=bpy.data.collections.new("737 photography | cyc and softboxes");studio.collection.children.link(setting)
    floor_mat=material("Studio stone",(.295,.329,.313),rough=.79)
    box(setting,"Studio sweep",(5,3,4.11),(200,200,.12),floor_mat,.01)
    # Lift the stand onto the sweep. The miniature and stand remain in their native coordinates.
    deck=box(setting,"Slate plinth",(5.1,3.18,4.182),(.84,.59,.021),gray,.02)
    for name,eye,power,size,color,target in [
        ("Port softbox",(2.8,.25,7.7),245,3.7,(.91,.95,1),ac),
        ("Tail rim",(6.9,4.8,7.2),300,2.7,(1,.92,.77),ac),
        ("Nose bounce",(2.1,4.5,5.9),78,2.4,(.90,.96,1),ac)]:
        ld=bpy.data.lights.new(name,"AREA");ld.energy=power;ld.shape='DISK';ld.size=size;ld.color=color
        ob=bpy.data.objects.new(name,ld);setting.objects.link(ob);ob.location=eye
        ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
    studio.world=bpy.data.worlds.new("Studio ambient");studio.world.use_nodes=True
    studio.world.node_tree.nodes.get("Background").inputs[0].default_value=(.68,.72,.76,1)
    studio.world.node_tree.nodes.get("Background").inputs[1].default_value=.44
    studio_camera=bpy.data.objects.new("737 studio camera",camera.data.copy())
    setting.objects.link(studio_camera);studio.camera=studio_camera
    studio.render.engine="CYCLES";studio.cycles.device=scene.cycles.device
    studio.cycles.samples=144;studio.cycles.use_denoising=True
    studio.view_settings.view_transform="AgX";studio.view_settings.look="AgX - Medium High Contrast"
    studio.render.resolution_x=3000;studio.render.resolution_y=1800
    studio.render.resolution_percentage=45 if "--draft" in sys.argv else 100
    studio.render.image_settings.file_format="JPEG";studio.render.image_settings.quality=96
    aim(studio_camera,(2.75,-1.28,6.10),(5.03,3.13,4.60),59)
    studio.render.filepath=str((ROOT.parent/"work"/"aircraft-draft.jpg") if "--draft" in sys.argv else (ASSETS/"737-Livery.jpg"))
    if "--studio-save-only" not in sys.argv and "--no-render" not in sys.argv:
        bpy.ops.render.render(write_still=True)
    bpy.context.window.scene=scene
    studio.render.resolution_percentage=100
    studio.render.filepath="//../public/assets/737-Livery.jpg"
    scene.render.filepath="//../public/assets/workshop.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/"scene"/"Workshop.blend"))
    bpy.data.scenes.remove(studio)
    for obj in list(setting.objects):
        bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.collections.remove(setting)
photograph_aircraft()
