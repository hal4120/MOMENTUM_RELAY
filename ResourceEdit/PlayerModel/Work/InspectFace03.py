import bpy as b,os,numpy as np
from mathutils.bvhtree import BVHTree
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R03')
b.ops.wm.open_mainfile(filepath=root+'/Portrait03.blend')
S=b.context.scene;o=b.data.objects['Face | Quad flow'];m=o.data
f=[tuple(p.vertices) for p in m.polygons]
def intersections(tree):
 return [(i,j) for i,j in tree.overlap(tree) if i<j and set(f[i]).isdisjoint(f[j])]
uv=[(*a.uv,0) for a in m.uv_layers.active.data]
vs=[None]*len(m.vertices)
for l in m.loops:vs[l.vertex_index]=uv[l.index]
print('UV overlaps',len(intersections(BVHTree.FromPolygons(vs,f))))
counts=[]
for i in range(1,101):
 S.frame_set(i)
 dep=b.context.evaluated_depsgraph_get()
 o.modifiers[0].show_viewport=False
 dep.update()
 me=o.evaluated_get(dep).data
 counts.append(len(intersections(BVHTree.FromPolygons([v.co[:] for v in me.vertices],f))))
print('Max intersections',max(counts))
open(root+'/Intersections.csv','w').write('frame,intersections\\n'.replace('\\n',chr(10))+chr(10).join(str(i+1)+','+str(c) for i,c in enumerate(counts)))

