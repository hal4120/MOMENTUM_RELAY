import bpy as b,os,math,numpy as np
from mathutils import Vector,Quaternion
root=os.path.abspath('ResourceEdit/PlayerModel/HD')
B=b.ops;B.wm.open_mainfile(filepath=root+'/RigHD.blend')
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');q=next(o for o in s.objects if o.type=='MESH');m=q.data
def log(*args):print(*args,flush=True)
log(q.matrix_world,[i.filepath for i in b.data.images][:16],m.has_custom_normals)
log([g.name for g in q.vertex_groups][:10])
log('missing',sum(not v.groups for v in m.vertices))
for a in b.data.actions:
 fs=a.layers[0].strips[0].channelbags[0].fcurves
 log(a.name,a.frame_range[:],*[round(max([max(p.co.y for p in f.keyframe_points)-min(p.co.y for p in f.keyframe_points) for f in fs if k in f.data_path]+[0]),3) for k in ['Ponytail','Ribbon','LeftStrap','RightStrap']])
log([(g.name,g.index) for g in q.vertex_groups if 'Strap' in g.name])
log([(l.from_node.name,l.to_socket.name,l.from_node.image.filepath) for l in m.materials[0].node_tree.links if l.from_node.type=='TEX_IMAGE'])
