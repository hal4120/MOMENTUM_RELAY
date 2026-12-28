import bpy as b,os,numpy as np
from mathutils import Vector as V
B=b.ops;d=os.path.dirname(os.path.abspath(__file__))
B.wm.open_mainfile(filepath=d+'/GrocerOriginalFace.blend')
S=b.context.scene;c=S.camera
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
 m=a.modifiers.new('Budget','DECIMATE');m.ratio=.195 if big else (.29 if a.name.startswith(('Eye','Lid')) else .125)
 
 B.object.modifier_apply(modifier=m.name)
 if big:
  g=a.vertex_groups.new(name='Body only')
  g.add([v.index for v in me.vertices if (a.matrix_world@v.co).z<.62],1,'REPLACE')
  m=a.modifiers.new('Body','DECIMATE');m.ratio=.34;m.vertex_group=g.name;m.vertex_group_factor=1
  B.object.modifier_apply(modifier=m.name)
  print('Body',len(me.loop_triangles),'head',sum((a.matrix_world@v.co).z>.62 for v in me.vertices),flush=True)
  a.vertex_groups.clear()
print('final',count(),flush=True)
B.object.select_all(action='DESELECT')
B.wm.save_as_mainfile(filepath=d+'/GrocerOptimized.blend',compress=True)
def shot(n):
 S.render.filepath=d+'/'+n+'.png';B.render.render(write_still=True)
shot('OptFace')
c.location=(1.8,-2,.77);c.rotation_euler=(V((0,0,.75))-c.location).to_track_quat('-Z','Y').to_euler()
shot('OptSide')
c.location=(0,-3,0);c.rotation_euler=(1.5707963,0,0);c.data.ortho_scale=2.04;S.render.resolution_x=S.render.resolution_y=820
shot('OptBody')



