import bpy as b,glob,os
from mathutils import Vector as V
B=b.ops;B.wm.read_factory_settings(use_empty=True)
d=os.path.dirname(os.path.abspath(__file__));S=b.context.scene
B.import_scene.fbx(filepath=glob.glob(d+'/Source/*/*.fbx')[0])
o=next(o for o in S.objects if o.type=='MESH')
print(o.name,len(o.data.vertices),o.dimensions,[tuple(o.matrix_world@V(p)) for p in o.bound_box],flush=True)
print([i.name for i in b.data.images],flush=True)
for i in b.data.images:
 print(i.name,i.size[:],i.filepath)
 if not i.size[0]:
  i.filepath=glob.glob(d+'/Source/*/*texture_'+('metallic' if 'metal' in i.name else 'roughness')+'.png')[0];i.reload()
S.world=b.data.worlds.new('Soft');S.world.color=(.8,.8,.8)
B.object.light_add(type='AREA',location=(-2,-3,4));a=b.context.object;a.data.energy=260;a.data.size=4;a.rotation_euler=(-a.location).to_track_quat('-Z','Y').to_euler()
B.object.camera_add(location=(0,-3,.75));c=b.context.object;S.camera=c;c.rotation_euler=(1.5707963,0,0);c.data.type='ORTHO';c.data.ortho_scale=.44
S.render.engine='CYCLES';S.cycles.samples=3;S.render.resolution_percentage=100;S.render.resolution_x=512;S.render.resolution_y=460
def render(n):
 S.render.filepath=d+'/'+n+'.png';B.render.render(write_still=True)
# before
from math import pi,sin,cos
from mathutils.bvhtree import BVHTree
tree=BVHTree.FromObject(o,b.context.evaluated_depsgraph_get());inv=o.matrix_world.inverted()
def point(x,z,lift):
 X=(x-256)*.44/512;Z=.75+(230-z)*.44/512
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
   t=max(0,min(1,(.751-v.co.z)/.028))**2
   attr.data[v.index].color=(.039+.42*t,.014+.18*t,.007+.052*t,1)
  nt=m.node_tree;node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name='Honey';nt.links.new(node.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])

from math import sqrt
import numpy as np
scale=.44/512
scl=color('Porcelain',(.84,.77,.68));lash=color('Lid',(.022,.012,.01))
def coord(x,z):return ((x-256)*scale,.75+(230-z)*scale)
def bounds(t):
 return 241-24*t**.45+1.7*t,241+22.9*t**.62+1.7*t
def depth(u,v):
 return 1-u*u-((v-241-1.7*(1-u*u))/ (24 if v<242 else 24))**2
def shell(name,verts,faces,m):
 me=b.data.meshes.new(name);me.from_pydata(verts,[],faces);me.materials.append(m);a=b.data.objects.new(name,me);S.collection.objects.link(a)
 for p in me.polygons:p.use_smooth=True
 return a
original=point
for s,cx in [(-1,196),(1,315)]:
 side='L' if s==1 else 'R'
 # Fit a smooth convex eye surface to the actual lid margin.
 rows=[];ys=[]
 for a in np.linspace(0,2*pi,100):
  u=cos(a);v=bounds(max(0,1-u*u))[int(sin(a)>0)]
  rows.append([1,u,(v-241)/24,u*u,u*(v-241)/24]);ys.append(original(cx+30*u,v,0)[1])
 coeff=np.linalg.lstsq(rows,ys,rcond=None)[0]
 def point(x,z,lift):
  u=(x-cx)/30;w=(z-241)/24
  X,Z=coord(x,z)
  return X,float(np.dot(coeff,[1,u,w,u*u,u*w]))-.005*depth(u,z)-lift,Z
 def margin(a):
  u=cos(a);return cx+30*u,bounds(max(0,1-u*u))[int(sin(a)>0)]
 # Recess only the painted eyes. Keep the untouched source in the basis.
 if s<0:
  o.shape_key_add(name='Original Meshy');key=o.shape_key_add(name='Eye sockets');key.value=1
  p=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',p);p=p.reshape(-1,3)@np.array(o.matrix_world)[:3,:3].T
 for i in np.flatnonzero((abs(p[:,0]-(cx-256)*scale)<.034)&(abs(p[:,2]-.74)<.03)&(p[:,1]<-.06)):
  X,Y,Z=p[i];x=X/scale+256;z=230+(.75-Z)/scale;u=(x-cx)/30
  if abs(u)>=1:continue
  top,bot=bounds(1-u*u)
  if top<z<bot:
   f=min(1,(z-top)/3,(bot-z)/3,(1-abs(u))*9)
   key.data[i].co=inv@V((X,Y+f*.006,Z))
 verts=[];faces=[];N=100
 for j in range(19):
  r=max(.001,j/18)
  for i in range(N):
   x,z=margin(-i*2*pi/N);x=cx+(x-cx)*r;z=242+(z-242)*r
   a=point(x,z,.0003);q=original(x,z,.00025)
   verts.append(V(a).lerp(V(q),r**6))
   k=j*N+i;l=j*N+(i+1)%N
   if j:faces.append((k-N,k,l,l-N))
 eye=shell('Eye.'+side,verts,faces,scl)
 mod=eye.modifiers.new('Socket depth','SOLIDIFY');mod.thickness=.004
 curve=b.data.curves.new('Upper lash','CURVE');curve.dimensions='3D';curve.bevel_depth=.0021;curve.bevel_resolution=3
 sp=curve.splines.new('POLY');sp.points.add(64)
 for i,pt in enumerate(sp.points):
  x,z=margin(-pi*i/64);pt.co=(*original(x,z,.00045),1);pt.radius=.17+sin(pi*i/64)**.55
 a=b.data.objects.new('Lid.'+side,curve);S.collection.objects.link(a);curve.materials.append(lash)
 x=cx-s*4.2
 disk('Limbus.'+side,x,241.5,17,21.9,.00071,edge)
 disk('Iris.'+side,x,241.5,15.4,20,.00096,shade)
 disk('Pupil.'+side,x,239.8,10.9,14.7,.00123,pupil)
 disk('Reflection.'+side,x-5,232,3.5,3.5,.00153,light)
 disk('Spark.'+side,x+7,248,1.45,1.45,.00153,light)
# Blend away isolated dark texels in the skin above the moustache.
m=o.data.materials[0];nt=m.node_tree;bs=next(t for t in nt.nodes if t.type=='BSDF_PRINCIPLED')
base=bs.inputs['Base Color'];src=base.links[0].from_socket
attr=o.data.color_attributes.new(name='Cheek correction',type='FLOAT_COLOR',domain='POINT')
attr.data.foreach_set('color',np.zeros(len(attr.data)*4,'f'))
for i in np.flatnonzero((abs(p[:,0])<.085)&(abs(p[:,2]-.69)<.016)&(p[:,1]<-.06)):
 X,Y,Z=p[i];x=X/scale+256;z=230+(.75-Z)/scale
 h=min(((x-332.5)/8.3)**2+((z-300)/6.7)**2,((x-179)/10)**2+((z-299)/6)**2)
 f=max(0,min(1,(1.7-h)*1.42,(304.5+.36*(abs(x-256)-76)-z)/2))
 attr.data[i].color=(f,f,f,1)
node=nt.nodes.new('ShaderNodeVertexColor');node.layer_name='Cheek correction'
mix=nt.nodes.new('ShaderNodeMixRGB');nt.links.new(node.outputs[0],mix.inputs[0]);nt.links.new(src,mix.inputs[1]);mix.inputs[2].default_value=(.68,.323,.166,1);nt.links.new(mix.outputs[0],base)
S.cycles.samples=9
render('Socket')
B.file.pack_all();B.wm.save_as_mainfile(filepath=d+'/GrocerOriginalFace.blend',compress=True)
c.location=(1.8,-2,.77);c.rotation_euler=(V((0,0,.75))-c.location).to_track_quat('-Z','Y').to_euler()
render('SocketSide')


