import bpy as b,os
for n in [11,12]:
 b.ops.wm.open_mainfile(filepath=os.path.abspath(f'ResourceEdit/PlayerModel/OpeningHead/R{n}/Acting{n}.blend'))
 S=b.context.scene;S.frame_set(132)
 deps=b.context.evaluated_depsgraph_get()
 total=0;face=0
 for o in S.objects:
  if o.type!='MESH' or o.hide_render or o.hide_viewport:continue
  mesh=o.evaluated_get(deps).data
  tris=sum(len(p.vertices)-2 for p in mesh.polygons)
  total+=tris
  if o.name.startswith('Head |'):face=tris
 print('R',n,'viewport triangles',total,'face',face,'smile',b.data.objects['Performance']['Smile'],'blink',b.data.objects['Performance']['Blink.L'])



