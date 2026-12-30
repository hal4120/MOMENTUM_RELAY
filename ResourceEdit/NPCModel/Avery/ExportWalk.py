import bpy as b, os
d=os.path.abspath(os.path.join(os.path.dirname(__file__),'Export/Walk'))
os.makedirs(d,exist_ok=True)
b.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(os.path.dirname(__file__),'AveryIdle.blend')))
s=b.context.scene
s.frame_end=121
s.frame_set(1)
body=b.data.objects['Mesh_0']
from math import sin,cos,pi,acos,atan2
from mathutils import Matrix,Vector
from pathlib import Path
import numpy as np
r=body.parent
bones=r.pose.bones
rest={p.name:p.matrix_basis.copy() for p in bones}
r.animation_data_clear()
s.frame_end=33
# 一歩はモデル座標で0.48。接地中の足首は移動量と同じだけ後ろに送る。
def rotate(p,axis,t):
 p.rotation_quaternion=p.rotation_quaternion @ __import__('mathutils').Quaternion(p.matrix.to_3x3().inverted() @ Vector(axis),t)
 b.context.view_layer.update()
def shift(p,v):
 p.location+=p.bone.matrix_local.to_3x3().inverted() @ Vector(v)
 b.context.view_layer.update()
for f in range(1,34):
 s.frame_set(f)
 for p in bones:p.matrix_basis=rest[p.name]
 b.context.view_layer.update()
 t=(f-1)%32/32
 phase=2*pi*t
 shift(bones['Root'],(.029*sin(phase),0,-.034-.016*cos(phase*2)))
 rotate(bones['Chest'],(0,0,1),.075*cos(phase))
 rotate(bones['Head'],(0,0,1),-.064*cos(phase))
 for side,i in [('.L',1),('.R',-1)]:
  u=(t+(0 if i==1 else .5))%1
  v=max(0,2*u-1)
  swing=sin(v*pi)**2
  y=.96*(u-.25) if u<=.5 else .24*cos(pi*v)
  thigh,shin,foot=[bones[n+side] for n in ('Thigh','Shin','Foot')]
  dz=thigh.head.z-(.131+.083*swing)
  l1=thigh.length;l2=shin.length
  knee=acos(min(1,(dz*dz+y*y-l1*l1-l2*l2)/(2*l1*l2)))
  hip=atan2(y,dz)-atan2(l2*sin(knee),l1+l2*cos(knee))
  rotate(thigh,(1,0,0),hip)
  rotate(shin,(1,0,0),knee)
  rotate(foot,(1,0,0),-hip-knee+.17*swing*cos(pi*v))
  rotate(bones['UpperArm'+side],(1,0,0),.27*i*cos(phase)-.05)
  rotate(bones['Forearm'+side],(1,0,0),-.09+.07*i*cos(phase))
 for p in bones:
  p.keyframe_insert(data_path='rotation_quaternion',frame=f)
  p.keyframe_insert(data_path='location',frame=f)
 me=body.evaluated_get(b.context.evaluated_depsgraph_get()).data
 a=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',a);a=a.reshape(-1,3)
 if f==1:first=a
 if f==33:assert np.allclose(a,first,atol=.0001)
 print('STEP',f,round(float(a[:,2].min()),4))
s.frame_set(1)
r.animation_data.action.name='AveryWalk'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=d+'/AveryWalk.blend',compress=True)

b.ops.object.select_all(action='DESELECT')
for iris in [a for a in s.objects if a.name.startswith('Iris.')]:
 low=min(v.co.z for v in iris.data.vertices)
 span=max(v.co.z for v in iris.data.vertices)-low
 uv=iris.data.uv_layers.new(name='UVMap')
 for loop in iris.data.loops:
  z=iris.data.vertices[loop.vertex_index].co.z
  uv.data[loop.index].uv=(.5,max(.01,min(.99,(z-low)/span)))
 if iris.name=='Iris.R':
  iris.select_set(True);b.context.view_layer.objects.active=iris
  mat=iris.active_material;tree=mat.node_tree
  eye=b.data.images.new('AveryIris',64,256,alpha=False)
  tex=tree.nodes.new('ShaderNodeTexImage');tex.image=eye;tree.nodes.active=tex
  col=iris.data.color_attributes['Honey']
  pix=[]
  for i in range(256):
   z=low+span*(i+.5)/256
   rgba=tuple(col.data[min(iris.data.vertices,key=lambda v:abs(v.co.z-z)).index].color)
   pix.extend(rgba*64)
  eye.pixels[:]=pix;eye.filepath_raw=d+'/AveryIris.png';eye.file_format='PNG';eye.save()
  tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs[0])
  iris.select_set(False)
body.select_set(True)
b.context.view_layer.objects.active=body
m=body.active_material
t=m.node_tree
im=b.data.images.new('AveryColor',2048,2048,alpha=False)
node=t.nodes.new('ShaderNodeTexImage')
node.image=im
t.nodes.active=node
s.render.engine='CYCLES'
s.cycles.samples=1
b.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},margin=8)
im.filepath_raw=d+'/AveryColor.png'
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
b.ops.export_scene.fbx(filepath=d+'/AveryWalk.fbx',use_selection=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL',colors_type='NONE')


