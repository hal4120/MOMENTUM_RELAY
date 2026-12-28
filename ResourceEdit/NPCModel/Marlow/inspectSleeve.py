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
for n in ['Raw','Optimized']:
 load(n);shot(n+'Sleeve',0,.5,.55)

