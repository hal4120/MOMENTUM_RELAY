import bpy as b,os,math
from mathutils import Vector as V, Matrix as M,Quaternion as Q
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'))
s=b.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');p=r.pose.bones
q=next(o for o in s.objects if o.type=='MESH')
m=q.data
assert len(m.materials)==1
mat=m.materials[0].copy();mat.name='GloveHem'
mat.use_nodes=True
nt=mat.node_tree
# Procedural cross-section: charcoal, rolled hem, contact shade, skin.
ramp=nt.nodes.new('ShaderNodeValToRGB')
stops=[(0,'222326'),(.39,'1c1d20'),(.434,'0f1015'),(.449,'35343b'),(.459,'38373e'),(.477,'232329'),(.494,'100f15'),(.50,'100f15'),(.507,'d29e87'),(.54,'f6c9ad'),(.60,'ffd9be'),(1,'ffd9be')]
for i,(t,rgb) in enumerate(stops):
 e=ramp.color_ramp.elements[i] if i<2 else ramp.color_ramp.elements.new(t)
 e.position=t;e.color=tuple((x/255)**2.2 for x in bytes.fromhex(rgb))+(1,)
tex=b.data.images.new('GloveHem',width=256,height=32,alpha=False,float_buffer=True)
tex.colorspace_settings.name='Linear Rec.709'
tex.pixels[:]=[v for x in range(256) for v in ramp.color_ramp.evaluate((x+.5)/256)]*32
tex.filepath_raw=os.path.abspath('ResourceEdit/PlayerModel/Texture/GloveHem.png')
tex.file_format='PNG'
view=s.view_settings.view_transform;s.view_settings.view_transform='Standard'
s.render.image_settings.file_format='PNG'
tex.save_render(tex.filepath_raw,scene=s)
s.view_settings.view_transform=view
nt.nodes.remove(ramp)
for n in list(nt.nodes):
 if n.type in ['TEX_IMAGE','NORMAL_MAP']:nt.nodes.remove(n)
node=nt.nodes.new('ShaderNodeTexImage')
node.image=b.data.images.load(tex.filepath_raw)
nt.links.new(node.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
b.data.images.remove(tex)
m.materials.append(mat)
axes=[]
for k,d in zip(['Index','Middle','Ring','Pinky','Thumb'],[.018,.018,.021,.021,.051]):
 a=r.data.bones['RightHand'+k+'1']
 start=r.matrix_world@a.head_local
 axis=(r.matrix_world@a.tail_local-start).normalized()
 axes.append((start,axis,d))
def dist(v):
 x,y,z=v.co
 if abs(x)<.646:return -1
 pt=V((-abs(x),y,z))
 result=[]
 for start,axis,d in axes:
  off=pt-start;t=off.dot(axis)
  result.append(((off-axis*max(0,t)).length,t-d))
 return min(result)[1]
ds=[dist(v) for v in m.vertices]
uv=m.uv_layers.active.data
for f in m.polygons:
 vals=[ds[i] for i in f.vertices]
 if max(vals)<-.016:continue
 if min(vals)<-.05:continue
 f.material_index=len(m.materials)-1
 for l,t in zip(f.loop_indices,vals):
  uv[l].uv=(min(.99,max(.01,.5+t/.052)),.5)
print(sum(f.material_index==len(m.materials)-1 for f in m.polygons))
b.context.preferences.filepaths.save_version=0
B.wm.save_as_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.blend'),relative_remap=True)
for l in list(q.data.materials[0].node_tree.links):
 if l.to_socket.name=='Normal':q.data.materials[0].node_tree.links.remove(l)
r.data.pose_position='REST'
B.object.select_all(action='DESELECT');b.context.view_layer.objects.active=r;r.select_set(True);q.select_set(True)
B.export_scene.fbx(filepath=os.path.abspath('ResourceEdit/PlayerModel/PlayerModel.fbx'),use_selection=True,add_leaf_bones=False,bake_anim=False,path_mode='RELATIVE',object_types={'MESH','ARMATURE'},use_triangles=True,apply_scale_options='FBX_SCALE_ALL')
