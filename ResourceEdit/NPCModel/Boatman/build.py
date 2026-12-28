import bpy as b,os
from math import *
from mathutils import Vector
d=os.path.dirname(os.path.abspath(__file__))+'/'
B=b.ops
B.wm.open_mainfile(filepath=d+'../NPC_Common_v1.blend')
S=b.context.scene;r=S.objects['NPC_Common_v1']
b.context.view_layer.objects.active=r
B.object.mode_set(mode='EDIT')
u=1.82/961
def pos(x,y,h):return Vector((x*u,y*u,(987-h)*u))
for a in r.data.edit_bones:
 k=1 if a.name.endswith('.L') else -1
 n=a.name.split('.')[0]
 if n in ['Clavicle','UpperArm','Forearm','Hand']:
  j=['Clavicle','UpperArm','Forearm','Hand'].index(n)
  a.head,a.tail=[pos(k*x,0,237) for x in [26,91,226,355,451][j:j+2]]
 elif n in ['Thigh','Shin','Foot','Toe']:
  j=['Thigh','Shin','Foot','Toe'].index(n)
  a.head=pos(k*65,0,[482,674,929,962][j])
  if j<2:a.tail=pos(k*65,0,[674,929][j])
  elif j==2:a.tail=a.head+Vector((0,-.129,-.064))
  else:a.head=pos(k*65,0,929)+Vector((0,-.129,-.064));a.tail=a.head+Vector((0,-.075,0))
 elif n!='Root':
  j=['Hips','Spine','Chest','Neck','Head'].index(n)
  a.head,a.tail=[pos(0,0,h) for h in [510,432,326,193,145,30][j:j+2]]
B.object.mode_set(mode='OBJECT')
img=b.data.images.load(d+'reference.png');img.pack()
def mat(c):
 if c in b.data.materials:return b.data.materials[c]
 m=b.data.materials.new(c);m.use_nodes=True;t=m.node_tree;p=t.nodes.get('Principled BSDF')
 p.inputs['Roughness'].default_value=.79
 if c=='Atlas':
  q=t.nodes.new('ShaderNodeTexImage');q.image=img;t.links.new(q.outputs[0],p.inputs[0])
 else:
  p.inputs[0].default_value=[(i/255)**2.2 for i in bytes.fromhex(c)]+[1]
 return m
skin='D99865';navy='262944';ivory='F3E5CA';hair='EDE3D5';ink='321E1A';den='394661'
def blend(x,keys):
 a,v=keys[0]
 for c,w in keys[1:]:
  if x<c:
   t=max(0,(x-a)/(c-a));t=t*t*(3-2*t)
   return {v:1-t,w:t} if w!=v else {v:1}
  a,v=c,w
 return {v:1}
def mesh(name,c,P,F,g='Head',uv=None):
 if name in ('Sclera','Iris','Amber','Pupil','Glint','Spark','Lid'):
  P=[(x,-51.45*sqrt(1-(x/45)**2)+(y+47)*.47-.65,h) for x,y,h in P]
 m=b.data.meshes.new(name);m.from_pydata([pos(*p) for p in P],[],F);m.update()
 o=b.data.objects.new(name,m);S.collection.objects.link(o);m.materials.append(mat(c))
 if uv:L=m.uv_layers.new()
 for f in m.polygons:
  f.use_smooth=True
  if uv:
   back=f.normal.y>0
   for l in f.loop_indices:
    x,y,h=P[m.loops[l].vertex_index];X,H=uv(x,y,h,back)
    L.data[l].uv=(X/1536,1-H/1024)
 for i,(x,y,h) in enumerate(P):
  for n,w in ({g:1} if isinstance(g,str) else g(x,y,h)).items():
   if w>0:(o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i],w,'REPLACE')
 o.modifiers.new('Surface','SUBSURF').levels=2
 o.modifiers.new('Idle','ARMATURE').object=r
 return o
def loft(name,c,rows,g='Head',uv=None,arm=0,N=32):
 P=[];F=[]
 for h,x,y,w,z in rows:
  for i in range(N):
   t=i*tau/N;X=x+w*sin(t);Y=y-z*cos(t)
   P.append((arm*h,Y,237-arm*X) if arm else (X,Y,h))
 for i in range(len(P)-N):
  j=i+1 if (i+1)%N else i+1-N
  F.append((i,i+N,j+N,j))
 F.extend([tuple(range(N)),tuple(reversed(range(len(P)-N,len(P))))])
 return mesh(name,c,P,F,g,uv)
def ball(n,c,x,y,h,w,z,r,g='Head',ang=0):
 return loft(n,c,[(h+r*sin(t),x+ang*sin(t),y,w*cos(t),z*cos(t)) for t in [-1.55,-1.2,-.8,-.4,0,.4,.8,1.2,1.55]],g,N=16)
def atlas(x,y,h,bk):return (947-x*.95 if bk else 266+x*.96,h)
def torso(x,y,h):return blend(h,[(281,'Chest'),(360,'Spine'),(444,'Hips')])
loft('Vest','Atlas',[(h,0,0,w,z) for h,w,z in [(180,35,36),(191,68,51),(202,90,60),(229,94,66),(293,84,68),(353,82,65),(429,94,68),(443,94,67),(445,87,65)]],torso,lambda x,y,h,bk:atlas(x*min(1,.64+max(0,h-185)/120),y,max(h,197),bk))
loft('Neck',skin,[(131,0,0,25,27),(166,0,0,24,26),(216,0,0,34,36)],lambda x,y,h:blend(h,[(148,'Head'),(176,'Neck'),(206,'Chest')]))
loft('Waist','Atlas',[(423,0,0,77,54),(457,0,0,89,61),(491,0,0,96,64),(516,0,0,94,57),(528,0,0,78,47)],'Hips',atlas)
loft('Face','Atlas',[(h,0,y,w,z) for h,y,w,z in [(55,0,39,38),(77,0,49,48),(95,0,46,51),(110,0,45,52),(126,-2,43,49),(142,-6,37,44),(158,-15,27,32),(170,-26,8,14)]],uv=lambda x,y,h,bk:(947-x*.81,min(h,139)) if bk else (266+x,h),N=64)
ball('Nose',skin,0,-51,123,5,6,7)
ball('Hair',hair,0,21,105,52,38,50)
for i in range(13):
 t=i*pi/12;ball('Locks',hair,43*cos(t),12+39*sin(t),121,10,12,19+4*sin(i*4),ang=6*cos(t))
for n,rows in [('Knit',[(26,4),(29,21),(46,45),(70,54),(89,54)]),('Fold',[(57,49),(60,54),(69,56),(88,58),(94,55),(94,50)])]:
 P=[];F=[];N=160
 for h,w in rows:
  for i in range(N):
   t=tau*i/N;a=w+.95*cos(32*t)
   P.append((a*sin(t),4-(a+4)*cos(t),h-(max(0,cos(t))**2)*max(0,h-40)*.54))
 for i in range(len(P)-N):
  j=i+1 if (i+1)%N else i+1-N;F.append((i,i+N,j+N,j))
 mesh(n,navy,P,F+[tuple(range(N))])
for k,s in [(1,'.L'),(-1,'.R')]:
 ball('Ear',skin,k*43,-3,119,8,8,14)
 ball('Whisker',hair,k*37,-17,137,6,17,17,ang=-6*k)
 ball('Temple',hair,k*44,-17,92,9,15,23,ang=9*k)
 for i in range(3):ball('Tuft',hair,k*(6+i*10),-48+i*3,72,7,5,14-i*3,ang=k*(i*4-3))
 def leg(x,y,h):return blend(h,[(470,'Hips'),(544,'Thigh'+s),(635,'Thigh'+s),(715,'Shin'+s),(882,'Shin'+s),(942,'Foot'+s)])
 loft('Canvas','Atlas',[(h,k*x,0,w,z) for h,x,w,z in [(466,48,42,51),(514,48,50,62),(565,51,46,57),(630,59,43,51),(672,64,39,47),(704,66,36,41),(720,67,40,46),(786,70,39,43),(819,71,44,45),(855,75,31,33)]],leg,lambda x,y,h,bk: atlas(k*(.68*abs(x)+(19 if bk else 14)+max(0,h-530)*.03),y,h,bk))
 loft('Cuff','DAC29D',[(h,k*75,0,w,w+2) for h,w in [(838,39),(840,44),(875,42),(879,39)]],leg)
 for n,c,rows in [('Boot','493931',[(865,0,26,30),(915,0,26,31),(939,-6,30,39),(945,-25,35,66),(963,-31,40,79),(977,-31,40,79)]),('Sole','281F1F',[(969,-31,42,80),(972,-31,43,81),(987,-31,43,81),(987,-31,41,79)])]:
  loft(n,c,[(h,k*(78-y*.22),y,w,z) for h,y,w,z in rows],leg)
 for i in range(5):ball('Lace',ivory,k*(79+i),-30-i*i*1.5,902+i*10,17,4,2,leg)
 def arm(x,y,h):return blend(abs(x),[(55,'Chest'),(79,'Clavicle'+s),(112,'UpperArm'+s),(202,'UpperArm'+s),(246,'Forearm'+s),(338,'Forearm'+s),(371,'Hand'+s)])
 loft('Arm',skin,[(a,0,0,w,w) for a,w in [(94,21),(196,22),(232,23),(252,26),(284,23),(345,13),(363,14)]],arm,arm=k)
 for i in range(8):
  a=65+i*15;w=36-abs(i-3)*1.3
  loft('Stripe',ivory if i%2 else den,[(a+j,0,0,w+v,w+v) for j,v in [(-3,-2),(0,0),(14,0),(18,-2)]],arm,arm=k)
 loft('Roll',ivory,[(a,0,0,w,w) for a,w in [(178,28),(180,35),(191,36),(204,33),(211,35),(216,28)]],arm,arm=k)
 ball('Palm',skin,k*373,0,238,33,23,13,arm)
 for i in range(4):ball('Finger',skin,k*(411-abs(i-1)*3),i*10-15,241,32-abs(i-1)*4,5.7,6,arm)
 ball('Thumb',skin,k*382,-22,243,21,8,8,arm,-9*k)
 for h in [262,316,381,432]:ball('Stud','AE9262',-27,-63,h,5,4,6,torso)
 for n,c,y,w,z,h,H in [('Sclera','FFF6E4',-47,12,4.6,8.6,109),('Iris',ink,-51,7,1.5,8,109),('Amber','B06B33',-52,5.8,1,6.6,110),('Pupil','251415',-53,3.4,.8,5,108),('Glint','FFFFFF',-54,1.55,.6,1.7,106),('Spark','FFEACA',-53,1,.6,1,113)]:
  ball(n,c,k*20+(-2 if n=='Glint' else 2 if n=='Spark' else 0),y,H,w,z,h)
 for i in range(14):
  t=i*pi/13;ball('Lid',ink,k*(20+11.6*cos(t)),-50,109-8*sin(t)-cos(t),1.7,1.5,1.45)
S.render.engine='CYCLES';S.cycles.samples=3;S.cycles.use_denoising=True
S.view_settings.view_transform='Standard'
S.world=b.data.worlds.new('Studio');S.world.color=(.9,.93,1)
B.object.light_add(type='AREA',location=(-2,-3,4));l=b.context.object;l.data.energy=170;l.data.shape='DISK';l.data.size=4
l.rotation_euler=(Vector((0,0,1))-l.location).to_track_quat('-Z','Y').to_euler()
B.object.camera_add();cam=S.camera=b.context.object;cam.data.type='ORTHO'
S.render.resolution_percentage=100
def view(a=0,face=False):
 cam.location=(4*sin(a),-4*cos(a),1.66 if face else .91);cam.rotation_euler=(pi/2,0,a);cam.data.ortho_scale=.42 if face else 2
 S.render.resolution_x=480;S.render.resolution_y=480 if face else 870
def render(n,a=0,face=False):
 view(a,face);S.render.filepath=d+n+'.png';B.render.render(write_still=True)
B.object.light_add(type='AREA',location=(2,2,3));fill=b.context.object;fill.data.energy=120;fill.data.size=3
fill.rotation_euler=(Vector((0,0,1))-fill.location).to_track_quat('-Z','Y').to_euler()
view();S.frame_set(1)
B.object.select_all(action='DESELECT')
b.context.view_layer.objects.active=r
r.show_in_front=False
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.overlay.show_overlays=False;sp.shading.color_type='TEXTURE'
  sp.region_3d.view_rotation=cam.rotation_euler.to_quaternion();sp.region_3d.view_location=(0,0,.91);sp.region_3d.view_distance=3.2;sp.region_3d.view_perspective='ORTHO'
b.context.preferences.filepaths.save_version=0
def save(n):
 global S,r,cam
 for o in S.objects:
  if o.type=='MESH':o.modifiers[0].render_levels=o.modifiers[0].levels
 B.wm.save_as_mainfile(filepath=d+n+'.blend')
 B.wm.open_mainfile(filepath=d+n+'.blend')
 S=b.context.scene;r=S.objects['NPC_Common_v1'];cam=S.camera
 dg=b.context.evaluated_depsgraph_get()
 print(n,sum(len(o.evaluated_get(dg).data.loop_triangles) for o in S.objects if o.type=='MESH'),flush=True)
save('BoatmanHD')
render('HD',0,True)
render('FullHD')
for o in S.objects:
 if o.type=='MESH':o.modifiers[0].levels=0 if o.name.startswith(('Lid','Locks','Stripe','Finger','Lace','Stud','Knit','Fold')) else 1
save('BoatmanIdle')
render('Idle')
render('Face',0,True)
render('Angle',.72,True)
render('View',.72)
render('Back',pi)
render('Side',pi/2)

import numpy as np
assert len(r.data.bones)==22 and r.animation_data.action.name=='NPC_Idle_v1'
assert b.data.images['reference.png'].packed_file
for o in S.objects:
 if o.type!='MESH':continue
 for v in o.data.vertices:
  assert 1<=len(v.groups)<=4 and abs(sum(a.weight for a in v.groups)-1)<1e-5
  assert all(o.vertex_groups[a.group].name in r.data.bones for a in v.groups)
  if o.name.startswith(('Iris','Sclera','Glint','Pupil')):assert o.vertex_groups[v.groups[0].group].name=='Head'
for i in range(1,122):
 S.frame_set(i)
 M={a.name:np.array(a.matrix) for a in r.pose.bones}
 if i==1:first=M
 for n in M:
  if i==121 or n.startswith(('Foot','Toe','Shin')):assert np.allclose(first[n],M[n],atol=1e-6)
print('PASS 121 frames',flush=True)
render('Left',-.72,True)

