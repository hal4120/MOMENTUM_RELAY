import bpy as b,os
from mathutils import Vector as V
B=b.ops;d=os.path.dirname(os.path.abspath(__file__))
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R15/Mechanic15.blend'))
S=b.context.scene
if b.context.mode!='OBJECT':B.object.mode_set(mode='OBJECT')
for o in list(S.objects):
 if o.type in ('LIGHT','CAMERA'):b.data.objects.remove(o,do_unlink=True)
 elif o.type=='MESH':o.hide_render=o.hide_viewport
with b.data.libraries.load(os.path.join(d,'Grocer03.blend')) as (src,dst):
 dst.collections=['01 Market | Grocer']
S.collection.children.link(dst.collections[0]);r=dst.collections[0].objects['Grocer'];r.location.x=1.16;r.rotation_euler.z=-.27

S.render.use_border=False;S.render.use_compositing=False;S.render.film_transparent=False;S.render.image_settings.file_format='PNG'
S.view_settings.view_transform='AgX';S.view_settings.exposure=0
S.world=b.data.worlds.new('Studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.61,.65,.7,1)
B.object.camera_add(location=(.58,-7,1.12));cam=b.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=2.59
cam.rotation_euler=(V((.58,0,.96))-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power in [((-3,-4,5),430),((2,1,4),380)]:
 B.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=3;o.rotation_euler=(V((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=True
def render(n,w,h):
 S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=100;S.render.filepath=os.path.join(d,n+'.png');B.render.render(write_still=True)

render('Pair03',1155,935)




