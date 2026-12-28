import bpy as b,bmesh,numpy as np,os,math
from mathutils import Vector as V, Matrix
from math import sin,cos,pi,sqrt,exp
B=b.ops
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R15');os.makedirs(root,exist_ok=True)
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R14/Pose14.blend'))
B.object.mode_set(mode='OBJECT')
r=b.data.objects['SmartRigArmature'];S=b.context.scene;cam=S.camera
def xyz(o):
 x=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',x.ravel());return x*1000
for k in ['Shorts and tool belt','Legs and boots']:
 o=b.data.objects[k];p=xyz(o);bm=bmesh.new();bm.from_mesh(o.data);free=set(bm.verts);chunks=[]
 while free:
  ch=[free.pop()]
  for v in ch:
   for e in v.link_edges:
    w=e.other_vert(v)
    if w in free:ch.append(w);free.remove(w)
  q=p[[v.index for v in ch]]
  if len(ch)>80 and q[:,2].max()>820:chunks.append((len(ch),q.min(0).round(),q.max(0).round()))
 print(k)
 for item in sorted(chunks,key=lambda q:-q[0])[:10]:print(*item)

