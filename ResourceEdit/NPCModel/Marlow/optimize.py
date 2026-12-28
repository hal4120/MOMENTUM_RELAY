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
load('MarlowHD')
def count():
 dep=b.context.evaluated_depsgraph_get()
 return sum(len(a.evaluated_get(dep).data.loop_triangles) for a in S.objects if a.type=='MESH')
print('original',count(),flush=True)
for a in list(S.objects):
 if a.type not in ('MESH','CURVE'):continue
 B.object.select_all(action='DESELECT');a.select_set(True);b.context.view_layer.objects.active=a
 if a.type=='CURVE':a.data.bevel_resolution=1
 B.object.convert(target='MESH')
 me=a.data;big=len(me.vertices)>100000
 print(a.name,len(me.loop_triangles),flush=True)
 print('pre',a.name,len(me.loop_triangles),flush=True)
 m=a.modifiers.new('Budget','DECIMATE');m.ratio=.195 if big else (.29 if a.name.startswith(('Eye','Lid')) else .125)
 
 if big:
  def sleeve(v):
   x,y,z=a.matrix_world@v.co
   return (.158<abs(x)<.398 and z>.389) or (abs(x)<.06 and .1<z<.56 and y<0)
  protect=a.vertex_groups.new(name='Keep stripes')
  protect.add([v.index for v in me.vertices if not sleeve(v)],1,'REPLACE')
  m.ratio=.36
 B.object.modifier_apply(modifier=m.name)
 if big:
  g=a.vertex_groups.new(name='Body only')
  g.add([v.index for v in me.vertices if not sleeve(v) and (a.matrix_world@v.co).z<.69],1,'REPLACE')
  m=a.modifiers.new('Body','DECIMATE');m.ratio=.34;m.vertex_group=g.name;m.vertex_group_factor=1
  B.object.modifier_apply(modifier=m.name)
  print('Body',len(me.loop_triangles),'head',sum((a.matrix_world@v.co).z>.62 for v in me.vertices),flush=True)
  a.vertex_groups.clear()
print('final',count(),flush=True)
B.object.select_all(action='DESELECT')

save('Optimized')
shot('Light')
shot('LightAngle',.7)
shot('LightBody',0,0,2.1)

shot('Sleeve',0,.5,.55)

