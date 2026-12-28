import bpy as b,os
from math import sin,cos,pi
from mathutils import Vector
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R11')
b.ops.wm.open_mainfile(filepath=root+'/Mechanic11.blend')
S=b.context.scene;cam=S.camera;ctrl=b.data.objects['Performance']
S.render.use_persistent_data=True
S.render.resolution_x=S.render.resolution_y=480;S.cycles.samples=4
def shot(name,a,e=0):
 cam.location=center+Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
 cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
 S.render.filepath=root+'/'+name+'.png';b.ops.render.render(write_still=True)
for bare in [1,0]:
 for g in ['05 | Hair','06 | Cap and goggles']:b.data.collections[g].hide_render=bool(bare)
 center=Vector((0,-.03,1.666 if bare else 1.71))
 cam.data.ortho_scale=.389 if bare else .64
 for i in range(12):shot(('Skin' if bare else 'Gear')+str(i),i*pi/6)
 if bare:
  shot('High',.65,.61);shot('Low',-.75,-.51)

