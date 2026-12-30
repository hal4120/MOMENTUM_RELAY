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
load('AveryHD')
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
  m.ratio=.19
 B.object.modifier_apply(modifier=m.name)
 if big:
  g=a.vertex_groups.new(name='Body only')
  def protect(v):
   x,y,z=a.matrix_world@v.co
   return (z>.54 and y<-.09 and abs(x)<.135 and z<.74) or (abs(x)>.615 and z>.31)
  g.add([v.index for v in me.vertices if not protect(v)],1,'REPLACE')
  m=a.modifiers.new('Body','DECIMATE');m.ratio=.45;m.vertex_group=g.name;m.vertex_group_factor=1
  B.object.modifier_apply(modifier=m.name)
  print('Body',len(me.loop_triangles),'head verts',sum((a.matrix_world@v.co).z>.54 for v in me.vertices),flush=True)
  a.vertex_groups.clear()
print('final',count(),flush=True)
B.object.select_all(action='DESELECT')
save('AveryLight')
shot('Light')
shot('LightAngle',.7)
shot('LightBody',0,0,2.1)
