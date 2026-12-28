import bpy as b,os
from mathutils import Vector as V
from math import sin,cos
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R12')
B=b.ops;B.wm.open_mainfile(filepath=root+'/Mechanic12.blend')
S=b.context.scene;cam=S.camera;S.render.use_persistent_data=True;S.cycles.samples=6
for g in ['06 | Flight cap','07 | Optics and harness']:b.data.collections[g].hide_render=False
def shot(n,a,c=(.018,-.036,1.715),scale=.56,e=.04,res=540):
 cam.data.ortho_scale=scale;cam.location=V(c)+V((sin(a),-cos(a),e));cam.rotation_euler=(V(c)-cam.location).to_track_quat('-Z','Y').to_euler()
 S.render.resolution_x=S.render.resolution_y=res;S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)

for bare in (False,True):
 for g in ['06 | Flight cap','07 | Optics and harness']:b.data.collections[g].hide_render=bare
 for j in range(24):shot(('Locks' if bare else 'Gear')+str(j),j*3.14159265/12,(0,-.018,1.706),.59,.06,480)
for g in ['06 | Flight cap','07 | Optics and harness']:b.data.collections[g].hide_render=False
S.cycles.samples=14
for i,a in enumerate([-.63,-.31,0,.31,.63]):shot('Lens'+str(i),a,(0,-.212,1.819),.316,.24,600)

