"""Bake stationary lighting once. The browser never projects a camera image on the model."""
from mathutils import Matrix
import numpy as np

def select_only(objects):
    bpy.ops.object.select_all(action="DESELECT")
    for obj in objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]

def collapsed(objects,name):
    select_only(objects)
    bpy.ops.object.convert(target="MESH")
    bpy.ops.object.join()
    ob=bpy.context.view_layer.objects.active
    ob.name=name;ob.data.name=name
    return ob

def texture_mat(name,image):
    mat=material(name,(1,1,1))
    nodes=mat.node_tree.nodes; links=mat.node_tree.links
    tex=nodes.new("ShaderNodeTexImage");tex.image=image
    emission=nodes.new("ShaderNodeEmission");links.new(tex.outputs[0],emission.inputs[0])
    links.new(emission.outputs[0],nodes.get("Material Output").inputs[0])
    return mat

# Hiding a moving carriage's shadow during the bake avoids a second stationary silhouette.
collapsed(list(garden.objects),"garden_grade")
collapsed(rider_static,"trail_bike_and_rider")
for source in (heads,mill,fly):
    for ob in source.objects:ob.visible_shadow=False
scene.render.bake.use_clear=True
scene.render.bake.margin=8
scene.render.bake.target="IMAGE_TEXTURES"
scene.cycles.samples=36
baked={}
# Give the largest shadow receivers uninterrupted texel density and proper wood grain.
for obj in list(room.objects):
    enclosure=obj.name in {"East wall","Roof underside","Timber transom above the glass","Window head beam","West window head","West wall below sill","Garden wall below sill"}
    if not enclosure and obj.name!="Oak floor" and "birch top" not in obj.name and obj.name!="Electronics mat":continue
    size=2048 if obj.name=="Oak floor" else 960
    obmesh=obj.data
    if not obmesh.uv_layers: uv=obmesh.uv_layers.new(name="Surface")
    else:uv=obmesh.uv_layers.active
    xx,yy,zz=np.ptp(np.array([list(v.co) for v in obmesh.vertices]),axis=0)
    for face in obmesh.polygons:
        for index in face.loop_indices:
            v=obmesh.vertices[obmesh.loops[index].vertex_index].co
            if enclosure:
                axis=max(range(3),key=lambda i:abs(face.normal[i]))
                a,b=[i for i in range(3) if i!=axis]
                dims=(xx,yy,zz);tile=axis*2+int(face.normal[axis]>0)
                coord=((tile%3+.022+.956*(v[a]/dims[a]+.5))/3,(tile//3+.022+.956*(v[b]/dims[b]+.5))/2)
            elif face.normal.z>.8: coord=(.01+.98*(v.x/xx+.5),.13+.86*(v.y/yy+.5))
            elif face.normal.z<-.8:coord=(.01+.23*(v.x/xx+.5),.01+.10*(v.y/yy+.5))
            else:
                sl=(face.index-2)%4
                coord=(.27+sl*.18+.174*((v.y/yy if abs(face.normal.x)>.8 else v.x/xx)+.5),.01+.105*(v.z/zz+.5))
            uv.data[index].uv=coord
    mat=obmesh.materials[0].copy();obmesh.materials[0]=mat
    img=bpy.data.images.new("Lit "+obj.name,size,size,alpha=False)
    node=mat.node_tree.nodes.new("ShaderNodeTexImage");node.image=img;mat.node_tree.nodes.active=node
    select_only([obj]);print("Baking surface",obj.name,flush=True)
    bpy.ops.object.bake(type="COMBINED",pass_filter={'DIRECT','INDIRECT','DIFFUSE','GLOSSY','EMIT'})
    dest=ROOT/"scene"/"bakes";dest.mkdir(exist_ok=True)
    img.filepath_raw=str(dest/(obj.name.replace(" ","-")+".jpg"));img.file_format="JPEG";scene.render.image_settings.file_format="JPEG";img.save_render(img.filepath_raw,scene=scene)
    clean=bpy.data.images.load(img.filepath_raw);clean.pack()
    baked[obj.name]=(obj,texture_mat("Baked surface / "+obj.name,clean))

# Leave source materials on until all interreflection has been captured.
batch=[]
for source,name in groups:
    objs=[ob for ob in source.objects if ob.type in {"MESH","CURVE","FONT"} and ob.name!="laptop_display"]
    if not objs:continue
    if source==outer:continue
    for ob in objs:ob.hide_render=False
    obj=collapsed(objs,name)
    if source not in (mill,fly,heads):batch.append(obj)
    else:obj["moving_part"]=True
    if source in (mill,fly,heads):
        rig={mill:millroot,fly:flightroot,heads:head}[source]
        # Joining transformed children can drop their parent inverses across exporter versions.
        bpy.context.view_layer.update()
        mat=obj.matrix_world.copy();obj.parent=rig;obj.matrix_world=mat
# The large surface UVs and materials survived joining. Find them by material identity.
surface_materials={}
for mat in bpy.data.materials:
    if not mat.use_nodes:continue
    node=mat.node_tree.nodes.active
    if node and node.type=="TEX_IMAGE" and node.image and node.image.name.startswith("Lit "):
        k=node.image.name[4:]
        if k in baked:surface_materials[mat]=baked[k][1]
# Store radiance per mesh corner. High-resolution maps retain text, phone, decals and photos.
scene.render.bake.target="VERTEX_COLORS";scene.cycles.samples=20
for obj in batch:
    bm=bmesh.new();bm.from_mesh(obj.data)
    coords=obj.matrix_world.to_3x3()
    long_edges=[e for e in bm.edges if (coords@(e.verts[1].co-e.verts[0].co)).length>.48]
    if long_edges:bmesh.ops.subdivide_edges(bm,edges=long_edges,cuts=3,use_grid_fill=True)
    bm.to_mesh(obj.data);bm.free();obj.data.update()
    colors=obj.data.color_attributes.new(name="WorkshopLight",type="FLOAT_COLOR",domain="CORNER")
    obj.data.color_attributes.active_color=colors
# Bake each mutually exclusive electronics variant in isolation.
bread=bpy.data.objects["variant_breadboard"];board=bpy.data.objects["variant_pcb"]
board.hide_render=True
select_only([o for o in batch if o!=board])
print("Baking station illumination",flush=True)
bpy.ops.object.bake(type="COMBINED",pass_filter={'DIRECT','INDIRECT','DIFFUSE','GLOSSY','EMIT'})
board.hide_render=False;bread.hide_render=True
select_only([board]);bpy.ops.object.bake(type="COMBINED",pass_filter={'DIRECT','INDIRECT','DIFFUSE','GLOSSY','EMIT'})
bread.hide_render=False
vertex_mat=material("Baked workshop light",(1,1,1))
nd=vertex_mat.node_tree.nodes;ln=vertex_mat.node_tree.links
color=nd.new("ShaderNodeVertexColor");color.layer_name="WorkshopLight"
ln.new(color.outputs[0],nd.get("Principled BSDF").inputs["Base Color"])
original_texture={}
for obj in batch:
    source_colours=np.array([list(slot.material.diffuse_color)[:3] if slot.material else [.25,.25,.25] for slot in obj.material_slots],dtype=np.float32)
    for slot in obj.material_slots:
        mat=slot.material
        if mat is None:continue
        if mat in surface_materials:slot.material=surface_materials[mat];continue
        if mat not in original_texture:
            nodes=mat.node_tree.nodes if mat.use_nodes else []
            tx=None if mat.get("bake_to_vertices") else next((n for n in nodes if n.type=="TEX_IMAGE" and n.image),None)
            original_texture[mat]=texture_mat("Artwork / "+mat.name,tx.image) if tx else vertex_mat
        slot.material=original_texture[mat]
    cols=obj.data.color_attributes.get("WorkshopLight")
    if cols:
        raw=np.empty(len(cols.data)*4,dtype=np.float32);cols.data.foreach_get("color",raw);rgba=raw.reshape(-1,4)
        count=len(obj.data.polygons)
        slot_ids=np.empty(count,dtype=np.int32);obj.data.polygons.foreach_get("material_index",slot_ids)
        normal=np.empty(count*3,dtype=np.float32);obj.data.polygons.foreach_get("normal",normal)
        normals=normal.reshape(-1,3) @ np.array(obj.matrix_world.to_3x3().inverted().transposed()).T
        normals/=np.maximum(.00001,np.linalg.norm(normals,axis=1)[:,None])
        lengths=np.empty(count,dtype=np.int32);obj.data.polygons.foreach_get("loop_total",lengths)
        base=np.repeat(source_colours[slot_ids],lengths,axis=0)
        light=.78+.16*normals[:,2]+.52*np.maximum(0,normals@np.array([-.44,-.48,.76]))
        expected=base*np.repeat(light,lengths)[:,None]
        raw_light=np.clip(rgba[:,:3],expected*.58,expected*2.35+.018)
        shaded=.62*raw_light+.38*expected
        rgba[:,:3]=np.minimum(1.,shaded/(.84+shaded*.37))
        cols.data.foreach_set("color",raw)
    # Fold repeated material slots before glTF triangulation.
    indices={};mapping=[];materials=[]
    for mat in list(obj.data.materials):
        if mat not in indices:indices[mat]=len(materials);materials.append(mat)
        mapping.append(indices[mat])
    ix=np.empty(len(obj.data.polygons),dtype=np.int32);obj.data.polygons.foreach_get("material_index",ix)
    obj.data.materials.clear()
    for mat in materials:obj.data.materials.append(mat)
    obj.data.polygons.foreach_set("material_index",np.array(mapping,dtype=np.int32)[ix])
exec(compile((ROOT/"scene"/"surface_photography.py").read_text(), "surface_photography.py", "exec"),globals())
for ob in list(lights.objects):
    if ob.type in ("CAMERA","LIGHT"):bpy.data.objects.remove(ob,do_unlink=True)
# The sky uses emission in Cycles. Give glTF a recognized unlit image too.
lake.data.materials[0]=texture_mat("Lakeshore exterior",im if im.name.startswith("lakeside") else bpy.data.images.get("lakeside.jpg"))
# Cycles uses procedural pigment on rubber and metal. glTF falls back to pure white for these node graphs.
# Only change the export copy, after saving the editable scene and baking the workshop lighting.
for mat in bpy.data.materials:
    if not mat.use_nodes:continue
    bsdf=mat.node_tree.nodes.get("Principled BSDF")
    if not bsdf:continue
    color_input=bsdf.inputs["Base Color"]
    if color_input.is_linked and color_input.links[0].from_node.type in {"VALTORGB","MIX","MIX_RGB"}:
        mat.node_tree.links.remove(color_input.links[0])
        color_input.default_value=mat.diffuse_color
scene.frame_set(1)
bpy.ops.export_scene.gltf(filepath=str(ASSETS/"workshop.glb"),export_format="GLB",export_animations=True,export_apply=True,export_extras=True,export_vertex_color="MATERIAL",export_image_format="AUTO")
print("Web model exported",flush=True)
exec(compile((ROOT/"scene"/"compact_glb.py").read_text(), "compact_glb.py", "exec"),globals())
compact(ASSETS/"workshop.glb")

