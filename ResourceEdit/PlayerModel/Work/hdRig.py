import bpy as b,os,glob,math,numpy as np
from mathutils import Vector,Matrix
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');ref=next(o for o in s.objects if o.type=='MESH')
def coords(q):
 a=np.empty(len(q.data.vertices)*3,dtype='f');q.data.vertices.foreach_get('co',a);return a.reshape(-1,3)@np.array(q.matrix_world)[:3,:3].T+np.array(q.matrix_world)[:3,3]
old=set(b.data.objects);ims=set(b.data.images)
B.import_scene.fbx(filepath=os.path.abspath(glob.glob('ResourceEdit/PlayerModel/Work/HDSource/*/*.fbx')[0]),use_image_search=False)
q=next(o for o in s.objects if o not in old and o.type=='MESH')
m=q.data;v=coords(q)
v[:,2]-=v[:,2].min();v*=1.9/v[:,2].max()
v[:,0]+=.000306
v[:,1]+=.00035
import bmesh
root=os.path.abspath('ResourceEdit/PlayerModel/HD')
os.makedirs(root+'/Texture',exist_ok=True)
def active(o):
 B.object.select_all(action='DESELECT');o.select_set(True);b.context.view_layer.objects.active=o
def log(*a):print(*a,flush=True)
s.frame_set(1);r.data.pose_position='REST'
ids=np.load('ResourceEdit/PlayerModel/Work/HDSource/regions.npy')
# Ease each forearm into the narrower existing glove opening.
u=np.clip((abs(v[:,0])-.435)/.13,0,1);u=u*u*(3-2*u)
v[:,1]-=.013*u;v[:,2]-=.005*u
q.matrix_world=Matrix.Identity(4);m.vertices.foreach_set('co',v.astype('f').ravel())
m.attributes.new('MeshyPart','INT','POINT').data.foreach_set('value',ids)
m.update()
mat=m.materials[0];mat.name='MechanicHD'
for l in mat.node_tree.links:
 if l.from_node.type!='TEX_IMAGE':continue
 file={'Base Color':'Cloth','Color':'normal','Roughness':'roughness','Metallic':'metallic'}[l.to_socket.name]
 im=b.data.images.load(root+'/Texture/'+file+'.png')
 if file!='Cloth':im.colorspace_settings.name='Non-Color'
 l.from_node.image=im
for a in ref.data.materials:
 for node in a.node_tree.nodes:
  if node.type=='TEX_IMAGE':
   if node.image.name in ('Base.png','GloveHem.png'):node.image=b.data.images.load(root+'/Texture/'+node.image.name)
   else:node.image.filepath=os.path.abspath('ResourceEdit/PlayerModel/Texture/'+os.path.basename(node.image.filepath))
def cut(o,body):
 bm=bmesh.new();bm.from_mesh(o.data)
 for sign in [-1,1]:
  pos=sign*(.585 if body else .55)
  geom=[e for e in bm.edges if max(sign*a.co.x for a in e.verts)>.53]
  faces=set(f for e in geom for f in e.link_faces)
  verts=set(a for e in geom for a in e.verts)
  res=bmesh.ops.bisect_plane(bm,geom=list(verts)+geom+list(faces),plane_co=(pos,0,0),plane_no=(sign,0,0),dist=.000001,clear_outer=body)
 if not body:bmesh.ops.delete(bm,geom=[a for a in bm.verts if abs(a.co.x)<.54999],context='VERTS')
 for a in bm.verts:
  x=abs(a.co.x)
  if (body and x>.564) or (not body and x<.586):
   fac=1-.38*(min(1,(x-.564)/.021) if body else min(1,(.586-x)/.036))
   a.co.y=-.046+(a.co.y+.046)*fac;a.co.z=1.434+(a.co.z-1.434)*fac
 bm.normal_update();bm.to_mesh(o.data);bm.free();o.data.update()
ref.data.uv_layers.active.name=m.uv_layers.active.name;cut(q,True);log('body cut',len(m.polygons))
active(q)
for g in ref.vertex_groups:q.vertex_groups.new(name=g.name)
mod=q.modifiers.new('Transfer','DATA_TRANSFER');mod.object=ref;mod.use_vert_data=True;mod.data_types_verts={'VGROUP_WEIGHTS'};mod.vert_mapping='POLYINTERP_NEAREST';mod.layers_vgroup_select_src='ALL';mod.layers_vgroup_select_dst='NAME'
B.object.modifier_apply(modifier=mod.name)
log('transfer',len(m.vertices))
cut(ref,False)
# Skin by source part, prevent backpack vertices being dragged along by nearby upper arms.
bm=bmesh.new();bm.from_mesh(m);deform=bm.verts.layers.deform.active;parts=bm.verts.layers.int['MeshyPart']
groups={g.name:g.index for g in q.vertex_groups}
hair=[groups[k] for k in ['Ponytail','Ribbon']]
arm=[g.index for g in q.vertex_groups if 'Arm' in g.name]
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
for a in bm.verts:
 x,y,z=a.co;idx=a[parts];d=a[deform]
 if z>1.52 and idx==5:
  for k in list(d.keys()):
   if k in hair:continue
   if k!=groups['Head'] and z>1.59:
    d[groups['Head']]=d.get(groups['Head'],0)+d[k];del d[k]
 if idx==6 and y>.117 and z>1.07:
  for k in arm:
   if k in d:
    d[groups['Spine02']]=d.get(groups['Spine02'],0)+d[k];del d[k]
 if idx==1 and .54<z<1.01 and .012<y<.12 and abs(x)>.202:
  k=groups['LeftStrap' if x>0 else 'RightStrap']
  if d.get(k,0)>.15:
   amount=.48*smooth((1.01-z)/.22)*smooth((d[k]-.15)/.5)
   for j in d.keys():d[j]*=1-amount
   d[k]+=amount
bm.to_mesh(m);bm.free()
B.object.vertex_group_limit_total(group_select_mode='ALL',limit=4)
B.object.vertex_group_normalize_all(lock_active=False)
q.parent=r;q.matrix_parent_inverse=r.matrix_world.inverted()
q.modifiers.new('Rig','ARMATURE').object=r
ref.select_set(True);B.object.join()
q.name='Mechanic_HD';m=q.data
log('joined',len(m.polygons),len(m.uv_layers),len(m.materials),[l.name for l in m.uv_layers])
for key in ['KomaWake','Totta']:
 with b.data.libraries.load(os.path.abspath('ResourceEdit/PlayerModel/Animation/'+key+'.blend')) as (src,dst):dst.actions=[key]
for a in b.data.actions:a.use_fake_user=True
r.data.pose_position='POSE'
s.frame_set(1)
b.context.preferences.filepaths.save_version=0
B.wm.save_as_mainfile(filepath=root+'/RigHD.blend',relative_remap=True)

