import bpy as b,os
d=os.path.dirname(os.path.abspath(__file__))
for name in ['GrocerOriginalFace','GrocerOptimized']:
 b.ops.wm.open_mainfile(filepath=d+'/'+name+'.blend')
 S=b.context.scene;c=S.camera
 print(name,'missing',[i.name for i in b.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(b.path.abspath(i.filepath))])
 S.cycles.samples=3;S.render.resolution_x=S.render.resolution_y=490
 c.data.ortho_scale=2.04;c.location=(0,-3,0)
 for i in range(2):
  c.location=(0,3 if i else -3,0);c.rotation_euler=(1.5707963,0,3.14159265*i)
  S.render.filepath=d+'/'+name+str(i)+'.png';b.ops.render.render(write_still=True)
