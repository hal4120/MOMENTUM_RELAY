import bpy as b, os
d=os.path.abspath(os.path.join(os.path.dirname(__file__),'Export'))
os.makedirs(d,exist_ok=True)
s=b.context.scene
s.frame_end=121
s.frame_set(1)
body=b.data.objects['Mesh_0']
b.ops.object.select_all(action='DESELECT')
body.select_set(True)
b.context.view_layer.objects.active=body
m=body.active_material
t=m.node_tree
im=b.data.images.new('GrocerColor',2048,2048,alpha=False)
node=t.nodes.new('ShaderNodeTexImage')
node.image=im
t.nodes.active=node
s.render.engine='CYCLES'
s.cycles.samples=1
b.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},margin=8)
im.filepath_raw=d+'/GrocerColor.png'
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
b.ops.export_scene.fbx(filepath=d+'/Grocer.fbx',use_selection=True,add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL',colors_type='NONE')
