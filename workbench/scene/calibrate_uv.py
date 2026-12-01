"""Project an exported face into its fixed Blender source photograph."""
import numpy as np
def world_matrix(node):
    if "matrix" in node:return np.array(node["matrix"]).reshape(4,4).T
    x,y,z,w=node.get("rotation",[0,0,0,1]);sc=np.diag(node.get("scale",[1,1,1]))
    rot=np.array([[1-2*y*y-2*z*z,2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*x*x-2*z*z,2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*x*x-2*y*y]])
    mat=np.eye(4);mat[:3,:3]=rot@sc;mat[:3,3]=node.get("translation",[0,0,0]);return mat
def source_uv(vertices,node,pose):
    transform=world_matrix(node)
    delta=vertices @ transform[:3,:3].T + transform[:3,3]-np.array(pose["eye"])
    front=np.array(pose["target"])-pose["eye"];front/=np.linalg.norm(front)
    right=np.cross(front,[0.,1.,0.]);right/=np.linalg.norm(right)
    up=np.cross(right,front);denom=(delta@front)*(36/pose["lens"])
    return np.column_stack((.5+(delta@right)/denom,.5-(delta@up)*pose["aspect"]/denom)).astype("<f4")

