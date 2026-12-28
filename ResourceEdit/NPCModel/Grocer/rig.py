import bpy as b,os,numpy as np
from mathutils import Vector as V,Quaternion as Q
from math import *
d=os.path.dirname(os.path.abspath(__file__));B=b.ops
B.wm.open_mainfile(filepath=d+'/GrocerOptimized.blend')
S=b.context.scene
meshes=[o for o in S.objects if o.type=='MESH']
body=max(meshes,key=lambda a:len(a.data.vertices))
P=np.array([tuple(body.matrix_world@v.co) for v in body.data.vertices])
print(P.min(0),P.max(0),body.matrix_world)
for x in [.25,.3,.35,.44,.52,.6,.74,.85]:
 p=P[(abs(P[:,0]-x)<.01)&(P[:,2]>.17)]
 print(x,p.min(0),p.max(0))
lift=-P[:,2].min()
def pt(x,y,z):return V((x,y,z+lift))
A=b.data.armatures.new('NPC_Common_v1');r=b.data.objects.new('NPC_Common_v1',A);S.collection.objects.link(r)
B.object.select_all(action='DESELECT');r.select_set(True);b.context.view_layer.objects.active=r
B.object.mode_set(mode='EDIT')
def bone(n,p,h,t):
 a=A.edit_bones.new(n);a.head=h;a.tail=t;a.roll=0
 if p:a.parent=A.edit_bones[p]
 a.use_deform=n!='Root'
bone('Root',None,(0,0,0),(0,0,.12))
for n,p,z,t in [('Hips','Root',-.08,.06),('Spine','Hips',.06,.25),('Chest','Spine',.25,.514),('Neck','Chest',.514,.61),('Head','Neck',.61,.88)]:
 bone(n,p,pt(0,.036,z),pt(0,.036,t))
sides=[(1,'.L'),(-1,'.R')]
for s,k in sides:
 for n,p,x,t in [('Clavicle','Chest',.045,.216),('UpperArm','Clavicle'+k,.216,.505),('Forearm','UpperArm'+k,.505,.72),('Hand','Forearm'+k,.72,.934)]:
  bone(n+k,p,pt(s*x,.048,.446),pt(s*t,.048,.446))
 for n,p,z,t in [('Thigh','Hips',-.07,-.469),('Shin','Thigh'+k,-.469,-.807)]:
  bone(n+k,p,pt(s*.153,.034,z),pt(s*.153,.034,t))
 bone('Foot'+k,'Shin'+k,pt(s*.153,.034,-.807),pt(s*.153,-.095,-.871))
 bone('Toe'+k,'Foot'+k,pt(s*.153,-.095,-.871),pt(s*.153,-.17,-.871))
B.object.mode_set(mode='OBJECT')
def f(x,a,z):
 t=max(0,min(1,(x-a)/(z-a)));return t*t*(3-2*t)
for o in meshes:
 o.data.transform(o.matrix_world);o.parent=None;o.matrix_world.identity();o.location=(0,0,0);o.rotation_euler=(0,0,0);o.scale=(1,1,1)
 o.vertex_groups.clear()
 gs={n:o.vertex_groups.new(name=n) for n in A.bones.keys() if n!='Root'}
 if o!=body:gs['Head'].add(list(range(len(o.data.vertices))),1,'REPLACE')
 for v in o.data.vertices:
  v.co.z+=lift
  if o!=body:continue
  x,y,z=P[v.index];k='.L' if x>0 else '.R';x=abs(x)
  if z>.29 and x>.114 and z<.60:
   arm=f(x,.121,.241)*f(z,.294,.345)
   u=f(x,.168,.303);e=f(x,.454,.558);h=f(x,.677,.775)
   w={'Chest':1-arm,'Clavicle'+k:arm*(1-u),'UpperArm'+k:arm*(u-e),'Forearm'+k:arm*(e-h),'Hand'+k:arm*h}
  elif z<-.025:
   a=f(-z,.025,.225)*f(x,.002,.094);q=f(-z,.40,.54);j=f(-z,.747,.848);t=f(-y,.082,.136)*j
   w={'Hips':1-a,'Thigh'+k:a*(1-q),'Shin'+k:a*(q-j),'Foot'+k:a*(j-t),'Toe'+k:a*t}
  else:
   a=f(z,-.012,.14);q=f(z,.16,.34);j=f(z,.51,.57);t=f(z,.565,.62)
   w={'Hips':1-a,'Spine':a-q,'Chest':q-j,'Neck':j-t,'Head':t}
  for n,u in w.items():
   if u>1e-7:gs[n].add([v.index],u,'REPLACE')
 o.parent=r;m=o.modifiers.new('NPC skin','ARMATURE');m.object=r
S.frame_start=1;S.frame_end=120;S.render.fps=30
def pose(n,x=0,y=0,z=0):
 a=r.pose.bones[n];q=A.bones[n].matrix_local.to_quaternion()
 a.rotation_mode='QUATERNION';a.rotation_quaternion=q.inverted()@Q((0,0,1),radians(z))@Q((0,1,0),radians(y))@Q((1,0,0),radians(x))@q
 a.keyframe_insert('rotation_quaternion',frame=i,group=n)
for i in range(1,122):
 t=(i-1)*pi/60;l=sin(t);g=sin(t-.55)
 pose('Spine',-.65*l,.42*g);pose('Chest',.2-.83*g,0,.45*l)
 pose('Neck',.5*l);pose('Head',.63*g,-.55*g,1.5*sin(t-.92))
 for s,k in sides:
  pose('Clavicle'+k,0,s*(6-.72*l))
  pose('UpperArm'+k,0,s*(66+.46*g),-s*2)
  pose('Forearm'+k,0,s*3,-s*(12+.8*g))
  pose('Hand'+k,0,s*2,-s*2)
act=r.animation_data.action;act.name='NPC_Idle_v1';act.use_fake_user=True
for fc in act.layers[0].strips[0].channelbag(act.slots[0]).fcurves:
 for key in fc.keyframe_points:key.interpolation='LINEAR'
 fc.modifiers.new('CYCLES')
S.frame_set(1);S.camera.location=(0,-3,.92);S.camera.data.ortho_scale=2.06
S.render.resolution_x=S.render.resolution_y=600;S.cycles.samples=4
def shot(n):
 S.render.filepath=d+'/'+n+'.png';B.render.render(write_still=True)
A.display_type='STICK';A.show_names=False
for o in meshes:
 assert all(0<len(v.groups)<=4 and abs(sum(g.weight for g in v.groups)-1)<.00001 for v in o.data.vertices)
S.render.filepath='//IdleFront.png'
B.wm.save_as_mainfile(filepath=d+'/GrocerRigged.blend',compress=True)
shot('IdleFront')
S.camera.location=(2.55,-1.7,.98);S.camera.rotation_euler=(V((0,0,.92))-S.camera.location).to_track_quat('-Z','Y').to_euler()
shot('IdleView')


for o in list(S.objects):
 if o!=r:b.data.objects.remove(o,do_unlink=True)
B.outliner.orphans_purge(do_recursive=True)
B.wm.save_as_mainfile(filepath=d+'/../NPC_Common_v1.blend',compress=True)
B.wm.open_mainfile(filepath=d+'/GrocerRigged.blend');S=b.context.scene
r=b.data.objects['NPC_Common_v1']
with b.data.libraries.load(d+'/../NPC_Common_v1.blend') as (src,dst):
 dst.objects=['NPC_Common_v1']
other=dst.objects[0];S.collection.objects.link(other)
B.object.select_all(action='DESELECT');other.select_set(True);b.context.view_layer.objects.active=other
B.object.mode_set(mode='EDIT')
for a in other.data.edit_bones:
 for p in (a.head,a.tail):p.x*=.79;p.z*=.91
B.object.mode_set(mode='OBJECT')
act=other.animation_data.action;r.animation_data.action=act;r.animation_data.action_slot=act.slots[0]
assert abs(other.data.bones['Head'].length-r.data.bones['Head'].length)>.01
def state(i):
 S.frame_set(i)
 return np.array([[np.array(p.matrix) for p in a.pose.bones] for a in [r,other]])
start=state(1)
print('LOOP',abs(start-state(121)).max(),'bone count',len(r.pose.bones))
assert np.allclose(start,state(121),atol=1e-6)
for i in range(1,121):
 M=state(i);assert np.isfinite(M).all()
 for k in ['Foot.L','Foot.R','Toe.L','Toe.R']:
  j=r.pose.bones.find(k);assert np.allclose(start[:,j],M[:,j])
assert all(abs(start[:,5]-state(31)[:,5]).max(axis=(1,2))>.002)
print('PASS',act.name, 'same action', r.animation_data.action==other.animation_data.action)
