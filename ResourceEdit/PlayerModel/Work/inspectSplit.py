import bpy as b,os
from mathutils import Vector
b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
def info(q):
 a=[q.matrix_world@Vector(c) for c in q.bound_box]
 print(q.name,len(q.data.loop_triangles),len(q.data.uv_layers),len(q.data.materials),len(q.data.color_attributes),*[tuple(round(fn(v[i] for v in a),3) for i in range(3)) for fn in [min,max]])
for q in b.context.scene.objects:
 if q.type=='MESH':info(q)
import numpy as np
from mathutils.bvhtree import BVHTree
ref=next(q for q in b.context.scene.objects if q.type=='MESH')
def coords(q):
 a=np.empty(len(q.data.vertices)*3,dtype='f');q.data.vertices.foreach_get('co',a);return a.reshape(-1,3)@np.array(q.matrix_world)[:3,:3].T+np.array(q.matrix_world)[:3,3]
v=coords(ref);print('rest',v.min(0),v.max(0))
tree=BVHTree.FromPolygons(v.tolist(),[tuple(f.vertices) for f in ref.data.polygons],all_triangles=True)
old=set(b.data.objects);ims=set(b.data.images)
b.ops.import_scene.fbx(filepath='C:/Users/PC_User/Downloads/Meshy_AI_Adventure_Mechanic_20261227_part-segmentation_split.fbx',use_image_search=False)
qs=sorted([q for q in b.data.objects if q not in old and q.type=='MESH'],key=lambda q:-len(q.data.polygons))
print('parts',len(qs),'tri',sum(len(q.data.loop_triangles) for q in qs),'uv',sum(bool(q.data.uv_layers) for q in qs),'images',len(set(b.data.images)-ims),'rig',sum(q.type=='ARMATURE' for q in set(b.data.objects)-old))

allv=np.vstack([coords(q) for q in qs])
scale=np.ptp(v[:,2])/np.ptp(allv[:,2])
offset=(v.max(0)+v.min(0)-scale*(allv.max(0)+allv.min(0)))/2
print(scale,offset)
for q in qs:
 c=q.data.color_attributes[0];a=np.empty(len(c.data)*4,dtype='f');c.data.foreach_get('color',a)
 w=coords(q)[::50]*scale+offset
 print(q.name,len(np.unique(a.reshape(-1,4)[::50],axis=0)),a[:4],np.percentile([tree.find_nearest(p)[3]*1000 for p in w],[50,90,99]).round(1))

