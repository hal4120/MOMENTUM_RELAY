"""MarlowIdle.blend から歩行と立ち上がり、魚売りの動作を骨だけで書き出す。"""
import bpy as b, os
d=os.path.dirname(os.path.abspath(__file__))
b.ops.wm.open_mainfile(filepath=d+'/MarlowIdle.blend')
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
  dz=thigh.head.z-(.132+.083*swing)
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
r.animation_data.action.name='MarlowWalk'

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

def ease(t):
 t=max(0,min(1,t))
 return t*t*(3-2*t)
def reset(f):
 s.frame_set(f)
 for p in bones:p.matrix_basis=rest[p.name]
 b.context.view_layer.update()
def keys(f):
 for p in bones:
  p.keyframe_insert(data_path='rotation_quaternion',frame=f)
  p.keyframe_insert(data_path='location',frame=f)
# 座ったまま向きを変え、足首を残して腰を前に出す。帰りは逆再生。
s.frame_end=73
for f in range(1,74):
 reset(f)
 t=(f-1)/72
 u=ease((t-.31)/.6)
 k=1-ease((t-.15)/.67)
 shift(bones['Root'],(0,-.008*(1-u),-.266*(1-u)))
 rotate(bones['Spine'],(1,0,0),.46*ease(t/.47)*(1-ease((t-.48)/.48)))
 for side,i in [('.L',1),('.R',-1)]:
  thigh,shin,foot=[bones[n+side] for n in ('Thigh','Shin','Foot')]
  # 椅子の横へ一歩ずつ出る。足を着いた区間は腰の移動分を相殺する。
  step=max(0,min(1,(t-(.395 if i==1 else .63))/.285))
  dz=thigh.head.z-.132-.071*sin(pi*step)**2
  y=.794*u-(.345+.449*ease(step))
  l1,l2=thigh.length,shin.length
  knee=acos(min(1,(dz*dz+y*y-l1*l1-l2*l2)/(2*l1*l2)))
  hip=atan2(y,dz)-atan2(l2*sin(knee),l1+l2*cos(knee))
  rotate(thigh,(1,0,0),hip)
  rotate(shin,(1,0,0),knee)
  rotate(foot,(1,0,0),-hip-knee)
  rotate(bones['UpperArm'+side],(1,0,0),-.14*k-.35*sin(pi*t)**2)
  rotate(bones['UpperArm'+side],(0,1,0),.175*i*k)
  rotate(bones['Forearm'+side],(1,0,0),-.925*k)
  rotate(bones['Forearm'+side],(0,0,1),-.419*i*k)
  rotate(bones['Hand'+side],(1,0,0),.384*k)
  rotate(bones['Hand'+side],(0,0,1),-.244*i*k)
  assert abs(foot.head.z-.132-.071*sin(pi*step)**2)<.003
 keys(f)
r.animation_data.action.name='MarlowRise'
export()
r.animation_data_clear()
# 水揚げした魚を見て、通りに顔を向け、片手を上げて呼び込む。
s.frame_end=451
for f in range(1,452,2):
 reset(f)
 t=(f-1)/30
 def beat(a,b,d=.74):return ease((t-a)/d)*ease((b-t)/d)
 nod=beat(.1,3.6)+beat(10,14.8)
 call=beat(4.8,8.9,.92)
 look=.54*beat(3.1,9.6,1.1)-.31*beat(11.6,14.8)
 rotate(bones['Spine'],(1,0,0),.18*nod+.012*sin(3.35*t))
 rotate(bones['Chest'],(0,0,1),.38*look)
 rotate(bones['Head'],(0,0,1),.62*look)
 rotate(bones['Head'],(1,0,0),.29*nod-.1*call+.04*sin(5*t)*call)
 rotate(bones['UpperArm.L'],(1,0,0),-.85*nod)
 rotate(bones['Forearm.L'],(1,0,0),-.52*nod)
 rotate(bones['Forearm.L'],(0,0,1),-.44*nod)
 rotate(bones['UpperArm.R'],(1,0,0),-.99*call)
 rotate(bones['UpperArm.R'],(0,1,0),.72*call)
 rotate(bones['Forearm.R'],(1,0,0),-1.75*call)
 rotate(bones['Forearm.R'],(0,1,0),.28*sin(7*t)*call)
 rotate(bones['Hand.R'],(0,1,0),.29*sin(7*t-.55)*call)
 keys(f)
r.animation_data.action.name='MarlowMarket'
export()

