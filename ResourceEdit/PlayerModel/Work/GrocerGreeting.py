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
def solve(side,target,pole,handRot):
 k=side+'Arm';j=side+'ForeArm';h=side+'Hand'
 shoulder=W@p[k].head;d=target-shoulder;D=d.length;d.normalize()
 l1=p[k].bone.length;l2=p[j].bone.length
 u=(D*D+l1*l1-l2*l2)/(2*D)
 elbow=shoulder+d*u+(pole-d*d.dot(pole)).normalized()*sqrt(max(0,l1*l1-u*u))
 a=(rest[k]@Y).rotation_difference((elbow-shoulder).normalized())
 orient(k,a)
 f=(target-elbow).normalized()
 aa=(a@(rest[j]@Y)).rotation_difference(f)@a
 bb=(handRot@(rest[j]@Y)).rotation_difference(f)@handRot
 orient(j,aa.slerp(bb,.65));orient(h,handRot)
# Body motion is relative to the same grounded idle used at the end of KomaWake.
base={a.name:(W@a.matrix).to_quaternion()@rest[a.name].inverted() for a in p}
def pose(t):
 for a in p:a.matrix_basis=idle[a.name]
 update()
 def beat(a,b,c,d):return ease(t,a,b)-ease(t,c,d)
 active=beat(.02,.65,13.55,14.55)
 wave=beat(.78,1.39,2.51,3.22)
 chest=beat(6.91,7.61,9.41,10.24)
 glance=beat(9.32,9.76,11.22,11.69)
 bow=beat(2.88,3.3,3.43,3.96)+.65*beat(12.07,12.46,12.56,13.09)
 nod=beat(5.96,6.18,6.24,6.54)+.8*beat(10.80,10.99,11.03,11.21)
 lead=beat(.06,.36,.42,.99)-beat(13.03,13.36,13.47,14.21)
 breath=.016*sin(t*3.1)*active
 orient('Spine',rot(Z,.19*lead+.29*glance-.085*wave)@rot(X,.21*bow-.135*active+breath)@base['Spine'])
 gaze=.51*lead+1.14*glance+.045*sin(2*t)*active
 pitch=.27*bow+.13*nod+.38*glance-.12*active-.19*beat(9.41,9.59,9.61,9.77)-.14*beat(9.82,9.98,10.01,10.17)+breath
 for k,factor in [('neck',.56),('Head',1)]:
  target=rot(Z,gaze*factor)@rot(X,pitch*factor)@rot(Y,.08*glance+.05*wave)
  orient(k,base[k].slerp(target,active))
 # Lift the left elbow clear of the belt, open the fingers and return a short wave.
 if wave>0 or chest>0:
  phase=(t-1.42)*8.7
  swing=beat(1.22,1.53,2.28,2.61)
  shoulder=W@p['LeftArm'].head
  if wave>0:
   offset=V((.201+.047*sin(phase)*swing,-.199,.154))
   hand=rot(Y,-1.48+.31*sin(phase-.52)*swing)@rot(X,-1.42)
   mix=wave
  else:
   offset=V((-.063,-.263,-.063+.01*sin(t*4)))
   hand=rot(Z,-2.94)@rot(Y,-.31)@rot(X,-1.3)
   mix=chest
  solve('Left',shoulder+offset,V((.84,.06,-1)),hand)
  for a in p:
   if a.name in ('LeftArm','LeftForeArm','LeftHand'):
    a.rotation_quaternion=idle[a.name].to_quaternion().slerp(a.rotation_quaternion,mix)
   elif a.name.startswith('LeftHand'):
    a.rotation_quaternion=idle[a.name].to_quaternion().slerp(Q(),mix*(.87 if wave else .6))
 for k in ('Ponytail','Ribbon'):
  a=p[k]
  a.rotation_quaternion=idle[k].to_quaternion()@rot(X,.05*sin(t*4)*active+.09*bow)@rot(Z,-.14*glance)
 update()

s.render.fps=60;s.frame_start=1;s.frame_end=877
keys=[]
for f in range(1,878,2):
 pose((f-1)/60)
 if f in [1,91,201,481,601,877]:
  print(f,[(k,tuple(round(v,3) for v in W@p[k].head)) for k in ['LeftHand','Head','LeftFoot']])
 keys.append((f,{a.name:a.matrix_basis.copy() for a in p}))
prev={}
for f,vals in keys:
 for a in p:
  a.matrix_basis=vals[a.name]
  if a.name in prev:
   a.rotation_quaternion.make_compatible(prev[a.name])
   if prev[a.name].rotation_difference(a.rotation_quaternion).angle>.6: print('CHECK',f,a.name)
  prev[a.name]=a.rotation_quaternion.copy()
  for k in ('location','rotation_quaternion','scale'):a.keyframe_insert(k,frame=f,group=a.name)
r.animation_data.action.name='GrocerGreeting'
s.frame_set(1);B.object.select_all(action='DESELECT');r.select_set(True);b.context.view_layer.objects.active=r
path=os.path.abspath('ResourceEdit/PlayerModel/Animation/GrocerGreeting')
B.export_scene.fbx(filepath=path+'.fbx',use_selection=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_nla_strips=False,bake_anim_use_all_actions=False,bake_anim_simplify_factor=0,path_mode='RELATIVE',object_types={'ARMATURE'},apply_scale_options='FBX_SCALE_ALL')
