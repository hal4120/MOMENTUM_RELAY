import bpy as b,os,math,numpy as np
from mathutils import Vector,Quaternion
root=os.path.abspath('ResourceEdit/PlayerModel/HD')
B=b.ops;B.wm.open_mainfile(filepath=root+'/PlayerHD.blend')
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');q=next(o for o in s.objects if o.type=='MESH');m=q.data
def log(*args):print(*args,flush=True)
for mat in m.materials:
 nt=mat.node_tree
 for link in nt.links:
  if link.to_socket.name=='Base Color':nt.nodes.active=link.from_node
s.render.engine='BLENDER_WORKBENCH'
sh=s.display.shading;sh.light='STUDIO';sh.color_type='TEXTURE';sh.show_cavity=True;sh.cavity_type='WORLD';sh.curvature_ridge_factor=1.1
s.view_settings.view_transform='Standard'
s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
B.object.camera_add();cam=b.context.object;s.camera=cam
cam.data.type='ORTHO'
def shot(action,frame,center,off,size,label,w=1000,h=1000):
 a=b.data.actions[action];r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];s.frame_set(frame)
 cam.location=Vector(center)+Vector(off);cam.rotation_euler=(-Vector(off)).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=size
 s.render.resolution_x=w;s.render.resolution_y=h
 s.render.filepath=root+'/'+label+'.png';B.render.render(write_still=True)
s.display.render_aa='8'
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98
s.render.resolution_x=920;s.render.resolution_y=1080
s.render.fps=60
a=b.data.actions['Run'];r.animation_data.action=a;r.animation_data.action_slot=a.slots[0]
cam.data.ortho_scale=2.28
for f in range(1,116):
 angle=-1.05+(f-1)*2.1/114
 delta=Vector((4*math.sin(angle),4*math.cos(angle),.9))
 cam.location=Vector((0,0,.945))+delta;cam.rotation_euler=(-delta).to_track_quat('-Z','Y').to_euler()
 cam.keyframe_insert('location',frame=f);cam.keyframe_insert('rotation_euler',frame=f)
s.frame_start=1;s.frame_end=114
# Sample the original run on a loop at half speed to inspect the attachments.
b.app.handlers.frame_change_pre.clear()
strip=r.animation_data.nla_tracks.new().strips.new('Run',1,a)
strip.repeat=3
r.animation_data.action=None
s.render.fps=30;s.render.filepath=os.path.abspath('ResourceEdit/PlayerModel/Work/HDSource/Run')
B.render.render(animation=True)
