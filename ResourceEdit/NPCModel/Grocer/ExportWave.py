"""Run in Blender with GrocerRigged.blend open, without saving over the rig."""
import bpy as b, os
from math import radians, sin, pi
from mathutils import Quaternion as Q

s=b.context.scene
r=b.data.objects['NPC_Common_v1']
s.frame_start,s.frame_end=1,91
names=['Clavicle.R','UpperArm.R','Forearm.R','Hand.R']
rest=[r.data.bones[n].matrix_local.to_quaternion() for n in names]
idle={}
for i in range(1,92):
    s.frame_set(i)
    idle[i]=[r.pose.bones[n].rotation_quaternion.copy() for n in names]
r.animation_data.action=r.animation_data.action.copy()
action=r.animation_data.action
action.name='NPC_Wave_R'
for fc in action.layers[0].strips[0].channelbag(action.slots[0]).fcurves:
    if any(n in fc.data_path for n in names):
        for mod in list(fc.modifiers): fc.modifiers.remove(mod)

def ease(t):
    t=max(0,min(t,1))
    return t*t*(3-2*t)

def rot(x=0,y=0,z=0):
    return Q((0,0,1),radians(z)) @ Q((0,1,0),radians(y)) @ Q((1,0,0),radians(x))

for i in range(1,92):
    t=(i-1)/30
    s.frame_set(i)
    # Lift the elbow first. Turn the palm toward -Y and let the wrist trail.
    phase=(t-.57)*2*pi*1.35
    swing=ease((t-.4)/.28)*ease((2.37-t)/.32)
    shoulder=rot(y=6,z=5)
    arm=rot(-48,-13+2*sin(phase)*swing,30)
    fore=rot(y=91+14*sin(phase)*swing) @ rot(x=14) @ rot(x=-90)
    hand=rot(y=10*sin(phase-.53)*swing) @ fore
    parent=Q()
    for j,(n,q,target) in enumerate(zip(names,rest,[shoulder,arm,fore,hand])):
        p=r.pose.bones[n]
        local=q.inverted() @ parent.inverted() @ target @ q
        k=ease((t-.035*j)/.5)*ease((3-t-.025*j)/.62)
        p.rotation_quaternion=idle[i][j].slerp(local,k)
        p.keyframe_insert('rotation_quaternion',frame=i,group=n)
        parent=target
b.ops.object.select_all(action='DESELECT')
r.select_set(True)
b.context.view_layer.objects.active=r
s.frame_set(1)
out=os.path.join(os.path.dirname(__file__),'GrocerWave.fbx')
b.ops.export_scene.fbx(filepath=out,use_selection=True,object_types={'ARMATURE'},
    add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,
    bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0,apply_scale_options='FBX_SCALE_ALL')
