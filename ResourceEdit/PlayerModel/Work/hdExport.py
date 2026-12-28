import bpy as b,os,math,numpy as np
from mathutils import Vector,Quaternion
root=os.path.abspath('ResourceEdit/PlayerModel/HD')
B=b.ops;B.wm.open_mainfile(filepath=root+'/RigHD.blend')
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');q=next(o for o in s.objects if o.type=='MESH');m=q.data
def log(*args):print(*args,flush=True)
for mat in m.materials:
 for node in mat.node_tree.nodes:
  if node.type!='TEX_IMAGE':continue
  im=node.image
  if not os.path.isfile(im.filepath):
   file=im.name.split('.')[0].capitalize()+'.png'
   im=b.data.images.load(os.path.abspath('ResourceEdit/PlayerModel/Texture/'+file));im.colorspace_settings.name='Non-Color';node.image=im
  im.filepath=b.path.relpath(im.filepath)
  log(mat.name,im.filepath)
s.frame_start=1;s.frame_end=97;s.render.fps=60
r.animation_data.action=b.data.actions['Idle'];r.animation_data.action_slot=r.animation_data.action.slots[0]
s.frame_end=int(r.animation_data.action.frame_range[1])
s.frame_set(1)
B.object.select_all(action='DESELECT');b.context.view_layer.objects.active=r;r.select_set(True);q.select_set(True)
b.context.preferences.filepaths.save_version=0
B.wm.save_as_mainfile(filepath=root+'/PlayerHD.blend',relative_remap=True)
for mat in m.materials:
 for l in list(mat.node_tree.links):
  if l.to_socket.name=='Normal':mat.node_tree.links.remove(l)
r.data.pose_position='REST'
B.export_scene.fbx(filepath=root+'/PlayerHD.fbx',use_selection=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL')
