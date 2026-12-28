import bpy as b,os,math
from mathutils import Vector as V, Matrix as M,Quaternion as Q
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');p=r.pose.bones
q=next(o for o in s.objects if o.type=='MESH')
coords=[u.uv[:] for u in q.data.uv_layers.active.data]
idx=[f.material_index for f in q.data.polygons]
path=os.path.abspath('ResourceEdit/PlayerModel/Animation/KomaWake.blend')
B.wm.open_mainfile(filepath=path)
q=next(o for o in b.context.scene.objects if o.type=='MESH')
assert len(q.data.polygons)==len(idx) and q.data.materials[1].name.startswith('GloveHem')
for f,i in zip(q.data.polygons,idx):f.material_index=i
for u,c in zip(q.data.uv_layers.active.data,coords):u.uv=c
b.context.preferences.filepaths.save_version=0
B.wm.save_as_mainfile(filepath=path)
