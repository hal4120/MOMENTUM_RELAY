import bpy as b,os
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead')
b.ops.wm.open_mainfile(filepath=root+'/MechanicHead.blend')
c=b.data.objects['Expression']
for k in c.keys():c[k]=1.
c.update_tag();b.context.view_layer.update()
for n in ['Eye.L','Eye.R','Lid.L','Lid.R','Smile','Lower lip']:
 o=b.data.objects[n];print(n,o.data.shape_keys.key_blocks[1].value)
print(b.data.objects['Iris.L'].location[:])
