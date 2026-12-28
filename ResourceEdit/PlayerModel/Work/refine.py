import bpy as b,os,math
from mathutils import Vector as V, Matrix as M,Quaternion as Q
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');p=r.pose.bones
import bmesh
from mathutils import Vector
q=next(o for o in s.objects if o.type=='MESH')
assert len(q.data.polygons)==100000, 'Expected original 100k mesh'
m=bmesh.new();m.from_mesh(q.data)
# Refine both hands, then soften the new edges with a tapered Laplacian pass.
for start in [.656,.782]:
 edges=[e for e in m.edges if all(abs(v.co.x)>start for v in e.verts)]
 bmesh.ops.subdivide_edges(m,edges=edges,cuts=1,use_grid_fill=True)
 verts=[v for v in m.verts if abs(v.co.x)>start]
 for strength in [.68,.56,-.32,.48]:
  coords=[v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges),Vector())/len(v.link_edges),strength*min(1,(abs(v.co.x)-start)/.024)) for v in verts]
  for v,c in zip(verts,coords):v.co=c
 print(len(m.verts),len(m.faces))
bmesh.ops.triangulate(m,faces=[f for f in m.faces if len(f.verts)>3])
assert all(e.is_manifold for e in m.edges)
m.normal_update();m.to_mesh(q.data);m.free();q.data.update()
print(len(q.data.polygons),sum(not v.groups for v in q.data.vertices))
b.context.preferences.filepaths.save_version=0
B.wm.save_as_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
rig=r
for nt in [q.data.materials[0].node_tree]:
 for l in list(nt.links):
  if l.to_socket.name=='Normal':nt.links.remove(l)
rig.data.pose_position='REST'
B.object.select_all(action='DESELECT');b.context.view_layer.objects.active=rig;rig.select_set(True);q.select_set(True)
B.export_scene.fbx(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL')

