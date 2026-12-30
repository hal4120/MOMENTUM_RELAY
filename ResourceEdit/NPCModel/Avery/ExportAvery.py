import bpy as b, os
d=os.path.abspath(os.path.join(os.path.dirname(__file__),'Export'))
os.makedirs(d,exist_ok=True)
b.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(os.path.dirname(__file__),'AveryIdle.blend')))
s=b.context.scene
s.frame_end=121
s.frame_set(1)
body=b.data.objects['Mesh_0']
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
b.ops.export_scene.fbx(filepath=d+'/Avery.fbx',use_selection=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL',colors_type='NONE')


