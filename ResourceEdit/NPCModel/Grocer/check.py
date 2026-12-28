import bpy as b,os
d=os.path.abspath('ResourceEdit/NPCModel/Grocer')
b.ops.wm.open_mainfile(filepath=d+'/GrocerRebuilt.blend')
S=b.context.scene
p=b.data.objects['Performance'];p['LookX']=.75;p.update_tag();b.context.view_layer.update()
print('MISSING', [i.name for i in b.data.images if i.source=='FILE' and not i.packed_file and not os.path.exists(b.path.abspath(i.filepath))])
S.render.filepath=d+'/Look.png';b.ops.render.render(write_still=True)
S.camera.data.ortho_scale=2.17;S.camera.location.z=.92;S.render.filepath=d+'/Whole.png';b.ops.render.render(write_still=True)
