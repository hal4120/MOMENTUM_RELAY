import bpy as b, os
b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R12/Mechanic12.blend'))
for g in b.data.collections:
 print(g.name,len(g.objects),[o.name for o in g.objects][:8])
for o in b.context.scene.objects:
 if o.name.startswith(('Head |','Cornea','Iris','Sclera','Eye globe','Performance')):
  print(o.name,o.parent and o.parent.name,tuple(o.matrix_world.translation),tuple(o.dimensions),list(o.keys())[:25])
from mathutils import Vector as V
for o in b.context.scene.objects:
 if o.type=='MESH' and o.users_collection[0].name[:2] in ('01','02','03','04'):
  print(o.name,[m.name for m in o.data.materials], [tuple(round(i,3) for i in (o.matrix_world@V(o.bound_box[k]))) for k in (0,6)])
print([i.name for i in b.data.images][:20])
B=b.ops;S=b.context.scene;d=os.path.abspath("ResourceEdit/NPCModel/Grocer");import glob;B.import_scene.fbx(filepath=glob.glob(d+'/Source/*/*.fbx')[0])
o=next(o for o in S.objects if o.type=='MESH')
print(o.name,len(o.data.vertices),o.dimensions,[tuple(o.matrix_world@V(p)) for p in o.bound_box],flush=True)
print([i.name for i in b.data.images],flush=True)
for i in b.data.images:
 print(i.name,i.size[:],i.filepath)
 if not i.size[0]:
  i.filepath=glob.glob(d+'/Source/*/*texture_'+('metallic' if 'metal' in i.name else 'roughness')+'.png')[0];i.reload()
import numpy as np
o=max((a for a in S.objects if a.type=='MESH'),key=lambda a:len(a.data.vertices))
p=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',p);p=p.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T
for z in np.arange(.53,.73,.01):
 q=p[abs(p[:,2]-z)<.002];print(round(z,2),np.round(q.min(0)[:2],3),np.round(q.max(0)[:2],3))

