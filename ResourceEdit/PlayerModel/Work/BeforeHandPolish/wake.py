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
def pose(t):
 for a in p:
  a.matrix_basis=idle[a.name] if a.name in ['Hips','Spine02','Spine01'] or 'Leg' in a.name or 'Foot' in a.name or 'Toe' in a.name else M.Identity(4)
 update()
 orient('Spine',rot(X,.07)@rot(Z,-.035))
 orient('neck',rot(Z,.29-.56*ease(t,6,8))@rot(X,.47-.47*ease(t,4.9,7)+.05*sin(4*t)))
 orient('Head',rot(Z,.3-.66*ease(t,6,8))@rot(X,.53-.54*ease(t,4.9,7)+.045*sin(4*t)))
 lift=ease(t,4.9,6.3);lower=ease(t,6.5,8.8)
 L=rot(Z,-2.22)@rot(X,-pi+.12)
 solve('Left',V((.197,-.403,1.234+.025*lift-.14*lower)),V((.7,.1,-1)),L)
 swipe=ease(t,2.72,3.06);ready=ease(t,1.35,2.72);away=ease(t,3.05,4.32)
 R=rot(Z,2.44)@rot(Y,-.32)@rot(X,.24)
 angle=.43-.91*swipe
 tip=V((.135,-.479,1.334))+rot(Z,1.02)@V((-.055*sin(angle),.044,.028+.055*cos(angle)))+V((.005,0,-.001))
 tip+=V((-.164,.081,.067))*(1-ready)+V((-.16,.11,-.19))*away+Z*(.06*sin(pi*away))
 index=W@p['RightHandIndex3'].bone.tail_local-W@p['RightHand'].bone.head_local
 solve('Right',tip-R@index,V((-.65,.25,-1)),R)
 for side in ['Left','Right']:
  for j,k in enumerate(['Thumb','Index','Middle','Ring','Pinky']):
   for i in range(1,4):
    name=side+'Hand'+k+str(i)
    a=(.14 if j!=0 else .1) if side=='Left' else (-.04*away if j==1 else (-.11 if j==0 else -.72-.025*j))
    p[name].rotation_quaternion=rot(rest[name].inverted()@Y,a)
 for k in ['Ribbon','Ponytail']:
  p[k].rotation_quaternion=rot(X,.07*sin(t*3))
 mix=ease(t,7.5,9.4)
 for a in p:
  a.rotation_quaternion=a.rotation_quaternion.slerp(idle[a.name].to_quaternion(),mix)
 update()
 return tip
s.render.fps=60;s.frame_start=1;s.frame_end=565
keys=[]
for f in sorted(set(range(1,566,5))|set(range(156,196,2))|{565}):
 pose((f-1)/60)
 keys.append((f,{a.name:a.matrix_basis.copy() for a in p}))
prev={}
for f,vals in keys:
 for a in p:
  a.matrix_basis=vals[a.name]
  if a.name in prev:a.rotation_quaternion.make_compatible(prev[a.name])
  prev[a.name]=a.rotation_quaternion.copy()
  for k in ('location','rotation_quaternion','scale'):a.keyframe_insert(k,frame=f,group=a.name)
r.animation_data.action.name='KomaWake'
s.frame_set(1);B.object.select_all(action='DESELECT');r.select_set(True);b.context.view_layer.objects.active=r
b.context.preferences.filepaths.save_version=0
path=os.path.abspath('ResourceEdit/PlayerModel/Animation/KomaWake')
B.wm.save_as_mainfile(filepath=path+'.blend',relative_remap=True)
B.export_scene.fbx(filepath=path+'.fbx',use_selection=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_nla_strips=False,bake_anim_use_all_actions=False,bake_anim_simplify_factor=0,path_mode='RELATIVE',object_types={'ARMATURE'},apply_scale_options='FBX_SCALE_ALL')

