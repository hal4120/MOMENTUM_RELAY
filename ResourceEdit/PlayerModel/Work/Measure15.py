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

for p in r.pose.bones:
 if 'LeftHand' in p.name:print(p.name,*(np.round(np.array(r.matrix_world@v)*1000,1) for v in (p.head,p.tail)))
for o in b.data.collections['09 | Body'].objects:
 if o.type!='MESH':continue
 p=xyz(o);x,y,z=p.T;print(o.name,len(x),p.min(0).round(),p.max(0).round())
 if o.name.startswith('Glove'):
  for a in range(550,861,15):
   q=p[abs(x-a)<7.5];print(a,q.min(0).round(),q.max(0).round())
 if o.name.startswith('Shorts'):
  for h in range(920,1146,20):
   pts=p[abs(z-h)<10]
   print(h,' '.join(str(int(q[:,1].min()))+'~'+str(int(q[:,1].max())) if len(q) else '-' for q in [pts[(abs(pts[:,0]-xx)<20)] for xx in range(-280,281,40)]))
print([m.name for m in b.data.materials])
