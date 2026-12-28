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
for o in b.data.collections['09 | Body'].objects:
 if o.type!='MESH':continue
 p=xyz(o);x,y,z=p.T;mask=(abs(x)<150)&(z>1160)&(z<1420)&(y<-170)
 print(o.name, mask.sum(),p.min(0).round(),p.max(0).round())
print('glove Part',[(k.name,k.type) for k in b.data.objects['Gloves and fingers'].modifiers])

