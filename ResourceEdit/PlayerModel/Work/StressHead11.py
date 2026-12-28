import bpy as b,os,numpy as np
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R11')
b.ops.wm.open_mainfile(filepath=root+'/Mechanic11.blend')
S=b.context.scene;ctrl=b.data.objects['Performance']
m=b.data.objects['Head | Face and cranium'].data
f=np.array([list(p.vertices) for p in m.polygons if len(p.vertices)==4])
ks=m.shape_keys.key_blocks
p=np.array([a.co[:] for a in ks[0].data]);diff=np.array([np.array([a.co[:] for a in k.data])-p for k in list(ks)[1:]])
def normals(a):return np.cross(a[f[:,2]]-a[f[:,0]],a[f[:,3]]-a[f[:,1]])
ref=normals(p)
rng=np.random.default_rng(911)
bad=[];worst=0
from itertools import product
levels=[(0,.5,1)]*4+[(-1,0,1)]*2
cases=list(product(*levels))
for i in range(512+len(cases)):
 for k in ctrl.keys():
  lo=-1 if k.startswith(('Look','Brow','Corner')) else 0
  ctrl[k]=float(rng.choice([lo,1]) if i<256 else rng.uniform(lo,1))
 if i>=512:
  for k,v in zip(['Smile','Jaw','LipSeal','Round','Corner.L','Corner.R'],cases[i-512]):ctrl[k]=float(v)
 ctrl.update_tag();b.context.view_layer.update()
 A=p+np.einsum('i,ijk->jk',[k.value for k in list(ks)[1:]],diff)
 a=(normals(A)*ref).sum(axis=1)/(ref*ref).sum(axis=1)
 bad.append((a<=0).sum())
 if bad[-1]>worst:
  worst=bad[-1];print('worst',i,worst,dict(ctrl.items()),p[f[a<=0,0]][:4])
print(len(bad),'reversed cases',np.count_nonzero(bad),'max',max(bad))

