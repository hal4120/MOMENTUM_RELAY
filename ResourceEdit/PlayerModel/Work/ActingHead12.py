import bpy as b,os,bmesh,numpy as np
b.ops.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R12/Mechanic12.blend'))
S=b.context.scene
ctrl=b.data.objects['Performance'];print(list(ctrl.keys()))
o=b.data.objects['Head | Face and cranium'];m=o.data
bm=bmesh.new();bm.from_mesh(m);print('boundary edges',sum(x.is_boundary for x in bm.edges),'noncontig',sum(not x.is_contiguous and not x.is_boundary for x in bm.edges))
f=np.array([list(p.vertices) for p in m.polygons if len(p.vertices)==4])
ks=m.shape_keys.key_blocks
p=np.array([a.co[:] for a in ks[0].data]);diff=[np.array([a.co[:] for a in k.data])-p for k in list(ks)[1:]]
def normals(a):return np.cross(a[f[:,2]]-a[f[:,0]],a[f[:,3]]-a[f[:,1]])
ref=normals(p)
bad=[]
for i in ctrl.keys():
 ctrl[i]=-1. if i.startswith(('Corner','Brow')) else 1.;ctrl.update_tag();b.context.view_layer.update()
 
 ctrl[i]=0.
 A=p+sum(k.value*d for k,d in zip(list(ks)[1:],diff))
 bad.append(((normals(A)*ref).sum(axis=1)<=0).sum())
print('max reversed',max(bad),'quads',len(f))

root=os.path.dirname(b.data.filepath)
S.render.use_persistent_data=True
S.render.resolution_x=S.render.resolution_y=620;S.cycles.samples=10
poses={}
for n,vals in [('Wink',{'Blink.L':1,'Corner.R':.85,'Smile':.4}),('Sad',{'Corner.L':-1,'Corner.R':-1,'BrowTilt.R':-1,'BrowTilt.L':-1,'LookZ':-.7,'LipSeal':.76}),('Happy',{'Smile':1,'Blink.L':1,'Blink.R':1,'Jaw':.47}),('Oh',{'Jaw':1,'Round':1,'Wide.L':1,'Wide.R':1,'BrowHeight.L':1,'BrowHeight.R':1})]:
 poses[n]=vals
 for k in ctrl.keys():ctrl[k]=float(vals.get(k,0))
 ctrl.update_tag();b.context.view_layer.update()
 print(n,[(k.name,k.value) for k in ks if k.value],flush=True)
 S.render.filepath=root+'/'+n+'.png';b.ops.render.render(write_still=True)
poses.update(Rest={},Blink={'Blink.L':1,'Blink.R':1},Look={'LookX':.82,'LookZ':.18},Wink={'Blink.L':1,'Corner.R':.85,'BrowHeight.R':.8,'Smile':.4},Smile={'Smile':.8})
S.frame_start=1;S.frame_end=168;S.render.fps=24
for t,n in [(1,'Rest'),(11,'Rest'),(14,'Blink'),(17,'Rest'),(24,'Look'),(36,'Look'),(45,'Oh'),(54,'Oh'),(68,'Sad'),(83,'Sad'),(94,'Rest'),(104,'Smile'),(109,'Wink'),(115,'Wink'),(120,'Smile'),(132,'Happy'),(148,'Happy'),(158,'Smile'),(168,'Rest')]:
 S.timeline_markers.new(n,frame=t)
 for k in ctrl.keys():
  ctrl[k]=float(poses[n].get(k,0))
  ctrl.keyframe_insert(data_path='["'+k+'"]',frame=t)
S.frame_set(1);S.render.filepath='//Preview/'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=root+'/Acting12.blend')
bad=[]
for i in range(1,169):
 S.frame_set(i)
 A=p+sum(k.value*d for k,d in zip(list(ks)[1:],diff))
 bad.append(((normals(A)*ref).sum(axis=1)<=0).sum())
print('animation max reversed',max(bad))

