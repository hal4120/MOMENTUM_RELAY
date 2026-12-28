import bpy as b,os,math
from mathutils import Vector as V, Matrix as M,Quaternion as Q
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');p=r.pose.bones
import numpy as np
q=next(o for o in s.objects if o.type=='MESH')
m=q.data
for im in b.data.images:print(im.name,im.filepath)
im=next(im for im in b.data.images if 'base' in im.filepath.lower())
w,h=im.size
pix=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4)[:,:,:3]**(1/2.2)*255
uv=m.uv_layers.active.data
def col(l):
 u,v=uv[l].uv;return pix[int(v*h)%h,int(u*w)%w]
for side in [-1,1]:
 pts=np.array([f.center[:] for f in m.polygons if not f.material_index and .65<f.center.x*side<.76 and col(f.loop_start)[0]-col(f.loop_start)[2]>40])
 print(np.percentile(pts,[0,10,50,90,100],axis=0))
