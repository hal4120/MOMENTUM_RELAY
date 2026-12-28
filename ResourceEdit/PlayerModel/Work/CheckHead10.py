import bpy as b,os,bmesh,numpy as np
b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R10/Mechanic10.blend'))
S=b.context.scene
ctrl=b.data.objects['Performance'];print(list(ctrl.keys()))
o=b.data.objects['Head | Face and cranium'];m=o.data
bm=bmesh.new();bm.from_mesh(m);print('boundary edges',sum(x.is_boundary for x in bm.edges),'noncontig',sum(not x.is_contiguous and not x.is_boundary for x in bm.edges))
f=np.array([list(p.vertices) for p in m.polygons if len(p.vertices)==4])
ks=m.shape_keys.key_blocks
p=np.array([a.co[:] for a in ks[0].data]);diff=[np.array([a.co[:] for a in k.data])-p for k in list(ks)[1:]]
def normals(a):return np.cross(a[f[:,2]]-a[f[:,0]],a[f[:,3]]-a[f[:,1]])
ref=normals(p)
bad=[]
for i in ctrl.keys():
 ctrl[i]=1.;ctrl.update_tag();b.context.view_layer.update()
 print(i,[ (k.name,round(k.value,2)) for k in ks if k.value])
 ctrl[i]=0.
 A=p+sum(k.value*d for k,d in zip(list(ks)[1:],diff))
 bad.append(((normals(A)*ref).sum(axis=1)<=0).sum())
print('max reversed',max(bad),'quads',len(f))

