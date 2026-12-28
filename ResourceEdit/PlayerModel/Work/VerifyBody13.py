import bpy as b,os,numpy as np
for name in ['Pose13','Mechanic13']:
 b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R13/'+name+'.blend'))
 r=b.data.objects['SmartRigArmature'];S=b.context.scene
 print(name,b.context.mode,len(b.data.actions),len(r.data.bones),len(b.data.objects['Performance'].keys()),'missing',[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(b.path.abspath(i.filepath))])
 if name=='Pose13':continue
 for a in b.data.actions:
  r.animation_data.action=a;r.animation_data.action_slot=a.slots[0]
  for t in np.linspace(*a.frame_range,3):
   S.frame_set(int(t))
   assert all(np.isfinite(np.array(p.matrix)).all() for p in r.pose.bones)
   assert np.isfinite(np.array(b.data.objects['Head | Face and cranium'].matrix_world)).all()
 print('PASS',len(b.data.actions)*3)
