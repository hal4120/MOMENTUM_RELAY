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
shot('Idle',1,(0,0,.94),(.85,-4,.25),2.24,'Look',770,1100)
shot('KomaWake',171,(0,-.15,1.4),(1,-4,1),.95,'Detail')
shot('Run',10,(0,0,1),(2,4,1),2.3,'Motion',800,1000)
shot('Idle',1,(0,-.145,1.307),(.25,-4,.3),.68,'Jacket',1100,870)

