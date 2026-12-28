import bpy as b,os,numpy as np
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R03')
b.ops.wm.open_mainfile(filepath=root+'/Portrait03.blend')
S=b.context.scene;o=b.data.objects['Face | Quad flow'];m=o.data
f=np.array([p.vertices[:] for p in m.polygons]);print(len(m.vertices),f.shape)
for k in m.shape_keys.key_blocks:
 a=np.array([v.co[:] for v in k.data])*1000
 x=a[f[:,2]]-a[f[:,0]];y=a[f[:,3]]-a[f[:,1]];n=np.cross(x,y)
 if k.name=='Basis':base=n
 r=np.where((n*base).sum(axis=1)<=0)[0]
 print(k.name,'flips',len(r),'minimum area',np.linalg.norm(n,axis=1).min()*.5, 'reversed',len(np.where(n[:,1]>0)[0]))
 if len(r):print(a[f[r[0],0]])

import bmesh
bm=bmesh.new();bm.from_mesh(m)
print('inner non-manifold',sum(not e.is_manifold and not e.is_boundary for e in bm.edges))
uv=np.array([a.uv[:] for a in m.uv_layers.active.data]).reshape(-1,4,2)
a=uv[:,2]-uv[:,0];d=uv[:,3]-uv[:,1];print('uv',uv.min(),uv.max(),np.sum(a[:,0]*d[:,1]<a[:,1]*d[:,0]))
from collections import Counter
e=Counter(tuple(sorted((int(x),int(y)))) for quad in f for x,y in zip(quad,np.roll(quad,-1)))
assert max(e.values())==2
adj=[set() for _ in m.vertices]
for x,y in e:adj[x].add(y);adj[y].add(x)
stack=[0];found={0}
while stack:
 for item in adj[stack.pop()]:
  if item not in found:found.add(item);stack.append(item)
assert len(found)==len(m.vertices)
a=np.array([v.co[:] for v in m.vertices])*1000
rest=a.copy();shapes=[(k,np.array([v.co[:] for v in k.data])*1000-rest) for k in list(m.shape_keys.key_blocks)[1:]]
lines=['frame,blink_L,blink_R,smile,jaw,reversed_vs_rest,min_quad_area_mm2']
for fr in range(1,101):
 S.frame_set(fr);a=rest+sum(k.value*d for k,d in shapes)
 normals=np.cross(a[f[:,2]]-a[f[:,0]],a[f[:,3]]-a[f[:,1]])
 bad=((normals*base).sum(axis=1)<=0).sum()
 lines.append(','.join(map(str,[fr]+[round(k.value,4) for k,d in shapes]+[bad,round(np.linalg.norm(normals,axis=1).min()/2,6)])))
 assert not bad
open(root+'/Check.csv','w').write('\n'.join(lines))
print('100 frames OK',len(found),len(e),len(f),flush=True)
S.frame_set(100)
for obj in S.objects:
 if obj.type=='MESH' and obj!=o:obj.hide_render=True
o.modifiers.clear()
def flat(name,c):
 mat=b.data.materials.new(name);mat.use_nodes=True
 mat.node_tree.nodes.get('Principled BSDF').inputs[0].default_value=(*c,1)
 return mat
m.materials[0]=flat('Clay',(.54,.72,.75))
cur=b.data.curves.new('Topology','CURVE');cur.dimensions='3D';cur.bevel_depth=.000083;cur.bevel_resolution=0
ob=b.data.objects.new('Quads',cur);S.collection.objects.link(ob);cur.materials.append(flat('Wire',(.012,.029,.043)))
for e in m.edges:
 sp=cur.splines.new('POLY');sp.points.add(1)
 for pt,idx in zip(sp.points,e.vertices):pt.co=(*m.vertices[idx].co,1)
from mathutils import Vector
cam=S.camera;cam.location=(.36,-1,1.69);cam.rotation_euler=(Vector((0,-.134,1.653))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=.235
S.render.resolution_x=S.render.resolution_y=1050;S.cycles.samples=5
S.render.filepath=root+'/Topology.png';b.ops.render.render(write_still=True)

