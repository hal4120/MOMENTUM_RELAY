import bpy as b,bmesh,numpy as np,os,math
from mathutils import Vector as V, Matrix
from math import sin,cos,pi,sqrt,exp
B=b.ops
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R14');os.makedirs(root,exist_ok=True)
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R13/Pose13.blend'))
B.object.mode_set(mode='OBJECT')
r=b.data.objects['SmartRigArmature'];S=b.context.scene;cam=S.camera
def xyz(o):
 x=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',x.ravel());return x*1000
for name in ['Jacket and arms','Pack and harness','Cravat','Shorts and tool belt']:
 o=b.data.objects[name];p=xyz(o);print(name,o.matrix_world.translation[:])
 x,y,z=p.T
 for h in range(1080,1600,40):
  pts=p[(abs(z-h)<7)&(abs(x)<210)]
  if len(pts):print(h,' '.join(str(int(q[:,1].min()))+'~'+str(int(q[:,1].max())) if len(q) else '-' for q in [pts[(abs(pts[:,0]-xx)<18)] for xx in range(0,211,35)]))
 if name.startswith('Jacket'):
  for w in range(280,440,20):
   pts=p[abs(x-w)<5];print('arm',w,pts.min(0).round(),pts.max(0).round())
print([m.name for m in b.data.materials][:50])
