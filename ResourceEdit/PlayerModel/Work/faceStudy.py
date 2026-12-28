import bpy as b,numpy as np,os
b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/HD/PlayerHD.blend'))
m=next(o.data for o in b.context.scene.objects if o.type=='MESH')
def arr(data,name,n,t='f'):
 a=np.empty(len(data)*n,dtype=t);data.foreach_get(name,a);return a.reshape(-1,n)
v=arr(m.vertices,'co',3);i=arr(m.loops,'vertex_index',1,'i').ravel()
uv=arr(m.uv_layers.active.data,'uv',2)
im=b.data.images.load(os.path.abspath('ResourceEdit/PlayerModel/HD/Texture/Cloth.png'))
w,h=im.size[:];pix=np.empty(w*h*4,'f');im.pixels.foreach_get(pix)
p=v[i];a=(abs(p[:,0])<.115)&(p[:,2]>1.52)&(p[:,1]<0)
p=p[a];u=uv[a];col=pix.reshape(h,w,4)[(u[:,1]*h).astype(int)%h,(u[:,0]*w).astype(int)%w]
np.savez('ResourceEdit/PlayerModel/Work/facePts.npz',p=p,c=col)
print(p.min(0),p.max(0),len(p))
