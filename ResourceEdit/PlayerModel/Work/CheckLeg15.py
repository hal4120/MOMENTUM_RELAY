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
def action(k,t):
 a=b.data.actions[k];r.animation_data_create();r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];S.frame_start=int(a.frame_range.x);S.frame_end=int(a.frame_range.y);S.frame_set(t)

for k,t in [('Idle',1),('Run',10),('Run',1),('JumpLoop',5),('KomaWake',171)]:
 action(k,t)
 for s in ['Left','Right']:
  a=r.pose.bones[s+'UpLeg'];m=r.pose.bones['Hips'].matrix
  print(k,s,np.round(a.matrix_basis.to_euler('XYZ')[:],2),np.round((m.inverted()@a.tail)[:],2))
