"""GrocerRigged.blend から歩行と荷車の確認動作を骨だけで書き出す。"""
import bpy as b, os
d=os.path.dirname(os.path.abspath(__file__))
b.ops.wm.open_mainfile(filepath=d+'/GrocerRigged.blend')
s=b.context.scene
s.frame_set(1)
body=b.data.objects['Mesh_0']
from math import sin,cos,pi,acos,atan2
from mathutils import Matrix,Vector
from pathlib import Path
import numpy as np
r=body.parent
bones=r.pose.bones
rest={p.name:p.matrix_basis.copy() for p in bones}
r.animation_data_clear()
s.frame_end=33
# 一歩はモデル座標で0.48。接地中の足首は移動量と同じだけ後ろに送る。
def rotate(p,axis,t):
 p.rotation_quaternion=p.rotation_quaternion @ __import__('mathutils').Quaternion(p.matrix.to_3x3().inverted() @ Vector(axis),t)
 b.context.view_layer.update()
def shift(p,v):
 p.location+=p.bone.matrix_local.to_3x3().inverted() @ Vector(v)
 b.context.view_layer.update()
for f in range(1,34):
 s.frame_set(f)
 for p in bones:p.matrix_basis=rest[p.name]
 b.context.view_layer.update()
 t=(f-1)%32/32
 phase=2*pi*t
 shift(bones['Root'],(.029*sin(phase),0,-.034-.016*cos(phase*2)))
 rotate(bones['Chest'],(0,0,1),.075*cos(phase))
 rotate(bones['Head'],(0,0,1),-.064*cos(phase))
 for side,i in [('.L',1),('.R',-1)]:
  u=(t+(0 if i==1 else .5))%1
  v=max(0,2*u-1)
  swing=sin(v*pi)**2
  y=.96*(u-.25) if u<=.5 else .24*cos(pi*v)
  thigh,shin,foot=[bones[n+side] for n in ('Thigh','Shin','Foot')]
  dz=thigh.head.z-(.111+.083*swing)
  l1=thigh.length;l2=shin.length
  knee=acos(min(1,(dz*dz+y*y-l1*l1-l2*l2)/(2*l1*l2)))
  hip=atan2(y,dz)-atan2(l2*sin(knee),l1+l2*cos(knee))
  rotate(thigh,(1,0,0),hip)
  rotate(shin,(1,0,0),knee)
  rotate(foot,(1,0,0),-hip-knee+.17*swing*cos(pi*v))
  rotate(bones['UpperArm'+side],(1,0,0),.23*i*cos(phase)-.05)
  rotate(bones['Forearm'+side],(1,0,0),-.09+.07*i*cos(phase))
 for p in bones:
  p.keyframe_insert(data_path='rotation_quaternion',frame=f)
  p.keyframe_insert(data_path='location',frame=f)
 me=body.evaluated_get(b.context.evaluated_depsgraph_get()).data
 a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);a=a.reshape(-1,3)
 if f==1:first=a
 if f==33:assert np.allclose(a,first,atol=.0001)
 print('STEP',f,round(float(a[:,2].min()),4))
s.frame_set(1)
r.animation_data.action.name='GrocerWalk'

def export():
 b.ops.object.select_all(action='DESELECT')
 r.select_set(True)
 b.context.view_layer.objects.active=r
 s.frame_set(1)
 out=d+'/'+r.animation_data.action.name+'.fbx'
 b.ops.export_scene.fbx(filepath=out,use_selection=True,object_types={'ARMATURE'},
  add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,
  bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,apply_scale_options='FBX_SCALE_ALL')
export()
r.animation_data_clear()
s.frame_end=151
# 商品の左右を見比べて小さくうなずく。両足は固定。
def ease(x):
 x=max(0,min(1,x))
 return x*x*(3-2*x)
for f in range(1,152):
 s.frame_set(f)
 for p in bones:p.matrix_basis=rest[p.name]
 b.context.view_layer.update()
 t=(f-1)/30
 k=ease(t/.78)*ease((5-t)/.76)
 look=.43*(ease(t/.93)-2*ease((t-1.46)/1.16)+ease((t-3.04)/.85))
 nod=sin(pi*min(1,max(0,(t-3.53)/.56)))**2
 rotate(bones['Spine'],(1,0,0),.076*k)
 rotate(bones['Chest'],(0,0,1),.32*look)
 rotate(bones['Head'],(0,0,1),.68*look)
 rotate(bones['Head'],(0,1,0),-.116*k)
 rotate(bones['Head'],(1,0,0),-.087*k+.21*nod)
 rotate(bones['UpperArm.R'],(1,0,0),-.25*k)
 rotate(bones['Forearm.R'],(1,0,0),-.88*k)
 rotate(bones['Forearm.R'],(0,0,1),.49*k)
 for p in bones:
  p.keyframe_insert(data_path='rotation_quaternion',frame=f)
  p.keyframe_insert(data_path='location',frame=f)
 for side in ('.L','.R'):assert abs(bones['Foot'+side].head.z-.111)<.002
r.animation_data.action.name='GrocerInspect'
export()

