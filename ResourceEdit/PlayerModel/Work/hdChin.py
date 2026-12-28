import bpy as b,os,math,numpy as np
from mathutils import Vector,Quaternion
root=os.path.abspath('ResourceEdit/PlayerModel/HD')
B=b.ops;B.wm.open_mainfile(filepath=root+'/RigHD.blend')
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');q=next(o for o in s.objects if o.type=='MESH');m=q.data
def log(*args):print(*args,flush=True)
from collections import Counter
for z in [1.49,1.51,1.53,1.55,1.57,1.59,1.61]:
 a=[v for v in m.vertices if abs(v.co.x)<.057 and v.co.y<-.1 and abs(v.co.z-z)<.008]
 if a:print(z,len(a),min(v.co.y for v in a),Counter(q.vertex_groups[g.group].name for v in a for g in v.groups if g.weight>.05))
print('actions',len(b.data.actions))
