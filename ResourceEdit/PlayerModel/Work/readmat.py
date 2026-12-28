import bpy as b,os,math
from mathutils import Vector as V, Matrix as M,Quaternion as Q
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');p=r.pose.bones
for a in next(o for o in s.objects if o.type=='MESH').data.materials:
 print(a.name,a.diffuse_color[:],[(k.name,k.default_value[:]) for k in a.node_tree.nodes.get('Principled BSDF').inputs if k.name in ['Base Color','Emission Color']])
 print([(l.from_node.name,l.to_socket.name) for l in a.node_tree.links])
