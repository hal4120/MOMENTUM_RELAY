import bpy as b, numpy as np,os,glob,math
from mathutils import Vector
B=b.ops
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene
rig=next(q for q in s.objects if q.type=='ARMATURE')
s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.resolution_percentage=100
s.world=b.data.worlds.new('white');s.world.color=(1,1,1);s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.8,.85,.95,1);s.view_settings.view_transform='AgX'
B.object.camera_add();cam=b.context.object;s.camera=cam;cam.data.type='ORTHO';cam.data.clip_start=.001
def render(name,pos=(0,-4,0),center=(0,0,0),w=840,h=840,scale=2):
 s.render.resolution_x=w;s.render.resolution_y=h
 cam.data.ortho_scale=scale;cam.location=Vector(pos)+Vector(center);cam.rotation_euler=(-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 s.render.filepath=os.path.abspath('ResourceEdit/PlayerModel/Work/'+name+'.png');B.render.render(write_still=True)
B.object.light_add(type='SUN');b.context.object.data.energy=2;b.context.object.rotation_euler=(.9,-.45,0)
s.render.film_transparent=False;s.render.use_persistent_data=True
a=b.data.actions['AirFlail'];rig.animation_data.action=a;rig.animation_data.action_slot=a.slots[0]
for i,f in enumerate(range(1,97,3)):
 s.frame_set(f);p=rig.pose.bones['LeftHand'];center=rig.matrix_world@(p.head.lerp(p.tail,.45));render('hand/%04d'%(i+1),(3,-2,2),center,600,480,.36)

