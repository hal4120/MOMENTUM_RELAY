import bpy as b,numpy as np,os
b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/HD/PlayerHD.blend'))
q=next(o for o in b.context.scene.objects if o.type=='MESH');r=q.parent
print(q.name,r.name,r.matrix_world,[a.name for a in b.data.actions])
print([(x.name,tuple(round(y,3) for y in x.head_local)) for x in r.data.bones if 'Hand' not in x.name])
m=q.data
v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
ids=np.empty(len(v),'i');m.attributes['MeshyPart'].data.foreach_get('value',ids)
for i in np.unique(ids):
 p=v[ids==i];print(i,len(p),p.min(0).round(3),p.max(0).round(3))
print([(im.name,im.filepath) for im in b.data.images if im.type=='IMAGE'][:12])
