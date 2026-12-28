import bpy as b,os,numpy as np
for name in ['Pose15','Mechanic15']:
 b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R15/'+name+'.blend'))
 r=b.data.objects['SmartRigArmature'];S=b.context.scene
 print(name,b.context.mode,len(b.data.actions),len(r.data.bones),len(b.data.objects['Performance'].keys()),'missing',[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(b.path.abspath(i.filepath))])
 if name=='Pose15':continue
 dep=b.context.evaluated_depsgraph_get()
 total=0;outfit=0;bad=[]
 for o in S.objects:
  if o.type!='MESH' or o.hide_viewport:continue
  me=o.evaluated_get(dep).data
  ct=len(me.loop_triangles);total+=ct
  if o.users_collection[0].name[:2] in ['15','16','17','18','19','20']:
   outfit+=ct
   if any(abs(sum(g.weight for g in v.groups)-1)>.001 for v in o.data.vertices):bad.append(o.name)
 print('Total and outfit',total,outfit,'bad weights',bad)
 print('Finger bones',len([p for p in r.pose.bones if 'Hand' in p.name and p.name[-1].isdigit()]))
 loop=b.data.objects['Carabiner']; angles=[]
 for a in b.data.actions:
  r.animation_data.action=a;r.animation_data.action_slot=a.slots[0]
  for t in np.linspace(*a.frame_range,3):
   S.frame_set(int(t))
   angles.append(loop.rotation_euler.x)
   assert all(np.isfinite(np.array(p.matrix)).all() for p in r.pose.bones)
   assert np.isfinite(np.array(b.data.objects['Head | Face and cranium'].matrix_world)).all()
 print('Hinge radians',min(angles),max(angles),'broken',[(o.name,f.data_path) for o in S.objects if o.animation_data for f in o.animation_data.drivers if not f.driver.is_valid])
 print('PASS',len(b.data.actions)*3)




