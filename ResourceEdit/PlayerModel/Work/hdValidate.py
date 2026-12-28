import bpy as b,os,math,numpy as np
from mathutils import Vector,Quaternion
root=os.path.abspath('ResourceEdit/PlayerModel/HD')
B=b.ops;B.wm.open_mainfile(filepath=root+'/PlayerHD.blend')
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');q=next(o for o in s.objects if o.type=='MESH');m=q.data
def log(*args):print(*args,flush=True)
import csv
keys=['Ponytail','Ribbon','LeftStrap','RightStrap']
assert all(os.path.isfile(b.path.abspath(n.image.filepath)) for mat in m.materials for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
print(len(m.loop_triangles),len(m.vertices),len(r.data.bones))
assert all(v.groups for v in m.vertices)
for k in keys:
 j=q.vertex_groups[k].index;print(k,sum(any(g.group==j and g.weight>.2 for g in v.groups) for v in m.vertices))
with open(root+'/MotionCheck.csv','w',newline='') as file:
 w=csv.writer(file);w.writerow(['Action','Start','End','MaxSpanMeters']+keys)
 for a in b.data.actions:
  r.animation_data.action=a;r.animation_data.action_slot=a.slots[0]
  span=0;rot=[]
  for f in np.linspace(*a.frame_range,5):
   s.frame_set(int(f))
   obj=q.evaluated_get(b.context.evaluated_depsgraph_get())
   ar=np.empty(len(obj.data.vertices)*3,dtype='f');obj.data.vertices.foreach_get('co',ar)
   assert np.isfinite(ar).all()
   span=max(span,float(np.ptp(ar.reshape(-1,3),axis=0).max()))
   rot.append([tuple(r.pose.bones[k].rotation_quaternion) for k in keys])
  w.writerow([a.name,*a.frame_range,round(span,3),*np.ptp(rot,axis=0).max(axis=1).round(4)])
  log(a.name,round(span,3))
