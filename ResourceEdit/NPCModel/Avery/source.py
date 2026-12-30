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

from math import *
import numpy as np
P=np.array([o.matrix_world@v.co for v in o.data.vertices])
print(P.min(0),P.max(0),len(o.data.loop_triangles),o.data.uv_layers.keys(),o.data.shape_keys,o.modifiers.keys(),flush=True)
for x in [.16,.22,.3,.46,.69,.85]:
 q=P[(abs(P[:,0]-x)<.01)&(P[:,2]>.1)]
 if len(q):print(x,q.min(0),q.max(0),flush=True)
b.context.preferences.filepaths.save_version=0
B.file.pack_all()
B.wm.save_as_mainfile(filepath=d+'/Raw.blend')
def shot(n,a=0,h=.75,w=.4):
 c.location=(3*sin(a),-3*cos(a),h);c.rotation_euler=(pi/2,0,a);c.data.ortho_scale=w
 S.render.resolution_x=S.render.resolution_y=640
 render(n)
shot('Original')
shot('Front',0,0,2.1)
shot('Quarter',.7)
shot('Profile',pi/2)

