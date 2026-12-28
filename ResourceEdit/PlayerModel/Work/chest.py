import bpy as b,os,math,numpy as np
from mathutils import Vector,Quaternion
root=os.path.abspath('ResourceEdit/PlayerModel/HD')
B=b.ops;B.wm.open_mainfile(filepath=root+'/RigHD.blend')
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');q=next(o for o in s.objects if o.type=='MESH');m=q.data
def log(*args):print(*args,flush=True)
from math import pi,sin,cos
from mathutils.bvhtree import BVHTree
r.data.pose_position='REST'
b.context.view_layer.update()
verts=[];faces=[];swatches=[];weights=[]
# Pick flat ochre and charcoal texels on existing atlases for the trim.
im=next(n.image for n in m.materials[0].node_tree.nodes if n.type=='TEX_IMAGE' and 'Cloth' in n.image.filepath)
pixels=np.empty(len(im.pixels),dtype='f');im.pixels.foreach_get(pixels)
colors=pixels.reshape(im.size[1],im.size[0],4)[:,:,:3]**(1/2.2)*255
def sample(c):
 score=((colors-np.array(c))**2).sum(2)
 cost=sum(np.roll(score,(i,j),(0,1)) for i in [-2,0,2] for j in [-2,0,2])
 y,x=np.unravel_index(cost.argmin(),cost.shape)
 return (0,(float(x)+.5)/im.size[0],(float(y)+.5)/im.size[1])
gold=sample([212,162,80]);linen=sample([183,160,124]);leather=(2,.11,.5)
def bridge(a,b,n,sw):
 for k in range(n):
  j=(k+1)%n;faces.append((a+k,a+j,b+j,b+k));swatches.append(sw)
def add(p,wt):
 verts.append(tuple(p));weights.append(wt)
def tube(points,radius,sw,loop=False):
 n=8;start=len(verts)
 for i,(p,wt) in enumerate(points):
  t=(points[(i+1)%len(points) if loop else min(i+1,len(points)-1)][0]-points[i-1 if loop else max(0,i-1)][0]).normalized()
  u=t.cross(Vector((1,0,0))).normalized();v=t.cross(u)
  a=len(verts)
  for j in range(n):
   ang=2*pi*j/n;add(p+radius*(cos(ang)*u+sin(ang)*v),wt)
  if i:bridge(a-n,a,n,sw)
 if loop:bridge(a,start,n,sw)
 else:
  faces.extend([tuple(range(start+n-1,start-1,-1)),tuple(range(a,a+n))]);swatches.extend([sw,sw])
xyz=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',xyz);xyz=xyz.reshape(-1,3)
mask=(xyz[:,2]>1.04)&(xyz[:,2]<1.56)&(abs(xyz[:,0])<.25)
ix=np.flatnonzero(mask);remap=np.full(len(mask),-1,dtype=int);remap[ix]=np.arange(len(ix))
ff=[f.index for f in m.polygons if mask[f.vertices[0]] and all(mask[i] for i in f.vertices)]
polys=[tuple(remap[list(m.polygons[i].vertices)]) for i in ff]
uvs=[m.uv_layers.active.data[m.polygons[i].loop_start].uv.copy() for i in ff]
tree=BVHTree.FromPolygons(xyz[ix].tolist(),polys,all_triangles=True)
for z in np.arange(1.49,1.095,-.01):
 row=''
 for x in np.arange(-.17,.171,.004):
  p,no,f,d=tree.ray_cast((x,-.45,z),(0,1,0))
  if p is None:row+=' ';continue
  a=tree # use face uv
  uv=uvs[f];red,g,blue=colors[int(uv.y*2048)%2048,int(uv.x*2048)%2048]
  row+=('Y' if red>145 and red>blue*1.5 else '#' if red<90 else '.' if blue>160 else 'x')
 print(round(float(z),2),row)

