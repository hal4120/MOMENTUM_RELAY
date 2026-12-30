import bpy as b,os,numpy as np
from mathutils import Vector as V
from math import *
B=b.ops;d=os.path.dirname(os.path.abspath(__file__))
b.context.preferences.filepaths.save_version=0
def load(n):
 global S,c,o
 B.wm.open_mainfile(filepath=d+'/'+n+'.blend')
 S=b.context.scene;c=S.camera;o=S.objects['Mesh_0']
def save(n):
 B.wm.save_as_mainfile(filepath=d+'/'+n+'.blend')
 load(n)
 assert all(i.packed_file for i in b.data.images if i.type=='IMAGE' and i.users)
def render(n):
 S.render.filepath=d+'/'+n+'.png';B.render.render(write_still=True)
def shot(n,a=0,h=.75,w=.4):
 c.location=(3*sin(a),-3*cos(a),h);c.rotation_euler=(pi/2,0,a);c.data.ortho_scale=w
 S.render.resolution_x=S.render.resolution_y=640
 render(n)
load('Raw')
shot('Rear',pi,0,2.1)
shot('OtherSide',-pi/2,0,2.1)
shot('Side',pi/2,0,2.1)
shot('OtherQuarter',-.7)
from mathutils.bvhtree import BVHTree
tree=BVHTree.FromObject(o,b.context.evaluated_depsgraph_get());inv=o.matrix_world.inverted()
def point(x,z,lift):
 X=(x-320)*.4/640;Z=.75+(320-z)*.4/640
 hit=tree.ray_cast(inv@V((X,-1,Z)),inv.to_3x3()@V((0,1,0)))[0]
 return (X,(o.matrix_world@hit).y-lift,Z)
def color(n,c):
 m=b.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=(*c,1);p.inputs['Roughness'].default_value=.52;p.inputs['Specular IOR Level'].default_value=.14 if n!='Light' else .5
 return m
edge=color('Outline',(.028,.013,.009));pupil=color('Pupil',(.011,.006,.005));light=color('Light',(1,1,.96));gold=color('Amber',(.34,.155,.052));shade=color('Umber',(.08,.029,.014))
def disk(n,x,z,w,h,l,m):
 verts=[];faces=[];N=64
 for j in range(13):
  r=max(.0001,j/12)
  for i in range(N):
   a=i*2*pi/N;k=j*N+i;q=j*N+(i+1)%N
   verts.append(point(x+w*r*cos(a),z-h*r*sin(a),l))
   if j:faces.append((k-N,k,q,q-N))
 me=b.data.meshes.new(n);me.from_pydata(verts,[],faces);me.materials.append(m);ob=b.data.objects.new(n,me);S.collection.objects.link(ob)
 for p in me.polygons:p.use_smooth=True
 if m==shade:
  attr=me.color_attributes.new(name='Honey',type='FLOAT_COLOR',domain='POINT')
  for v in me.vertices:
   t=max(0,min(1,(.668-v.co.z)/.022))**2
   attr.data[v.index].color=(.021+.19*t,.008+.065*t,.004+.019*t,1)
  nt=m.node_tree;node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name='Honey';nt.links.new(node.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])

from math import sqrt
import numpy as np
scale=.4/640
scl=color('Porcelain',(.84,.77,.68));lash=color('Lid',(.022,.012,.01))
def coord(x,z):return ((x-320)*scale,.75+(320-z)*scale)
def shell(name,verts,faces,m):
 me=b.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(m);a=b.data.objects.new(name,me);S.collection.objects.link(a)
 for p in me.polygons:p.use_smooth=True
 return a
original=point
for s,cx in [(-1,239.6),(1,398.8)]:
 side='L' if s==1 else 'R'
 def bounds(t,u):
  mid=462-8*s*u
  return mid-29*t**.62,mid+(28+9*max(0,s*u))*t**.49
 def depth(u,v):return 1-u*u-((v-463+11*s*u)/28)**2
 # Fit a smooth convex eye surface to the actual lid margin.
 rows=[];ys=[]
 for a in np.linspace(0,2*pi,100):
  u=cos(a);v=bounds(max(0,1-u*u),u)[int(sin(a)>0)]
  rows.append([1,u,(v-463)/24,u*u,u*(v-463)/24]);ys.append(original(cx+40*u,v,0)[1])
 coeff=np.linalg.lstsq(rows,ys,rcond=None)[0]
 def point(x,z,lift):
  u=(x-cx)/40;w=(z-463)/24
  X,Z=coord(x,z)
  return X,float(np.dot(coeff,[1,u,w,u*u,u*w]))-.0035*depth(u,z)-lift,Z
 def margin(a):
  u=cos(a);return cx+40*u,bounds(max(0,1-u*u),u)[int(sin(a)>0)]
 # Recess only the painted eyes. Keep the untouched source in the basis.
 if s<0:
  o.shape_key_add(name='Original Meshy');key=o.shape_key_add(name='Eye sockets');key.value=1
  p=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',p);p=p.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T
 for i in np.flatnonzero((abs(p[:,0]-(cx-320)*scale)<.034)&(abs(p[:,2]-.661)<.03)&(p[:,1]<-.125)):
  X,Y,Z=p[i];x=X/scale+320;z=320+(.75-Z)/scale;u=(x-cx)/40
  if abs(u)>=1:continue
  top,bot=bounds(1-u*u,u)
  if top<z<bot:
   f=min(1,(z-top)/3,(bot-z)/3,(1-abs(u))*9)
   key.data[i].co=inv@V((X,Y+f*.006,Z))
 verts=[];faces=[];N=100
 for j in range(19):
  r=max(.001,j/18)
  for i in range(N):
   x,z=margin(-i*2*pi/N);x=cx+(x-cx)*r;z=463+(z-463)*r
   a=point(x,z,.0003);q=original(x,z,.00025)
   verts.append(V(a).lerp(V(q),r**6))
   k=j*N+i;l=j*N+(i+1)%N
   if j:faces.append((k-N,k,l,l-N))
 eye=shell('Eye.'+side,verts,faces,scl)
 mod=eye.modifiers.new('Socket depth','SOLIDIFY');mod.thickness=.004
 curve=b.data.curves.new('Upper lash','CURVE');curve.dimensions='3D';curve.bevel_depth=.0013;curve.bevel_resolution=3
 sp=curve.splines.new('POLY');sp.points.add(64)
 for i,pt in enumerate(sp.points):
  x,z=margin(-pi*i/64);pt.co=(*original(x,z,.00045),1);pt.radius=.17+sin(pi*i/64)**.55
 a=b.data.objects.new('Lid.'+side,curve);S.collection.objects.link(a);curve.materials.append(lash)
 x=cx-s*3.4
 disk('Limbus.'+side,x,462,23,27,.00071,edge)
 disk('Iris.'+side,x,462,20,24,.00096,shade)
 disk('Pupil.'+side,x,458,13,17,.00123,pupil)
 disk('Reflection.'+side,x-7,452,4,4,.00153,light)
 disk('Spark.'+side,x+9,471,1.45,1.45,.00153,light)

# Blend only the small discoloration on the nose into the surrounding skin.
mask=o.data.attributes.new('Nose retouch','FLOAT','POINT')
for i in np.flatnonzero((abs(p[:,0])<.005)&(abs(p[:,2]-.62625)<.005)&(p[:,1]<-.15)):
 X,Y,Z=p[i];mask.data[i].value=max(0,min(1,2-(X/.003)**2-((Z-.62625)/.0025)**2))
nt=o.active_material.node_tree;bs=nt.nodes.get('Principled BSDF');inp=bs.inputs[0]
att=nt.nodes.new('ShaderNodeAttribute');att.attribute_name=mask.name
mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[2].default_value=(.43,.222,.13,1)
nt.links.new(inp.links[0].from_socket,mix.inputs[1]);nt.links.new(att.outputs['Fac'],mix.inputs[0]);nt.links.new(mix.outputs[0],inp)
print('socket',sum((a.co-v.co).length>0 for a,v in zip(key.data,o.data.vertices)),flush=True)
save('AveryHD')
shot('HD')
shot('HDangle',.7)



