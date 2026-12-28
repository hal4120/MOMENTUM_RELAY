import bpy as b,os,math
from mathutils import Vector as V, Matrix as M,Quaternion as Q
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');p=r.pose.bones
q=next(o for o in s.objects if o.type=='MESH')
m=q.data
assert m.materials[1].name.startswith("GloveHem")
uv=m.uv_layers.active.data
changed=[0,0]
for f in m.polygons:
 x,y,z=f.center
 if abs(x)<.646 or abs(z-1.43)>.1:continue
 # Keep the raised brass badge and wrist hardware on the original atlas.
 if z>1.463 and .656<abs(x)<.742 and -.073<y<-.016:continue
 if f.material_index==0:
  f.material_index=1
  changed[int(x>0)]+=1
  for i in f.loop_indices:uv[i].uv=(.04,.5)
 else:
  for i in f.loop_indices:
   u=uv[i].uv.x
   if u<.39:uv[i].uv.x=.04+.35*(u/.39)**3
print(changed)
assert min(changed)>500
for node in m.materials[1].node_tree.nodes:
 if node.type=='TEX_IMAGE':node.image.filepath='//Texture/GloveHem.png'
b.context.preferences.filepaths.save_version=0
B.wm.save_as_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'),relative_remap=True)
for l in list(q.data.materials[0].node_tree.links):
 if l.to_socket.name=='Normal':q.data.materials[0].node_tree.links.remove(l)
r.data.pose_position='REST'
B.object.select_all(action='DESELECT');b.context.view_layer.objects.active=r;r.select_set(True);q.select_set(True)
B.export_scene.fbx(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL')
