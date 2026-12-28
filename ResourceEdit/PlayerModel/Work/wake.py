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
 release=ease(t,5.16,5.9)
 L=rot(Z,-2.22+.135*lower)@rot(Y,.052*release-.31*lower)@rot(X,-pi+.12+.035*sin(t*2.1)+.46*lower)
 solve('Left',V((.197+.061*lower,-.403+.113*lower,1.234+.025*lift-.18*lower)),V((.7,.1,-1)),L)
 swipe=ease(t,2.72,3.06);ready=ease(t,1.04,2.71);away=ease(t,3.24,4.57)
 flick=ease(t,3.015,3.38)
 relax=ease(t,3.38,4.69)
 down=ease(t,4.35,6.75)
 R=rot(Z,2.29+.18*ready+.10*swipe-.28*relax-.42*down)@rot(Y,-.19-.053*ready+.075*swipe+.15*flick-.19*relax-.59*down)@rot(X,.36-.2*ready+.21*swipe+.28*relax+.3*down)
 angle=.43-.91*swipe
 tip=V((.135,-.479,1.334))+rot(Z,1.02)@V((-.055*sin(angle),.044,.028+.055*cos(angle)))+V((.006,0,-.001))
 tip+=V((-.193,.074,.051))*(1-ready)+Z*(.046*sin(pi*ready)+.006*sin(2*t)*(1-ready))
 tip+=V((.024,.026,.055))*flick+V((-.254,.101,-.248))*away+V((-.095,.006,-.245))*down
 tip+=V((-.043,-.025,.035))*sin(pi*away)
 for side in ['Left','Right']:
  for j,k in enumerate(['Thumb','Index','Middle','Ring','Pinky']):
   lag=.043*j
   tuck=ease(t,0.62+lag,2.1+lag)-ease(t,3.55+lag,4.79+lag)
   for i in range(3):
    name=side+'Hand'+k+str(i+1)
    if side=='Left':
     hold=1-ease(t,5.12+lag,5.83+lag)
     a=(.09,.16,.083)[i]*(.55+.14*j)*(.46+.8*hold)+(.16,.28,.16)[i]*lower
     if j==0:a=(.17,.12,.08)[i]*(.45+hold)
    elif j==1:
     a=-(.08,.145,.07)[i]-(.16,.26,.13)[i]*(1-ready+relax)+(.055,.12,.04)[i]*flick*(1-relax)
    elif j==0:a=-(.13,.17,.12)[i]*(1+.6*tuck)
    else:
     a=-((.34,.46,.24)[i]+(.99,1.14,.71)[i]*tuck)*(.94+.022*j)
     a-=.06*sin(4*t-lag*9)*(1-tuck)
    bend=rot(Y,a)
    if side=='Right' and j==0:
     bend=rot(Z,-(.28,.23,.16)[i]*tuck)@rot(X,(.46,.49,.29)[i]*tuck)@bend
    if side=='Right' and j>=2 and i==0:
     bend=bend@rot(Z,(0,0,.024,.06,.235)[j]*tuck)
    if side=='Right' and j==4 and i>0:
     bend=bend@rot(Z,(.18 if i==1 else .13)*tuck)
    p[name].rotation_quaternion=rest[name].inverted()@bend@rest[name]
 update()
 index=(W@p['RightHandIndex3'].tail-W@p['RightHand'].head)
 delta=(W@p['RightHand'].matrix).to_quaternion()@rest['RightHand'].inverted()
 solve('Right',tip-R@(delta.inverted()@index),V((-.65,.25,-1)),R)
 for k in ['Ribbon','Ponytail']:
  p[k].rotation_quaternion=rot(X,.07*sin(t*3))
 mix=ease(t,6.92,9.4)
 for a in p:
  a.rotation_quaternion=a.rotation_quaternion.slerp(idle[a.name].to_quaternion(),mix)
 update()
 return tip
s.render.fps=60;s.frame_start=1;s.frame_end=565
keys=[]
for f in range(1,566,2):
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

