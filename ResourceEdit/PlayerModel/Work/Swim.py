import bpy as b,os,math
from mathutils import Vector as V, Matrix as M,Quaternion as Q
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');p=r.pose.bones
s.frame_set(1)
from math import sin,cos,pi,sqrt
def ease(t,a,b):
 x=max(0,min(1,(t-a)/(b-a)));return x*x*(3-2*x)
def rot(axis,a):return Q(axis,a)
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
W=r.matrix_world.copy();I=W.inverted()
idle={a.name:a.matrix_basis.copy() for a in p}
rest={a.name:(W@a.bone.matrix_local).to_quaternion() for a in p}
r.animation_data_clear();b.context.view_layer.update()
def update():b.context.view_layer.update()
def orient(k,delta):
 a=p[k];parent=a.parent
 parentDelta=(W@parent.matrix).to_quaternion()@rest[parent.name].inverted()
 a.rotation_quaternion=rest[k].inverted()@parentDelta.inverted()@delta@rest[k]
 update()
import sys
name=sys.argv[-1]
fast=name=='FrontCrawl'
still=name=='TreadWater'
frames=72 if fast else 144 if still else 96
# 右腕は左右反転し、半周期遅らせる。肩から肘、肘から手首への方向を別々に補間する。
stroke=[
 ((.13,-1,.12),(-.08,-1,.03)),   # 前方へ伸ばす
 ((.36,-.92,-.12),(-.23,-.70,-.74)),
 ((.61,-.48,-.62),(-.50,-.13,-.89)), # 水をつかむ
 ((.55,.34,-.81),(-.56,.14,-.83)),
 ((.12,.93,-.38),(-.27,.77,-.58)), # 腰まで押し切る
 ((.41,.92,.14),(-.14,.72,-.68)),
 ((.80,.49,.43),(.14,.06,-.99)), # 肘を先に抜く
 ((.99,-.13,.27),(-.12,-.69,-.72)),
 ((.67,-.76,.09),(-.41,-.84,-.35)), # 入水
 ((.24,-.97,.05),(-.15,-.99,-.09))]
def direction(u,h,j):
 x=u*len(stroke)/(2*pi)
 i=math.floor(x);q=x-i
 a,b,c,d=[V(stroke[k%len(stroke)][j]) for k in range(i-1,i+3)]
 v=b+.5*q*((c-a)+q*((2*a-5*b+4*c-d)+q*(3*b-a-3*c+d)))
 v.x*=h
 return v.normalized()
def pose(t):
 for a in p:a.matrix_basis=idle[a.name]
 update()
 pitch=1.32 if fast else .08 if still else .26
 roll=-.39*sin(t) if fast else .055*sin(t)
 body=rot(X,pitch)@rot(Z,roll)
 a=p['Hips']
 a.rotation_quaternion=rest['Hips'].inverted()@body@rest['Hips']
 update()
 spine=rot(X,pitch-.09+.034*cos(2*t))@rot(Z,roll)
 orient('Spine',spine)
 orient('neck',rot(X,pitch*.63)@rot(Z,roll*.6))
 orient('Head',rot(X,.43 if fast else -.045)@rot(Z,roll*.45))
 for side,h in [('Left',1),('Right',-1)]:
  u=t if h==1 else t+pi
  kick=u*3 if fast else u
  thigh=pitch-.3+.26*sin(kick) if not fast else pitch+.19*sin(kick)
  knee=(.37 if fast else .84)+(.23 if fast else .36)*cos(kick)
  for part,angle in [('UpLeg',thigh),('Leg',thigh+knee),('Foot',thigh+knee+.55)]:
   orient(side+part,rot(X,angle)@rot(Y,-h*.13))
  if fast:
   # 鎖骨を胸郭に連動させる。腕を一回転させず、肩からの最短回転で肘を運ぶ。
   reach=.24*cos(u)
   lift=.26*max(0,-sin(u))
   shoulder=spine@rot(Y,-h*reach)@rot(Z,h*lift)
   orient(side+'Shoulder',shoulder)
   upper=direction(u,h,0)
   lower=direction(u,h,1)
   axis=rest[side+'Arm']@Y
   arm=(shoulder@axis).rotation_difference(upper)@shoulder
   fore=(arm@(rest[side+'ForeArm']@Y)).rotation_difference(lower)@arm
  else:
   sweep=.65+.31*cos(u) if still else .92+.46*cos(u)
   arm=rot(Z,-h*sweep)@rot(Y,h*(.82+.29*sin(u)))
   fore=rot(Z,-h*(1.76+.43*cos(u)))@rot(Y,h*(.12+.45*sin(u)))
  orient(side+'Arm',arm)
  orient(side+'ForeArm',fore)
  orient(side+'Hand',fore@rot(Y,h*(.06 if fast else .19)))
 for k in ('Ponytail','Ribbon'):p[k].rotation_quaternion=rot(X,.19+.10*sin(t))
 update()
s.render.fps=60;s.frame_start=1;s.frame_end=frames+1
keys=[]
for f in range(1,frames+2,1 if fast else 2):
 pose(2*pi*(f-1)/frames)
 if f==1:print('POSE',name,[(k,tuple(round(v,3) for v in W@p[k].head)) for k in ['Hips','LeftArm','LeftHand','Head','LeftFoot']])
 keys.append((f,{a.name:a.matrix_basis.copy() for a in p}))
prev={}
for f,vals in keys:
 for a in p:
  a.matrix_basis=vals[a.name]
  if a.name in prev:
   a.rotation_quaternion.make_compatible(prev[a.name])
   if prev[a.name].rotation_difference(a.rotation_quaternion).angle>(.29 if fast else .6): print('CHECK',f,a.name)
  prev[a.name]=a.rotation_quaternion.copy()
  for k in ('location','rotation_quaternion','scale'):a.keyframe_insert(k,frame=f,group=a.name)
r.animation_data.action.name=name
s.frame_set(1);B.object.select_all(action='DESELECT');r.select_set(True);b.context.view_layer.objects.active=r
path=os.path.abspath('ResourceEdit/PlayerModel/Animation/'+name)
B.export_scene.fbx(filepath=path+'.fbx',use_selection=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_nla_strips=False,bake_anim_use_all_actions=False,bake_anim_simplify_factor=0,path_mode='RELATIVE',object_types={'ARMATURE'},apply_scale_options='FBX_SCALE_ALL')

