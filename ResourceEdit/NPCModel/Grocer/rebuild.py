import bpy as b,os,glob,bmesh
from mathutils import Matrix,Vector as V
from math import *
B=b.ops;d=os.path.dirname(os.path.abspath(__file__))
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R12/Mechanic12.blend'))
S=b.context.scene
for a in list(S.objects):
 if a.users_collection[0].name[:2] not in ('01','02','03','04') or a.name=='Neck':b.data.objects.remove(a,do_unlink=True)
ctrl=b.data.objects['Performance'];ctrl.animation_data_clear()
for k in ctrl.keys():ctrl[k]=0.
ctrl['Smile']=.17;ctrl['Wide.L']=.0;ctrl['Wide.R']=.0
source=open(d+'/grocer.py',encoding='utf-8-sig').read()
exec(source[source.index('def mat('):source.index("shell('Face'")])
skin=mat('Warm complexion','da935d')
for name in ['Head | Face and cranium','Ear.L','Ear.R']:
 a=b.data.objects[name];a.data.materials[0]=skin
 if name.startswith('Head'):
  for key in a.data.shape_keys.key_blocks:
   for v in key.data:
    z=v.co.z+a.location.z
    v.co.x*=1+.21*exp(-((z-1.61)/.044)**2)
for a in list(S.objects):
 if a.type=='MESH':
  a.location.x*=1.15;a.scale.x*=1.15
  if a.name.startswith('Brow'):
   a.scale.z*=4.2;a.data.materials[0]=hair
B.import_scene.fbx(filepath=glob.glob(d+'/Source/*/*.fbx')[0])
body=max((a for a in S.objects if a.type=='MESH'),key=lambda a:len(a.data.vertices))
me=body.data;me.transform(body.matrix_world);body.parent=None;body.matrix_world=Matrix.Identity(4)
bm=bmesh.new();bm.from_mesh(me)
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>.594],context='VERTS')
bm.to_mesh(me);bm.free();body.location=(0,-.08,.932);body.name='Market | Original body'
for s in [-1,1]:
 def path(n,m,p,r):return cord(n,m,[(s*x,y,z) for x,y,z in p],r)
 for i in range(3):
  path('Moustache',hair,[(0,-18,144),(2,-19,144-i*.42),(5,-18,143.5-i*.62),(8,-15,142.7-i*.12),(9.5,-12,144.5+i*.53)],[1.3,2.3,2.62,1.8,.05])
 for i in range(9):
  a=.95+i*.27;x=12*sin(a);y=-12*cos(a)+.5
  path('Locks',hair,[(x*.88,y,162),(x,y,155),(x*1.04,y,151-i*.59),(x*1.1,y,148-i*.74),(x*1.24,y-.8,150-i*.65)],[2.6,3.7,3.15,2,.08])
 path('Side curl',hair,[(10,-7,159),(12,-8,155),(13,-7,153),(15,-6,154)],[2.3,2.4,1.5,.08])
ball('Back hair',hair,0,3,152,12.8,9,12,N=36)
ball('Nose',skin,0,-18.1,145.9,3.15,2.7,2.23,N=32)
exec(source[source.index("shell('Flat cap'"):source.index("shell('Shirt'")])
for a in list(col.objects):
 if a.type!='MESH':continue
 a.data.transform(a.matrix_basis);a.matrix_basis=Matrix.Identity(4)
 for v in a.data.vertices:
  x,y,z=v.co
  if a.name.startswith(('Flat cap','Peak','Cap piping','Button')):
   x*=.84;z=156.6+(z-159)*.79-y*.22;y*=.88
   if a.name.startswith('Peak'):z+=1.1-.021*x*x
  v.co=(x,y,z)
root.scale=(.01,)*3;root.location=(0,0,.184);root.name='Market | Groom'
for a in list(S.objects):
 if a!=body and not a.parent:a.location.y+=.031
for a in list(S.objects):
 if a.name.startswith('Brow'):
  for k in (a.data.shape_keys.key_blocks if a.data.shape_keys else []):
   for v in k.data:v.co.z*=1.12
for v in me.vertices:
 x,y,z=v.co
 if z>.557 and abs(x)<.164:
  f=min(1,(z-.557)/.034)
  v.co.x*=1-.32*f
  v.co.y=y*(1-.72*f)+.034*f
  v.co.z+=.024*f
me.update()
neck=shell('Neck join',skin,[(132,-5,5,4),(134,-5,7,6),(138,-5,7.45,7),(145,-5,7.55,7.5),(147,-5,7,6)])
# Match the neck to the chest at the open shirt.
nm=skin.copy();nm.name='Neck gradient';neck.data.materials[0]=nm
nt=nm.node_tree
tex=nt.nodes.new('ShaderNodeTexCoord');sep=nt.nodes.new('ShaderNodeSeparateXYZ');ramp=nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tex.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs['Z'],ramp.inputs[0])
lo,hi=ramp.color_ramp.elements;lo.position=.19;lo.color=(.88,.44,.26,1);hi.position=.68;hi.color=skin.diffuse_color
nt.links.new(ramp.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
S.world=b.data.worlds.new('Studio');S.world.color=(.75,.75,.75)
B.object.light_add(type='AREA',location=(-2,-3,4));a=b.context.object;a.data.energy=240;a.data.size=4;a.rotation_euler=(V((0,0,1.6))-a.location).to_track_quat('-Z','Y').to_euler()
B.object.camera_add(location=(0,-3,1.65));c=b.context.object;S.camera=c;c.rotation_euler=(pi/2,0,0);c.data.type='ORTHO';c.data.ortho_scale=.54
S.render.engine='CYCLES';S.cycles.samples=4;S.render.resolution_percentage=100;S.render.resolution_x=540;S.render.resolution_y=510
S.render.film_transparent=False;S.render.use_border=False;S.render.image_settings.file_format='PNG';S.render.use_compositing=False
def render(n):
 S.render.filepath=d+'/'+n+'.png';B.render.render(write_still=True)
B.object.select_all(action='DESELECT')
ctrl.select_set(True);b.context.view_layer.objects.active=ctrl
B.file.pack_all()
B.wm.save_as_mainfile(filepath=d+'/GrocerRebuilt.blend',compress=True)
render('NewFace')
ctrl['Blink.L']=1.;ctrl['Blink.R']=1.;ctrl.update_tag();b.context.view_layer.update()
render('Shut')
ctrl['Blink.L']=0.;ctrl['Blink.R']=0.;ctrl.update_tag();b.context.view_layer.update()
c.location=(3,-.9,1.65);c.rotation_euler=(V((0,0,1.65))-c.location).to_track_quat('-Z','Y').to_euler()
render('NewSide')




