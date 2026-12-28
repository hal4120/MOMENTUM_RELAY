import bpy as b,os
from mathutils import Vector as V
from math import sin,cos
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R12')
B=b.ops;B.wm.open_mainfile(filepath=root+'/Mechanic12.blend')
S=b.context.scene;cam=S.camera;S.render.use_persistent_data=True;S.cycles.samples=4
for g in ['06 | Flight cap','07 | Optics and harness']:b.data.collections[g].hide_render=True
def shot(n,a,c=(.018,-.036,1.715),scale=.56,e=.04,res=540):
 cam.data.ortho_scale=scale;cam.location=V(c)+V((sin(a),-cos(a),e));cam.rotation_euler=(V(c)-cam.location).to_track_quat('-Z','Y').to_euler()
 S.render.resolution_x=S.render.resolution_y=res;S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)
for j,a in enumerate([0,.7,1.57,3.14]):shot('Hair'+str(j),a,res=410)
