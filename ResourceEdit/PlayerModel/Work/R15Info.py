import bpy as b,numpy as np
r=b.data.objects['SmartRigArmature'];r.data.pose_position='REST';b.context.scene.frame_set(1)
from mathutils import Vector
D={}
for o in b.context.scene.objects:
 if o.type!='MESH' or o.hide_viewport:continue
 m=o.data.materials[0].name if o.data.materials else ''
 k=o.animation_data and o.animation_data.drivers and o.parent_type!='BONE'
 if k or any(x in o.name.lower() for x in ['iris','eye','lash','brow','pupil','lip','mouth','lid','face |']) or 'glass' in m:
  D.setdefault((m if not k else 'KIT '+m),[]).extend([tuple(o.matrix_world@Vector(v)) for v in o.bound_box])
for m,a in D.items(): print(m,np.round(np.min(a,0),3),np.round(np.max(a,0),3))
print(list(b.data.objects['Performance'].keys()))
q=max((o for o in b.context.scene.objects if o.type=='MESH'),key=lambda o:len(o.data.vertices))
print(q.name,q.matrix_world)
print(r.data.bones['LeftUpLeg'].matrix_local)
for o in b.context.scene.objects:
 if o.name.startswith('Cornea'):print(o.name,o.data.materials[0].name, o.matrix_world@Vector(o.bound_box[0]))
