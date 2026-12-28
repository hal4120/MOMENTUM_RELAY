import bpy as b, numpy as np,os,glob,math
from mathutils import Vector
B=b.ops
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene
rig=next(q for q in s.objects if q.type=='ARMATURE')
q=next(o for o in s.objects if o.type=='MESH')
def play(a):
 rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
def active(o):
 B.object.select_all(action='DESELECT');b.context.view_layer.objects.active=o;o.select_set(True)
def export(key=None):
 active(rig)
 if not key:q.select_set(True)
 path='Animation/'+key if key else 'PlayerModel'
 B.export_scene.fbx(filepath=os.path.abspath('ResourceEdit/PlayerModel/'+path+'.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=bool(key),bake_anim_use_nla_strips=False,bake_anim_use_all_actions=False,bake_anim_simplify_factor=0,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL')
from mathutils import Quaternion
a=b.data.actions['Idle'].copy();a.name='Totta';a.use_fake_user=True;play(a)
s.frame_start=1;s.frame_end=96
def pulse(f,a,h,c):
 t=max(0,min(1,(f-a)/(h-a) if f<h else (c-f)/(c-h)))
 return t*t*(3-2*t)
for f in range(1,97):
 s.frame_set(f)
 lift=pulse(f,4,45,95);hit=pulse(f,34,56,80);fold=pulse(f,6,34,51)+.58*pulse(f,63,78,95)
 for name,rx,ry in [('RightUpLeg',-1.06*lift-.4*hit,.13*lift),('RightLeg',1.18*fold+.21*lift,0),('RightFoot',-.27*hit,0),('Spine',.19*lift,0),('RightArm',.44*lift,.38*lift),('LeftArm',-.51*lift,-.28*lift),('RightStrap',.28*lift,0),('Ponytail',.12*fold,0)]:
  p=rig.pose.bones[name];rot=(rig.matrix_world@p.matrix).to_quaternion().inverted()
  p.rotation_quaternion=p.rotation_quaternion@Quaternion(rot@Vector((1,0,0)),rx)@Quaternion(rot@Vector((0,1,0)),ry)
  p.keyframe_insert('rotation_quaternion',frame=f,group=name)
for fc in a.layers[0].strips[0].channelbags[0].fcurves:
 for i in reversed(range(len(fc.keyframe_points))):
  if fc.keyframe_points[i].co.x>96:fc.keyframe_points.remove(fc.keyframe_points[i],fast=True)
 fc.update()
s.frame_set(1);export('Totta')
b.context.preferences.filepaths.save_version=0
B.wm.save_as_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/Animation/Totta.blend'),relative_remap=True)
