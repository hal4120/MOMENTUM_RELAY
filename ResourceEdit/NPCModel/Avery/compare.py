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
for name,tag in [('Raw','Raw'),('AveryHD','HD'),('AveryLight','Light'),('AveryIdle','Idle')]:
 load(name)
 dg=b.context.evaluated_depsgraph_get()
 print(name,sum(len(a.to_mesh().loop_triangles) for a in dg.objects if a.type in ('MESH','CURVE')),[(i.name,i.colorspace_settings.name,bool(i.packed_file)) for i in b.data.images],flush=True)
 if tag in ('Raw','Idle'):continue
 for angle,suffix in [(0,'Front'),(pi,'Back'),(pi/2,'Side'),(-pi/2,'Left')]:
  shot(tag+suffix,angle,0,2.1)
 shot(tag+'Other',-.7)
 shot(tag+'Profile',pi/2)
def sheet(n,rows):
 def read(name):
  im=b.data.images.load(d+'/'+name+'.png')
  return np.array(im.pixels[:],dtype='f').reshape(640,640,4)
 data=np.vstack([np.hstack([read(i) for i in row]) for row in reversed(rows)])
 out=b.data.images.new(n,width=data.shape[1],height=data.shape[0])
 out.pixels.foreach_set(data.ravel());out.filepath_raw=d+'/'+n+'.png';out.file_format='PNG';out.save()
sheet('Comparison',[['Original','HD','Light'],['Quarter','HDangle','LightAngle'],['OtherQuarter','HDOther','LightOther'],['Profile','HDProfile','LightProfile']])
sheet('BodyComparison',[[a,'HD'+s,'Light'+s] for a,s in [('Front','Front'),('Rear','Back'),('Side','Side'),('OtherSide','Left')]])
