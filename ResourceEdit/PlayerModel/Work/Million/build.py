import bpy as b,os,math
from mathutils import Vector as V, Matrix as M,Quaternion as Q
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');p=r.pose.bones
q=next(o for o in s.objects if o.type=='MESH')
m=q.data
import bmesh
bm=bmesh.new();bm.from_mesh(m)
assert len(bm.faces)==128332
bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=1,use_grid_fill=True)
edges=sorted(bm.edges,key=lambda e:e.calc_length(),reverse=True)[:(1000000-len(bm.faces))//2]
bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3])
bm.normal_update();bm.to_mesh(m);bm.free();m.update()
print('triangles',len(m.polygons),'verts',len(m.vertices))
assert len(m.polygons)==1000000
for l in list(q.data.materials[0].node_tree.links):
 if l.to_socket.name=='Normal':q.data.materials[0].node_tree.links.remove(l)
r.data.pose_position='REST'
B.object.select_all(action='DESELECT');b.context.view_layer.objects.active=r;r.select_set(True);q.select_set(True)
B.export_scene.fbx(filepath=os.path.abspath('ResourceEdit/PlayerModel/Work/Million/PlayerModel.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL')

