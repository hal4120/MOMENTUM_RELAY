import bpy as b,numpy as np,os
def read(n):
 b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R0%d/Portrait0%d.blend'%(n,n)))
 return {o.name:np.array([[v.co[:] for v in k.data] for k in o.data.shape_keys.key_blocks]) for o in b.context.scene.objects if o.type=='MESH' and o.data.shape_keys}
a=read(3);d=read(5)
for n in a:
 if n=='Face | Quad flow':
  x,y,z=a[n][0].T
  print(np.max(abs(a[n]-d[n])[(a[n][:,:,2]<1.625)|(abs(a[n][:,:,0])>.0161)]))
 else:assert np.array_equal(a[n],d[n])
print('Matched outside nose',list(a))

