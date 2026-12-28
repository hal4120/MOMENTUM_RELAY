import bpy as b,os
from mathutils.bvhtree import BVHTree
b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/Animation/KomaWake.blend'))
s=b.context.scene
q=next(o for o in s.objects if o.type=='MESH')
for f in [135,164,176,184,202,227]:
 s.frame_set(f)
 obj=q.evaluated_get(b.context.evaluated_depsgraph_get())
 m=obj.data
 faces=[tuple(a.vertices) for a in m.polygons if all(q.data.vertices[i].co.x<-.63 for i in a.vertices)]
 tree=BVHTree.FromPolygons([v.co for v in m.vertices],faces,all_triangles=True)
 hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i]).intersection(faces[j])]
 print(f,len(hits))

