import bpy as b, os
d=os.path.abspath(os.path.join(os.path.dirname(__file__),'Export/Seated'))
os.makedirs(d,exist_ok=True)
b.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(os.path.dirname(__file__),'MarlowIdle.blend')))
s=b.context.scene
s.frame_end=121
s.frame_set(1)
body=b.data.objects['Mesh_0']
from pathlib import Path
from mathutils import Matrix
from math import radians
import numpy as np
# 元の待機・視線を残し、腰を座面に固定して脚と腕を曲げる
r=body.parent
bones=r.pose.bones
def rotate(p,axis,angle):
 m=p.matrix.copy()
 p.matrix=Matrix.Translation(p.head) @ Matrix.Rotation(radians(angle),4,axis) @ Matrix.Translation(-p.head) @ m
 b.context.view_layer.update()
def key(p):p.keyframe_insert(data_path='rotation_quaternion',frame=1)
hips=bones['Root']
hips.location=hips.bone.matrix_local.to_3x3().inverted() @ __import__('mathutils').Vector((0,-.008,-.266))
hips.keyframe_insert(data_path='location',frame=1)
b.context.view_layer.update()
for side,i in [('L',1),('R',-1)]:
 def joint(n,*angles):
  p=bones[n+'.'+side]
  for axis,angle in angles:rotate(p,axis,angle)
  key(p)
 joint('Thigh',('X',-78.2))
 joint('Shin',('X',78.2))
 joint('UpperArm',('X',-8),('Y',10*i))
 joint('Forearm',('X',-53),('Z',-24*i))
 joint('Hand',('X',22),('Z',-14*i))
# 既存のキーと干渉しないように固定姿勢を全フレームに反映
poses={p.name:p.matrix_basis.copy() for p in bones if p.name=='Root' or p.name.startswith(('Thigh','Shin','UpperArm','Forearm','Hand'))}
for f in range(1,122):
 s.frame_set(f)
 for n,m in poses.items():
  p=bones[n];p.matrix_basis=m
  p.keyframe_insert(data_path='location' if n=='Root' else 'rotation_quaternion',frame=f)
for f in [1,61,121]:
 s.frame_set(f)
 me=body.evaluated_get(b.context.evaluated_depsgraph_get()).data
 v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 print('SEAT',f,v.min(0),v.max(0),v[(abs(v[:,1])<.15)&(abs(v[:,0])<.2),2].min(),bones['Hand.L'].tail)
s.frame_set(1)
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=str(Path(d)/'MarlowSeated.blend'),compress=True)

b.ops.object.select_all(action='DESELECT')
for iris in [a for a in s.objects if a.name.startswith('Iris.')]:
 uv=iris.data.uv_layers.new(name='UVMap')
 for loop in iris.data.loops:
  z=iris.data.vertices[loop.vertex_index].co.z
  uv.data[loop.index].uv=(.5,max(.01,min(.99,(z-1.710)/.034)))
 if iris.name=='Iris.R':
  iris.select_set(True);b.context.view_layer.objects.active=iris
  mat=iris.active_material;tree=mat.node_tree
  eye=b.data.images.new('MarlowIris',64,256,alpha=False)
  tex=tree.nodes.new('ShaderNodeTexImage');tex.image=eye;tree.nodes.active=tex
  col=iris.data.color_attributes['Honey']
  pix=[]
  for i in range(256):
   z=1.710+.034*(i+.5)/256
   rgba=tuple(col.data[min(iris.data.vertices,key=lambda v:abs(v.co.z-z)).index].color)
   pix.extend(rgba*64)
  eye.pixels[:]=pix;eye.filepath_raw=d+'/MarlowIris.png';eye.file_format='PNG';eye.save()
  tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs[0])
  iris.select_set(False)
body.select_set(True)
b.context.view_layer.objects.active=body
m=body.active_material
t=m.node_tree
im=b.data.images.new('MarlowColor',2048,2048,alpha=False)
node=t.nodes.new('ShaderNodeTexImage')
node.image=im
t.nodes.active=node
s.render.engine='CYCLES'
s.cycles.samples=1
b.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},margin=8)
im.filepath_raw=d+'/MarlowColor.png'
im.file_format='PNG'
im.save()
bs=t.nodes.get('Principled BSDF')
for n in list(t.nodes):
 if n not in (bs,node) and n.type!='OUTPUT_MATERIAL': t.nodes.remove(n)
t.links.new(node.outputs[0],bs.inputs[0])
for o in s.objects:
 if o.type=='MESH': o.select_set(True)
b.ops.object.join()
body.parent.select_set(True)
print('HEIGHT',body.dimensions[:], 'ACTION',body.parent.animation_data.action.name)
b.ops.export_scene.fbx(filepath=d+'/MarlowSeated.fbx',use_selection=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL',colors_type='NONE')

