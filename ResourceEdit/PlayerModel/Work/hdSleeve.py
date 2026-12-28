import bpy as b,os,math,numpy as np
from mathutils import Vector,Quaternion
root=os.path.abspath('ResourceEdit/PlayerModel/HD')
B=b.ops;B.wm.open_mainfile(filepath=root+'/RigHD.blend')
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');q=next(o for o in s.objects if o.type=='MESH');m=q.data
def log(*args):print(*args,flush=True)
a=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',a);v=a.reshape(-1,3)
for x in np.arange(.24,.395,.01):
 t=v[np.abs(v[:,0]-x)<.002];t=t[t[:,2]>1.23]
 if len(t):print(round(float(x),3),t.min(0).round(3),t.max(0).round(3))
for x in [.55,.56,.57,.58,.59,.605]:
 t=v[np.abs(v[:,0]-x)<.002]
 if len(t):print(x,t.min(0).round(3),t.max(0).round(3))
print([(a.name,a.frame_range[:]) for a in b.data.actions])
