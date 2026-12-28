import bpy as b,numpy as np,os,math
from math import sin,cos,pi
from mathutils import Vector as V
B=b.ops;root=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R13')
B.wm.open_mainfile(filepath=root+'/Pose13.blend')
r=b.data.objects['SmartRigArmature'];S=b.context.scene;cam=S.camera;g=b.data.collections['09 | Body']
def cloth(n,color):
 m=b.data.materials.new(n);m.diffuse_color=(*color,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=(*color,1)
 return m
white=cloth('Shirt | pearl',(.745,.726,.68));blue=cloth('Shirt | ink',(.027,.038,.051))
def bib(n,profile,mat):
 vs=[];fs=[];N=64
 for i,(w,d,z,v) in enumerate(profile):
  for j in range(N):
   a=j*2*pi/N;l=i*N+j;k=i*N+(j+1)%N
   vs.append((w*sin(a),-49-d*cos(a),z-v*max(0,cos(a))**6))
   if i:fs.append((l-N,k-N,k,l))
 me=b.data.meshes.new(n);me.from_pydata((np.array(vs)*.001).tolist(),[],fs);me.materials.append(mat);me.update()
 ob=b.data.objects.new(n,me);g.objects.link(ob)
 me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
 for name in ['Spine','neck']:ob.vertex_groups.new(name=name)
 for j,p in enumerate(vs):
  t=min(.65,max(0,(p[2]-1455)/90))
  ob.vertex_groups['Spine'].add([j],1-t,'REPLACE');ob.vertex_groups['neck'].add([j],t,'REPLACE')
 ob.modifiers.new('Follow chest','ARMATURE').object=r
 sub=ob.modifiers.new('Tailoring','SUBSURF');sub.levels=1
bib('Undershirt',[(88,100,1348,0),(106,129,1390,0),(119,117,1441,23),(127,99,1488,41),(92,77,1507,31),(65,65,1510,23),(54,58,1509,21)],white)
bib('Ribbed neckline',[(85,79,1500,36),(81,77,1507,35),(66,68,1519,31),(57,62,1527,26),(52,59,1528,26),(48,56,1524,26),(46,52,1516,24)],blue)
bib('Collar piping',[(76,74,1510,34),(74,73,1513,34),(71,71,1515,33)],white)
# The shirt covers the previous open throat.
for v in b.data.objects['Neck'].data.vertices:
 obj=b.data.objects['Neck'];p=obj.matrix_world@v.co;t=min(1,max(0,(1.494-p.z)/.066))
 p.x*=1-.48*t;p.y=(p.y+.05)*(1-.48*t)-.05
 v.co=obj.matrix_world.inverted()@p
S.render.use_persistent_data=True
def frame(a,center=(0,0,.96),size=2.15):
 cam.location=V(center)+V((math.sin(a)*4,-math.cos(a)*4,.27));cam.rotation_euler=(V(center)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=size
def action(k,t):
 a=b.data.actions[k];r.animation_data_create();r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];S.frame_start=int(a.frame_range.x);S.frame_end=int(a.frame_range.y);S.frame_set(t)
def save(n):
 b.context.preferences.filepaths.save_version=0;S.render.filepath='//Preview/'
 B.wm.save_as_mainfile(filepath=root+'/'+n+'.blend',relative_remap=True)
def shot(n):
 S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=4

frame(0,size=2.38)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.overlay.show_overlays=True;sp.overlay.show_floor=False;sp.overlay.show_extras=False;sp.overlay.show_relationship_lines=False;sp.overlay.show_cursor=False;sp.overlay.show_axis_x=False;sp.overlay.show_axis_y=False
b.context.view_layer.objects.active=r;r.select_set(True);B.object.mode_set(mode='POSE')
r.data.bones.active=r.data.bones['LeftArm']
save('Pose13')
B.object.mode_set(mode='OBJECT')
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.overlay.show_overlays=False
frame(.31);action('Idle',1);save('Mechanic13')
frame(-.4,(0,-.09,1.44),1.14);shot('Chest')
frame(.31);shot('Idle')
frame(1.02);action('Run',10);shot('Run')
frame(2.75);action('Idle',1);shot('Back')
frame(.25,(0,-.15,1.49),1.12);action('KomaWake',171);shot('Wake')
frame(0,size=2.38);r.data.pose_position='REST';shot('Rest')

