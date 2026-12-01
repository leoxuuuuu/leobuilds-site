"""Keep only shader inputs used by each material and weld matching exported vertices."""
import json, struct
from pathlib import Path
import numpy as np

def compact(path):
    raw=path.read_bytes();n=struct.unpack_from("<I",raw,12)[0]
    doc=json.loads(raw[20:20+n]);binary=memoryview(raw)[28+n:]
    old_views=doc["bufferViews"];old_access=doc["accessors"]
    access=[];views=[];output=bytearray();dtype={5121:"u1",5123:"<u2",5125:"<u4",5126:"<f4"}
    widths={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4}
    def data_for(a):
        v=old_views[a["bufferView"]];dim=widths[a["type"]]
        start=v.get("byteOffset",0)+a.get("byteOffset",0)
        ty=np.dtype(dtype[a["componentType"]])
        return np.ndarray((a["count"],dim),dtype=ty,buffer=binary,offset=start,strides=(v.get("byteStride",ty.itemsize*dim),ty.itemsize))
    def write_view(data,target=None):
        output.extend(b"\0"*((-len(output))%4));view=dict(buffer=0,byteOffset=len(output),byteLength=len(data))
        if target:view["target"]=target
        views.append(view);output.extend(data);return len(views)-1
    def create(a,array,target):
        a={k:v for k,v in a.items() if k not in ("byteOffset","bufferView")};a["count"]=len(array)
        a["bufferView"]=write_view(np.ascontiguousarray(array).tobytes(),target);access.append(a)
        return len(access)-1
    for mat in doc["materials"]:
        if mat["name"].startswith(("Studio photograph","Baked surface","Artwork /","Lakeshore exterior")):
            tx=mat.get("emissiveTexture") or mat["pbrMetallicRoughness"].get("baseColorTexture")
            mat["pbrMetallicRoughness"]={"baseColorTexture":tx}
            mat.pop("emissiveTexture",None);mat.pop("emissiveFactor",None)
            mat.setdefault("extensions",{})["KHR_materials_unlit"]={}
        if mat["name"]=="Baked workshop light":mat.setdefault("extensions",{})["KHR_materials_unlit"]={}
    if "KHR_materials_unlit" not in doc.setdefault("extensionsUsed",[]):doc["extensionsUsed"].append("KHR_materials_unlit")
    helper=Path(__file__).resolve().parent/"calibrate_uv.py"
    env={};exec(compile(helper.read_text(),str(helper),"exec"),env)
    poses=json.loads(path.with_name("cameras.json").read_text())
    nodes={q.get("mesh"):q for q in doc["nodes"] if "mesh" in q}
    for mi,m in enumerate(doc["meshes"]):
        for pr in m["primitives"]:
            mat=doc["materials"][pr["material"]];attrs=pr["attributes"]
            keys=["POSITION"]
            if mat["name"]=="Baked workshop light":keys.append("COLOR_0")
            elif "baseColorTexture" in mat.get("pbrMetallicRoughness",{}):keys.append("TEXCOORD_0")
            else:keys.append("NORMAL")
            if any(label in mat["name"] for label in ("School livery","School gold fin")) and "NORMAL" in attrs and "NORMAL" not in keys:
                keys.append("NORMAL")
            if nodes[mi]["name"]=="seasonal_trees" and "NORMAL" in attrs and "NORMAL" not in keys:
                keys.append("NORMAL")
            arrays=[];metas=[]
            for k in keys:
                a=dict(old_access[attrs[k]]);arr=data_for(a)
                if k=="TEXCOORD_0" and mat["name"].startswith("Studio photograph / "):
                    pose=poses[mat["name"].split(" / ")[1]]
                    arr=env["source_uv"](data_for(old_access[attrs["POSITION"]]),nodes[mi],pose)
                    a.update(componentType=5126);a.pop("normalized",None)
                if k=="COLOR_0" and a["componentType"]==5126:
                    rgb=np.round(np.clip(arr[:,:3],0,1)*255).astype("u1")
                    arr=np.column_stack((rgb,np.full(len(rgb),255,dtype="u1")));a.update(componentType=5121,type="VEC4",normalized=True)
                if k=="TEXCOORD_0" and a["componentType"]==5126 and arr.min()>=0 and arr.max()<=1:
                    arr=np.round(arr*65535).astype("<u2");a.update(componentType=5123,normalized=True)
                arrays.append(np.ascontiguousarray(arr));metas.append(a)
            packed=np.ascontiguousarray(np.column_stack([a.view(np.uint8).reshape(len(a),-1) for a in arrays]))
            rows=packed.view(np.dtype((np.void,packed.shape[1]))).ravel()
            _,first,inv=np.unique(rows,return_index=True,return_inverse=True)
            pr["attributes"]={k:create(a,arr[first],34962) for k,a,arr in zip(keys,metas,arrays)}
            old=old_access[pr['indices']];idx=inv[data_for(old).ravel()]
            typ=5123 if len(first)<=65535 else 5125
            pr['indices']=create(dict(componentType=typ,type="SCALAR"),idx.astype(dtype[typ]),34963)
    anim_map={}
    for anim in doc.get("animations",[]):
        for sampler in anim["samplers"]:
            for k in ["input","output"]:
                i=sampler[k]
                if i not in anim_map:anim_map[i]=create(old_access[i],data_for(old_access[i]),None)
                sampler[k]=anim_map[i]
    for image in doc.get("images",[]):
        v=old_views[image["bufferView"]];offset=v.get("byteOffset",0)
        image["bufferView"]=write_view(binary[offset:offset+v["byteLength"]])
    doc.update(accessors=access,bufferViews=views,buffers=[dict(byteLength=len(output))])
    out_json=json.dumps(doc,separators=(",",":")).encode();out_json+=b" "*((-len(out_json))%4);output+=b"\0"*((-len(output))%4)
    head=struct.pack("<4sIII4s",b"glTF",2,28+len(out_json)+len(output),len(out_json),b"JSON")
    path.write_bytes(head+out_json+struct.pack("<I4s",len(output),b"BIN\0")+output)
    print("Compact GLB",len(raw),path.stat().st_size,flush=True)
if __name__=="__main__" and "bpy" not in globals():
    import sys
    compact(Path(sys.argv[1]))
