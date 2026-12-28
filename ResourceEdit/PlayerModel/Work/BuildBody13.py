import bpy as b,numpy as np,os,bmesh,math
from mathutils import Vector as V, Matrix
B=b.ops
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R13');os.makedirs(root,exist_ok=True)
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R12/Mechanic12.blend'))
S=b.context.scene;cam=S.camera
head=list(S.objects)
g=b.data.collections.new('09 | Body');S.collection.children.link(g)
with b.data.libraries.load(os.path.abspath('ResourceEdit/PlayerModel/HD/PlayerHD.blend')) as (src,dst):
 dst.objects=['SmartRigArmature','Mechanic_HD'];dst.actions=src.actions[:]
r,q=dst.objects
for o in (r,q):g.objects.link(o)
for a in dst.actions:a.use_fake_user=True
r.animation_data_clear();r.data.pose_position='POSE';r.show_in_front=True;r.data.display_type='STICK'
S.render.fps=60;S.frame_set(1)
for p in r.pose.bones:p.matrix_basis=Matrix.Identity(4)
b.context.view_layer.update()
def active(o):
 B.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
active(q)
m=q.data;bm=bmesh.new();bm.from_mesh(m);parts=bm.verts.layers.int['MeshyPart']
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[parts]==5],context='VERTS')
bm.to_mesh(m);bm.free();m.update()
print('body',len(m.vertices),len(m.polygons),flush=True)
# Split by original garment island before reducing geometry, keeping UV and weights.
B.object.mode_set(mode='EDIT');B.mesh.select_mode(type='VERT');B.mesh.select_all(action='DESELECT');B.object.mode_set(mode='OBJECT')
def split(ids,name):
 active(q);before=set(g.objects)
 vals=np.empty(len(m.vertices),'i');m.attributes['MeshyPart'].data.foreach_get('value',vals)
 sel=np.isin(vals,ids)
 if 0 in ids:
  xyz=np.empty((len(vals),3),'f');m.vertices.foreach_get('co',xyz.ravel())
  sel &= abs(xyz[:,0])>.54
 m.vertices.foreach_set('select',sel);m.update()
 B.object.mode_set(mode='EDIT');B.mesh.separate(type='SELECTED');B.object.mode_set(mode='OBJECT')
 obj,=set(g.objects)-before;obj.name=name
 active(q);B.object.mode_set(mode='EDIT');B.mesh.select_all(action='DESELECT');B.object.mode_set(mode='OBJECT')
 return obj
body=[(split([0],'Gloves and fingers'),1),(split([7],'Jacket and arms'),.22),(split([6],'Pack and harness'),.145),(split([4],'Cravat'),.32),(split([1,3],'Shorts and tool belt'),.15),(q,.205)]
q.name='Legs and boots'
for obj,ratio in body:
 active(obj)
 if ratio<1:
  mod=obj.modifiers.new('Motion topology','DECIMATE');mod.ratio=ratio
  B.object.modifier_move_to_index(modifier=mod.name,index=0)
  B.object.modifier_apply(modifier=mod.name)
  B.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
  B.object.vertex_group_normalize_all(lock_active=False)
 print(obj.name,len(obj.data.vertices),len(obj.data.polygons),flush=True)
for im in b.data.images:
 if im.source=='FILE' and im.filepath and not im.packed_file:
  path=os.path.join(os.path.abspath('ResourceEdit/PlayerModel/HD/Texture'),os.path.basename(im.filepath))
  if os.path.isfile(path):im.filepath=path;im.pack()
# Bone-space inverse preserves local gaze drivers and the head's original rest coordinates.
for o in head:
 if o.type not in ['MESH','EMPTY'] or o.name.startswith('Studio strip') or o.parent:continue
 if o.name=='Neck':continue
 key='Head'
 if o.name.startswith(('Ponytail','Wrap','Silk fold')):key='Ponytail'
 if o.name.startswith('Silk ribbon'):key='Ribbon'
 pb=r.pose.bones[key]
 o.parent=r;o.parent_type='BONE';o.parent_bone=key
 o.matrix_parent_inverse=(r.matrix_world@pb.matrix@Matrix.Translation((0,pb.length,0))).inverted()
neck=b.data.objects['Neck']
for key in ('Head','neck','Spine'):neck.vertex_groups.new(name=key)
for v in neck.data.vertices:
 p=neck.matrix_world@v.co
 t=max(0,min(1,(1.55-p.z)/.04))
 p.z-=.106*t*t;p.y+=.012*t
 p.x*=1+1.15*t*t;p.y=(p.y+.05)*(1+.88*t*t)-.05
 v.co=neck.matrix_world.inverted()@p
 f=max(0,min(1,(p.z-1.525)/.06));h=max(0,min(1,(1.505-p.z)/.079))
 for n,w in [('Head',f),('neck',1-f-h),('Spine',h)]:
  if w>0:neck.vertex_groups[n].add([v.index],w,'REPLACE')
neck.modifiers.new('Neck blend','ARMATURE').object=r
neck.parent=r;neck.matrix_parent_inverse=r.matrix_world.inverted()
for c in list(r.data.collections):r.data.collections.remove(c)
cols=[r.data.collections.new(n) for n in ['01 | Core','02 | Arms','03 | Legs','04 | Fingers','05 | Accessories']]
for bone in r.data.bones:
 k=bone.name
 i=4 if k in ['Ponytail','Ribbon','LeftStrap','RightStrap'] else 3 if 'Hand' in k and not k.endswith('Hand') else 2 if any(t in k for t in ('Leg','Foot','Toe')) else 1 if any(t in k for t in ('Arm','Shoulder','Hand')) else 0
 cols[i].assign(bone);bone.color.palette=['THEME04','THEME03','THEME02','THEME09','THEME06'][i]
cols[3].is_visible=False
for o in list(S.objects):
 if o.type=='LIGHT':
  o.location=V((0,-.05,1.05))+(o.location-V((0,-.1,1.69)))*3.4
  o.data.size*=3.4;o.data.size_y*=3.4;o.data.energy*=11.56
  o.rotation_euler=(V((0,-.04,1.08))-o.location).to_track_quat('-Z','Y').to_euler()
  o.hide_set(True)
 if o.type=='EMPTY':o.empty_display_size=.001
active(r)
S.cycles.samples=4;S.render.resolution_x=750;S.render.resolution_y=930;S.render.use_persistent_data=True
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
frame(0,size=2.38);save('Pose13');shot('Rest')
frame(.31);action('Idle',1);save('Mechanic13');shot('Idle')
frame(-.4,(0,-.09,1.44),1.14);shot('Chest')
frame(1.02);action('Run',10);shot('Run')
frame(2.75);action('Idle',1);shot('Back')
frame(.25,(0,-.15,1.49),1.12);action('KomaWake',171);shot('Wake')

