import bpy as b,os,math,numpy as np
from mathutils import Vector,Quaternion
root=os.path.abspath('ResourceEdit/PlayerModel/HD')
B=b.ops;B.wm.open_mainfile(filepath=root+'/RigHD.blend')
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');q=next(o for o in s.objects if o.type=='MESH');m=q.data
def log(*args):print(*args,flush=True)
# Keep the lower lip and chin rigid with the head, blending only at the throat.
co=np.empty(len(m.vertices)*3,dtype='f');m.vertices.foreach_get('co',co);x,y,z=co.reshape(-1,3).T
sel=(abs(x)<.104)&(y<-.061)&(z>1.545)&(z<1.623)
for i in np.flatnonzero(sel):
 i=int(i)
 if m.attributes['MeshyPart'].data[i].value!=5:continue
 t=min(1.,(-float(y[i])-.061)/.033,(.104-abs(float(x[i])))/.025,(float(z[i])-1.545)/.014)
 t=t*t*(3-2*t)
 w={g.group:g.weight for g in m.vertices[i].groups}
 for key,value in w.items():
  if t>=1:q.vertex_groups[key].remove([i])
  else:q.vertex_groups[key].add([i],value*(1-t),'REPLACE')
 q.vertex_groups['Head'].add([i],t,'ADD')
for mat in m.materials:
 for node in mat.node_tree.nodes:
  if node.type!='TEX_IMAGE':continue
  im=node.image
  if not os.path.isfile(im.filepath):
   file=im.name.split('.')[0].capitalize()+'.png'
   im=b.data.images.load(root+'/Texture/Hand'+file);im.colorspace_settings.name='Non-Color';node.image=im
  im.filepath=b.path.relpath(im.filepath)
  log(mat.name,im.filepath)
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
for sign,side in [(1,'Left'),(-1,'Right')]:
 wt={side+'ForeArm':1}
 profile=[(.542,.033),(.543,.038),(.546,.041),(.551,.042),(.554,.041),(.582,.042),(.588,.043),(.593,.042),(.596,.039),(.597,.032),(.586,.022),(.549,.023)]
 start=len(verts)
 def cuff(x,rad,t):return Vector((sign*x,-.046+rad*cos(t),1.434+rad*1.1*sin(t)))
 for i,(x,rad) in enumerate(profile):
  a=len(verts)
  for k in range(96):add(cuff(x,rad,sign*2*pi*k/96),wt)
  if i:bridge(a-96,a,96,leather)
 bridge(a,start,96,leather)
 for j in range(32):
  tube([(cuff(.552,.0421,2*pi*(j+k*.14)/32),wt) for k in range(6)],.00082,gold)
 # Conform thread to sleeve surface and inherit weights of the nearest fabric.
 mask=(sign*xyz[:,0]>.285)&(sign*xyz[:,0]<.39)
 ix=np.flatnonzero(mask)
 remap=np.full(len(mask),-1,dtype=int);remap[ix]=np.arange(len(ix))
 polys=[tuple(remap[list(f.vertices)]) for f in m.polygons if mask[f.vertices[0]] and all(mask[i] for i in f.vertices)]
 tree=BVHTree.FromPolygons(xyz[ix].tolist(),polys,all_triangles=True)
 def surface(t):
  d=Vector((0,cos(t),sin(t)))
  c=Vector((sign*(.343+.011*sin(t)),-.034,1.429))
  pt,no,face,dist=tree.ray_cast(c+d*.14,-d,.086)
  if pt is None:raise ValueError((side,t))
  nearest=min((ix[i] for i in polys[face]),key=lambda i:(m.vertices[i].co-pt).length)
  return pt+d*.00045,{q.vertex_groups[g.group].name:g.weight for g in m.vertices[nearest].groups}
 for j in range(56):
  tube([surface(2*pi*(j+k*.14)/56) for k in range(6)],.00077,linen)
mask=(xyz[:,2]>1.04)&(xyz[:,2]<1.56)&(abs(xyz[:,0])<.25)
ix=np.flatnonzero(mask);remap=np.full(len(mask),-1,dtype=int);remap[ix]=np.arange(len(ix))
ff=[f.index for f in m.polygons if mask[f.vertices[0]] and all(mask[i] for i in f.vertices)]
polys=[tuple(remap[list(m.polygons[i].vertices)]) for i in ff]
uvs=[m.uv_layers.active.data[m.polygons[i].loop_start].uv.copy() for i in ff]
tree=BVHTree.FromPolygons(xyz[ix].tolist(),polys,all_triangles=True)
# Raised front placket top-stitching and brass press studs
def point(x,z,lift):
 p,no,f,d=tree.ray_cast((x,-.45,z),(0,1,0))
 nearest=min((ix[i] for i in polys[f]),key=lambda i:(m.vertices[i].co-p).length)
 p.y-=lift
 return p,{q.vertex_groups[g.group].name:g.weight for g in m.vertices[nearest].groups}
for sign in [-1,1]:
 for j in range(11):
  def seam(t):
   z=1.25+(j+t)*.007
   return point(sign*(.079-(z-1.25)*.115),z,.00055)
  path=[seam(k*.14) for k in range(6)]
  if (path[0][0]-path[-1][0]).length<.008:tube(path,.00078,linen)
 for j in range(8 if sign==1 else 0):
  path=[point(sign*(.067+(1.47-(1.422+j*.007+k*.00095))*(-.18)),1.422+j*.007+k*.00095,.00045) for k in range(6)]
  if (path[0][0]-path[-1][0]).length<.008:tube(path,.00075,gold)
for x,z in [(.085,1.244),(.061,1.442)]:
 p,wt=point(x,z,.0015)
 for j,(rad,h) in enumerate([(.0075,-.005),(.0075,.001),(.006,.003),(.0035,.004),(.0001,.004)]):
  a=len(verts)
  for k in range(32):
   t=k*pi/16;add(p+Vector((rad*cos(t),-h,rad*sin(t))),wt)
  if j:bridge(a-32,a,32,leather if j==1 else gold)
mesh=b.data.meshes.new('Cuff stitches');mesh.from_pydata(verts,[],faces);mesh.update()
obj=b.data.objects.new('Cuff stitches',mesh);s.collection.objects.link(obj)
for a in m.materials:mesh.materials.append(a)
for g in q.vertex_groups:obj.vertex_groups.new(name=g.name)
for i,wt in enumerate(weights):
 for k,val in wt.items():obj.vertex_groups[k].add([i],val,'REPLACE')
uv=mesh.uv_layers.new(name=m.uv_layers.active.name)
for f,(idx,u,v) in zip(mesh.polygons,swatches):
 f.material_index=idx;f.use_smooth=True
 for l in f.loop_indices:uv.data[l].uv=(u,v)
B.object.select_all(action='DESELECT');b.context.view_layer.objects.active=q;q.select_set(True);obj.select_set(True);B.object.join()
log('trim',len(verts),len(m.loop_triangles))

r.data.pose_position='POSE'
s.frame_start=1;s.frame_end=97;s.render.fps=60
r.animation_data.action=b.data.actions['Idle'];r.animation_data.action_slot=r.animation_data.action.slots[0]
s.frame_end=int(r.animation_data.action.frame_range[1])
s.frame_set(1)
B.object.select_all(action='DESELECT');b.context.view_layer.objects.active=r;r.select_set(True);q.select_set(True)
b.context.preferences.filepaths.save_version=0
B.wm.save_as_mainfile(filepath=root+'/PlayerHD.blend',relative_remap=True)
for mat in m.materials:
 for l in list(mat.node_tree.links):
  if l.to_socket.name=='Normal':mat.node_tree.links.remove(l)
r.data.pose_position='REST'
B.export_scene.fbx(filepath=root+'/PlayerHD.fbx',use_selection=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL')
