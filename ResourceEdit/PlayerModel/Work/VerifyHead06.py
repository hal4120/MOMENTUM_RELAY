import bpy as b,os,bmesh,numpy as np
b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R06/Head06.blend'))
S=b.context.scene
for c in b.data.collections:print(c.name,[o.name for o in c.objects])
o=b.data.objects['Head | Face and cranium'];m=o.data
bm=bmesh.new();bm.from_mesh(m);print('boundary edges',sum(x.is_boundary for x in bm.edges),'noncontig',sum(not x.is_contiguous and not x.is_boundary for x in bm.edges))
f=np.array([list(p.vertices) for p in m.polygons if len(p.vertices)==4])
ks=m.shape_keys.key_blocks
p=np.array([a.co[:] for a in ks[0].data]);diff=[np.array([a.co[:] for a in k.data])-p for k in list(ks)[1:]]
def normals(a):return np.cross(a[f[:,2]]-a[f[:,0]],a[f[:,3]]-a[f[:,1]])
ref=normals(p)
bad=[]
for i in range(1,101):
 S.frame_set(i)
 A=p+sum(k.value*d for k,d in zip(list(ks)[1:],diff))
 bad.append(((normals(A)*ref).sum(axis=1)<=0).sum())
print('max reversed',max(bad),'quads',len(f))

