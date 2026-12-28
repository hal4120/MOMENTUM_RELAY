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
for x in [203,307]:
 disk('Limbus',x,242,18.6,23.5,.00045,edge)
 disk('Iris',x,242,16.1,21,.00068,shade)
 disk('Pupil',x,240,11.6,15.8,.00091,pupil)
 disk('Catchlight',x-5,232,3.72,3.8,.0012,light)
 disk('Spark',x+8,249,1.6,1.6,.00123,light)
render('After')


B.file.pack_all()
B.wm.save_as_mainfile(filepath=d+'/MarketEyes.blend',compress=True)
c.location=(1.45,-2.7,.77);c.rotation_euler=(V((0,0,.75))-c.location).to_track_quat('-Z','Y').to_euler()
render('QuarterEyes')
