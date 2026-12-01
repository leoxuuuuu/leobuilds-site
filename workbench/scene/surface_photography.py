"""Transfer Cycles photographs to fixed mesh UVs, with visibility checked offline.

Every chosen face keeps the same image as the camera moves. Rays through corners
and the face interior reject images in which another object obscures the surface.
Shadow-receiver maps, screen artwork and the moving parts stay independent.
"""
from mathutils.bvhtree import BVHTree
def occluders(variant):
    verts=[];faces=[]
    for obj in bpy.context.scene.objects:
        if obj.type!="MESH" or obj.name in {"landscape","outside_aircraft",variant}:continue
        m=obj.data;mat=obj.matrix_world.copy();offset=len(verts)
        verts.extend(mat@v.co for v in m.vertices)
        faces.extend(tuple(offset+i for i in p.vertices) for p in m.polygons)
    return BVHTree.FromPolygons(verts,faces,all_triangles=False)
deps=bpy.context.evaluated_depsgraph_get()
standard=occluders("variant_pcb")
alternate=occluders("variant_breadboard")
shots_by_key={}
for key,pose in shots.items():
    if key=="overview":continue
    eye,aim_at,lens=pose
    eye=Vector(eye);forward=(Vector(aim_at)-eye).normalized()
    right=forward.cross(Vector((0,0,1))).normalized();up=right.cross(forward)
    width=18/lens;height=width/data[key]["aspect"]
    image=bpy.data.images.load(str(ASSETS/("view-"+key+".jpg")),check_existing=True)
    shots_by_key[key]=(eye,forward,right,up,width,height,texture_mat("Studio photograph / "+key,image))
def transfer(obj,keys):
    model=obj.data;world=obj.matrix_world;uv=model.uv_layers.active
    if not uv:uv=model.uv_layers.new(name="Surface")
    coords=[world@v.co for v in model.vertices]
    pending={p.index for p in model.polygons if model.materials[p.material_index]==vertex_mat}
    initial=len(pending)
    for key in keys:
        if not pending:break
        tree=alternate if key=="pcb" else standard
        eye,fwd,right,up,w,h,film=shots_by_key[key]
        new_index=len(model.materials);model.materials.append(film)
        values=[];visibility={}
        for pos in coords:
            v=pos-eye;d=v.dot(fwd)
            values.append((.5+.5*v.dot(right)/(d*w),.5+.5*v.dot(up)/(d*h)) if d>.11 else (-1.,-1.))
        def in_view(idx):
            x,y=values[idx];return .001<x<.999 and .001<y<.999
        def visible(p):
            delta=p-eye;dist=delta.length
            if dist<.01:return False
            loc,_,_,hit=tree.ray_cast(eye,delta/dist,dist+.006)
            return loc is not None and abs(hit-dist)<max(.0025,dist*.00015)
        def vertex_visible(idx):
            if idx not in visibility:visibility[idx]=visible(coords[idx])
            return visibility[idx]
        for index in tuple(pending):
            face=model.polygons[index];vi=face.vertices
            if any(not in_view(i) for i in vi):continue
            ctr=world@face.center
            if not visible(ctr):continue
            # Long planar faces get extra interior samples. Thin trim keeps its original lighting if partially hidden.
            if any(not vertex_visible(i) for i in vi):continue
            if len(vi)<=12 and (coords[vi[0]]-ctr).length>.082:
                if any(not visible(ctr.lerp(coords[i],.57)) for i in vi):continue
                if any(not visible(coords[i].lerp(coords[vi[(j+1)%len(vi)]],.50)) for j,i in enumerate(vi)):continue
            face.material_index=new_index
            for loop,i in zip(face.loop_indices,vi):uv.data[loop].uv=values[i]
            pending.remove(index)
    print("Surface images",obj.name,initial-len(pending),"of",initial,flush=True)
local_views={"station_cpr":["cpr"],"station_ftc":["ftc"],"station_stem":["stem"],"variant_breadboard":["analyzer"],"variant_pcb":["pcb"],
             "station_profile":["profile"],"station_livery":["livery"],"station_marker":["marker"],
             "station_uwasic":["uwasic"],"station_motiontrack":["motiontrack"],"station_printer":["printer"],"station_bike":["bike"]}
for obj in batch:
    if obj.name=="seasonal_trees":
        continue
    keys=local_views.get(obj.name,[])+["wide","left","right"]
    if obj.name=="architecture":keys+=["stem","ftc","analyzer","motiontrack","marker","printer","livery","profile","bike"]
    transfer(obj,keys)

