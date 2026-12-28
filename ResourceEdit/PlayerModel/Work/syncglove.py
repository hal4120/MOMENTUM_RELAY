import bpy as b,os
path=os.path.abspath('ResourceEdit/PlayerModel/Animation/KomaWake.blend')
b.ops.wm.open_mainfile(filepath=path)
q=next(o for o in b.context.scene.objects if o.type=='MESH')
with b.data.libraries.load(os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'),relative=True) as (src,dst):
 dst.meshes=[q.data.name]
new=dst.meshes[0]
assert len(new.vertices)==len(q.data.vertices) and len(new.materials)==2
for mat in new.materials:
 for node in mat.node_tree.nodes:
  if node.type=='TEX_IMAGE':
   node.image.filepath='//../Texture/'+os.path.basename(node.image.filepath)
   assert os.path.isfile(b.path.abspath(node.image.filepath))
q.data=new
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=path)
