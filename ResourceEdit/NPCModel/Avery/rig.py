import bpy as b,os,numpy as np
from mathutils import Vector as V
from math import *
B=b.ops;d=os.path.dirname(os.path.abspath(__file__))
b.context.preferences.filepaths.save_version=0
def load(n):
 global S,c,o
 B.wm.open_mainfile(filepath=d+'/'+n+'.blend')
 S=b.context.scene;c=S.camera;o=S.objects['Mesh_0']
def save(n):
 B.wm.save_as_mainfile(filepath=d+'/'+n+'.blend')
 load(n)
 assert all(i.packed_file for i in b.data.images if i.type=='IMAGE' and i.users)
def render(n):
 S.render.filepath=d+'/'+n+'.png';B.render.render(write_still=True)
def shot(n,a=0,h=.75,w=.4):
 c.location=(3*sin(a),-3*cos(a),h);c.rotation_euler=(pi/2,0,a);c.data.ortho_scale=w
 S.render.resolution_x=S.render.resolution_y=640
 render(n)
load('AveryLight')
meshes=[o for o in S.objects if o.type=='MESH']
body=max(meshes,key=lambda a:len(a.data.vertices))
P=np.array([tuple(body.matrix_world@v.co) for v in body.data.vertices])
print(P.min(0),P.max(0),body.matrix_world)
for x in [.25,.3,.35,.44,.52,.6,.74]:
 p=P[(abs(P[:,0]-x)<.01)&(P[:,2]>.17)]
 print(x,p.min(0),p.max(0))
lift=-P[:,2].min()
def pt(x,y,z):return V((x,y,z+lift))
with b.data.libraries.load(d+'/../NPC_Common_v1.blend') as (src,dst):dst.objects=['NPC_Common_v1']
r=dst.objects[0];A=r.data;S.collection.objects.link(r)
B.object.select_all(action='DESELECT');r.select_set(True);b.context.view_layer.objects.active=r
B.object.mode_set(mode='EDIT')
def bone(n,p,h,t):
 a=A.edit_bones[n];a.head=h;a.tail=t;a.roll=0
 if p:a.parent=A.edit_bones[p]
 a.use_deform=n!='Root'
bone('Root',None,(0,0,0),(0,0,.12))
for n,p,z,t in [('Hips','Root',-.08,.06),('Spine','Hips',.06,.25),('Chest','Spine',.25,.503),('Neck','Chest',.503,.547),('Head','Neck',.547,.88)]:
 bone(n,p,pt(0,-.03,z),pt(0,-.03,t))
sides=[(1,'.L'),(-1,'.R')]
for s,k in sides:
 for n,p,x,t in [('Clavicle','Chest',.04,.172),('UpperArm','Clavicle'+k,.172,.41),('Forearm','UpperArm'+k,.41,.59),('Hand','Forearm'+k,.59,.78)]:
  bone(n+k,p,pt(s*x,-.034,.421),pt(s*t,-.034,.421))
 for n,p,z,t in [('Thigh','Hips',-.07,-.422),('Shin','Thigh'+k,-.422,-.82)]:
  bone(n+k,p,pt(s*.15,-.01,z),pt(s*.15,-.01,t))
 bone('Foot'+k,'Shin'+k,pt(s*.15,-.01,-.82),pt(s*.15,-.095,-.871))
 bone('Toe'+k,'Foot'+k,pt(s*.15,-.095,-.871),pt(s*.15,-.17,-.871))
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
  if y>.092 and z>.45: w={"Head":1}
  elif z>.30 and x>.107 and z<.525 and y<.087:
   arm=f(x,.108,.187)*f(z,.3,.352)
   u=f(x,.144,.217);e=f(x,.36,.46);h=f(x,.568,.621)
   w={'Chest':1-arm,'Clavicle'+k:arm*(1-u),'UpperArm'+k:arm*(u-e),'Forearm'+k:arm*(e-h),'Hand'+k:arm*h}
  elif z<-.025:
   a=f(-z,.025,.225)*f(x,.002,.094);q=f(-z,.36,.49);j=f(-z,.747,.848);t=f(-y,.082,.136)*j
   w={'Hips':1-a,'Thigh'+k:a*(1-q),'Shin'+k:a*(q-j),'Foot'+k:a*(j-t),'Toe'+k:a*t}
  else:
   a=f(z,-.012,.14);q=f(z,.16,.34);j=f(z,.49,.52);t=f(z,.52,.545)
   w={'Hips':1-a,'Spine':a-q,'Chest':q-j,'Neck':j-t,'Head':t}
  for n,u in w.items():
   if u>1e-7:gs[n].add([v.index],u,'REPLACE')
 o.parent=r;m=o.modifiers.new('NPC skin','ARMATURE');m.object=r
S.frame_start=1;S.frame_end=120;S.render.fps=30

S.frame_set(1)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='TEXTURE';sp.region_3d.view_rotation=c.rotation_euler.to_quaternion();sp.region_3d.view_location=(0,0,.95);sp.region_3d.view_distance=3;sp.region_3d.view_perspective='ORTHO'
c.location=(0,-3,.95);c.data.ortho_scale=2.09
save('AveryIdle')
r=S.objects['NPC_Common_v1']
import numpy as np
assert len(r.data.bones)==22 and r.animation_data.action.name=='NPC_Idle_v1'

for o in S.objects:
 if o.type!='MESH':continue
 for v in o.data.vertices:
  assert 1<=len(v.groups)<=4 and abs(sum(a.weight for a in v.groups)-1)<1e-5
  assert all(o.vertex_groups[a.group].name in r.data.bones for a in v.groups)
  if o.name!="Mesh_0":assert o.vertex_groups[v.groups[0].group].name=='Head'
for i in range(1,122):
 S.frame_set(i)
 M={a.name:np.array(a.matrix) for a in r.pose.bones}
 if i==1:first=M
 for n in M:
  if i==121 or n.startswith(('Foot','Toe','Shin')):assert np.allclose(first[n],M[n],atol=1e-6)
print('PASS 121 frames',flush=True)

def verts():
 dg=b.context.evaluated_depsgraph_get();me=S.objects['Mesh_0'].evaluated_get(dg).data
 p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);return p.reshape(-1,3)
S.frame_set(1);v=verts()
for i in range(2,122):
 S.frame_set(i);p=verts()
 assert np.allclose(v[v[:,2]<.08],p[v[:,2]<.08],atol=.00001)
 if i==121:assert np.allclose(v,p,atol=.00001)
print('feet PASS',flush=True)
S.frame_set(1)
shot('Idle',0,.95,2.08)
shot('IdleView',.75,.95,2.08)
shot('IdleSide',pi/2,.95,2.08)
shot('IdleBack',pi,.95,2.08)


