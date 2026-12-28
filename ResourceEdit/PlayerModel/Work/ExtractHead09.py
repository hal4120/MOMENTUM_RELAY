import bpy as b,numpy as np,os,math
from math import sin,cos,pi,sqrt,exp
from mathutils import Vector
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/HD/PlayerHD.blend'))
S=b.context.scene;q=next(o for o in S.objects if o.type=='MESH');m=q.data
def arr(data,name,n,t='f'):
 a=np.empty(len(data)*n,dtype=t);data.foreach_get(name,a);return a.reshape(-1,n)
v=arr(m.vertices,'co',3)*1000;i=arr(m.loops,'vertex_index',1,'i').ravel()
part=arr(m.attributes['MeshyPart'].data,'value',1,'i').ravel()
uv=arr(m.uv_layers.active.data,'uv',2)
im=b.data.images.load(os.path.abspath('ResourceEdit/PlayerModel/HD/Texture/Cloth.png'))
w,h=im.size[:];pix=np.empty(w*h*4,'f');im.pixels.foreach_get(pix)
# Extract HD head with original UV seams.
start=arr(m.polygons,'loop_start',1,'i').ravel()
counts=arr(m.polygons,'loop_total',1,'i').ravel()
idx=np.where((part[i[start]]==5)&(v[i[start],2]>1545))[0]
loops=np.concatenate([np.arange(start[j],start[j]+counts[j]) for j in idx])
vid,inv=np.unique(i[loops],return_inverse=True);v=v[vid];uv=uv[loops]
faces=np.split(inv,np.cumsum(counts[idx])[:-1])
col=pix.reshape(h,w,4)[(uv[:,1]*h).astype(int)%h,(uv[:,0]*w).astype(int)%w,:3]
vc=np.zeros_like(v);vc[inv]=col
np.savez('ResourceEdit/PlayerModel/Work/Head09Source.npz',v=v,uv=uv,vc=vc,inv=inv,count=counts[idx])
