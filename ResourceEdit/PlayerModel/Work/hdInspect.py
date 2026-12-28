import bpy as b,os,glob,math,numpy as np
from mathutils import Vector,Matrix
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');ref=next(o for o in s.objects if o.type=='MESH')
def coords(q):
 a=np.empty(len(q.data.vertices)*3,dtype='f');q.data.vertices.foreach_get('co',a);return a.reshape(-1,3)@np.array(q.matrix_world)[:3,:3].T+np.array(q.matrix_world)[:3,3]
old=set(b.data.objects);ims=set(b.data.images)
B.import_scene.fbx(filepath=os.path.abspath(glob.glob('ResourceEdit/PlayerModel/Work/HDSource/*/*.fbx')[0]),use_image_search=False)
q=next(o for o in s.objects if o not in old and o.type=='MESH')
m=q.data;v=coords(q)
v[:,2]-=v[:,2].min();v*=1.9/v[:,2].max()
v[:,0]+=.000306
v[:,1]+=.00035
for x in [v,coords(ref)]:
 for a in [.54,.56,.57,.58,.59,.60,.61,.62,.63,.64]:
  t=x[abs(x[:,0]-a)<.003,1:]
  if len(t):print(a,t.min(0).round(3),t.max(0).round(3))
print('groups',[g.name for g in ref.vertex_groups][:30])
for k in ['Totta','KomaWake']:
 with b.data.libraries.load(os.path.abspath('ResourceEdit/PlayerModel/Animation/'+k+'.blend')) as (src,dst):print(k,src.actions)
before=set(b.data.objects)
B.import_scene.fbx(filepath='C:/Users/PC_User/Downloads/Meshy_AI_Adventure_Mechanic_20261227_part-segmentation_split.fbx',use_image_search=False)
parts=[o for o in s.objects if o not in before and o.type=='MESH']
from mathutils.kdtree import KDTree
kd=KDTree(sum(len(o.data.vertices) for o in parts))
for o in parts:
 w=coords(o)*25.333333
 idx=int(o.name.split('part')[-1])
 print(idx,w.min(0).round(3),w.max(0).round(3),flush=True)
 for pt in w:kd.insert(pt,idx)
kd.balance()
ids=np.fromiter((kd.find(pt)[1] for pt in v),dtype=np.int32,count=len(v))
np.save('ResourceEdit/PlayerModel/Work/HDSource/regions.npy',ids)
print(np.bincount(ids))

