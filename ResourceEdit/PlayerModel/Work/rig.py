import bpy as b, numpy as np,os,glob,math
from mathutils import Vector
B=b.ops
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene
rig=next(q for q in s.objects if q.type=='ARMATURE')
q=next(o for o in s.objects if o.type=='MESH')
nt=q.data.materials[0].node_tree
for l in list(nt.links):
 if l.to_socket.name=='Normal':nt.links.remove(l)
def play(a):
 rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
def active(o):
 B.object.select_all(action='DESELECT');b.context.view_layer.objects.active=o;o.select_set(True)
def export(key=None):
 active(rig)
 if not key:q.select_set(True)
 path='Animation/'+key if key else 'PlayerModel'
 B.export_scene.fbx(filepath=os.path.abspath('ResourceEdit/PlayerModel/'+path+'.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=bool(key),bake_anim_use_nla_strips=False,bake_anim_use_all_actions=False,bake_anim_simplify_factor=0,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL')
rig.animation_data_create()
rig.data.pose_position='REST'
export()
rig.data.pose_position='POSE'
play(b.data.actions['AirFlail']);s.frame_start=1;s.frame_end=97;s.frame_set(1)
b.context.preferences.filepaths.save_version=0
B.wm.save_as_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/Animation/AirFlail.blend'),relative_remap=True)

