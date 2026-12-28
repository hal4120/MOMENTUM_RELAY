import bpy as b,numpy as np,os,math
from math import sin,cos,pi,sqrt,exp
from mathutils import Vector
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/HD/PlayerHD.blend'))
S=b.context.scene;q=next(o for o in S.objects if o.type=='MESH');m=q.data
def arr(data,name,n,t='f'):
 a=np.empty(len(data)*n,dtype=t);data.foreach_get(name,a);return a.reshape(-1,n)
v=arr(m.vertices,'co',3)*1000;i=arr(m.loops,'vertex_index',1,'i').ravel()
part=arr(m.attributes['MeshyPart'].data,'value',1,'i').ravel()

root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R02');os.makedirs(root,exist_ok=True)
uv=arr(m.uv_layers.active.data,'uv',2)
im=b.data.images.load(os.path.abspath('ResourceEdit/PlayerModel/HD/Texture/Cloth.png'))
w,h=im.size[:];pix=np.empty(w*h*4,'f');im.pixels.foreach_get(pix)
# Extract HD head with original UV seams.
start=arr(m.polygons,'loop_start',1,'i').ravel()
counts=arr(m.polygons,'loop_total',1,'i').ravel()
idx=np.where((part[i[start]]==5)&(v[i[start],2]>1545))[0]
loops=np.concatenate([np.arange(start[j],start[j]+counts[j]) for j in idx])
vid,inv=np.unique(i[loops],return_inverse=True);v=v[vid];uv=uv[loops]
faces=np.split(inv,np.cumsum(counts[idx])[:-1])
col=pix.reshape(h,w,4)[(uv[:,1]*h).astype(int)%h,(uv[:,0]*w).astype(int)%w,:3]
vc=np.zeros_like(v);vc[inv]=col
B.wm.read_factory_settings(use_empty=True);S=b.context.scene

def group(n):
 c=b.data.collections.new(n);S.collection.children.link(c);return c
base=group('01 | Original HD silhouette');eyes=group('02 | Orbital loops');lips=group('03 | Lip loops');rig=group('04 | Performance');studio=group('05 | Studio')
def mat(n,c,rough=.65):
 m=b.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.18;m.diffuse_color=(*c,1);return m
def make(n,pts,fs,material,g):
 me=b.data.meshes.new(n);me.from_pydata((np.asarray(pts)*.001).tolist(),[],fs);me.update()
 o=b.data.objects.new(n,me);g.objects.link(o);me.materials.append(material);me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool));return o
tex=mat('Original | Cloth',(1,.7,.53));nt=tex.node_tree;tn=nt.nodes.new('ShaderNodeTexImage');tn.location=(-400,200);tn.image=b.data.images.load(os.path.abspath('ResourceEdit/PlayerModel/HD/Texture/Cloth.png'));tn.image.pack();nt.links.new(tn.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
def hd(n,P):
 o=make(n,P,faces,tex,base);o.data.uv_layers.new().data.foreach_set('uv',uv.ravel());return o
source=hd('HD | Reference',v);source.hide_render=True;source.hide_set(True)
skin=mat('Skin',(1,.699,.53));lash=mat('Eyeliner',(.025,.013,.015));rose=mat('Vermilion',(.94,.545,.43));inside=mat('Oral cavity',(.75,.305,.246));scl=mat('Porcelain',(.98,.935,.88))
ctrl=b.data.objects.new('Performance',None);rig.objects.link(ctrl);ctrl.empty_display_size=.02;ctrl.location=(.24,0,1.58)
for k in ['Blink.L','Blink.R','Smile','LookX','LookZ','Jaw']:
 ctrl[k]=0.;ctrl.id_properties_ui(k).update(min=-1 if 'Look' in k else 0,max=1)
def driver(o,prop,key,expr='v',ix=None):
 f=o.driver_add(prop) if ix==None else o.driver_add(prop,ix);d=f.driver;var=d.variables.new();var.name='v';var.targets[0].id=ctrl;var.targets[0].data_path='["'+key+'"]';d.expression=expr
def shape(o,key,pts):
 if not o.data.shape_keys:o.shape_key_add(name='Basis')
 k=o.shape_key_add(name=key);k.data.foreach_set('co',(np.array(pts,dtype='f')*.001).ravel());driver(k,'value',key)
# Front surface in mm, fitted to the rest pose.
def depth(x,z):
 x=abs(x)
 if z>1642:
  return np.interp(x,[0,10,20,30,40,50,60,70,80,90],[178,175,170,164,158,155,154,149,144,134])+max(0,1664-z)*.21+max(0,z-1686)*.19
 return np.interp(z,[1575,1585,1595,1603,1613,1625,1638],[159,165,172,175,182,186,190])-.016*x*x
# Feather the transition to the original textured surface.
nt=skin.node_tree;att=nt.nodes.new('ShaderNodeAttribute');att.attribute_name='Transition';att.location=(-460,-150)
nt.links.new(att.outputs['Fac'],nt.nodes.get('Principled BSDF').inputs['Alpha'])
P=v.copy();x,y,z=v.T;X=np.abs(x)
for iseye in [True,False]:
 if iseye:
  r=np.hypot((X-48)/33,(z-1676)/26)
  mask=(y<-128)&(y>-171)&(r<1.21)&((X>31)|(y>-167))
 else:
  r=np.hypot(x/34,(z-1607)/14);mask=(r<1.3)&(y<-130)
 P[mask,1]+=np.clip(( .97-r[mask])/.26,0,1)*6
shell=hd('Mechanic | Rest',P)
shell.data.normals_split_custom_set_from_vertices(arr(source.data.vertices,'normal',3).tolist())
for o in (source,shell):
 for vert in o.data.vertices:
  if vert.co.z<1.557:vert.co.z=1.55
N=96
def patch(n,fn,rings,mt,g,keys,rev=False):
 def coords(key):return [fn(i*2*pi/N,t,key) for t in rings for i in range(N)]
 fs=[]
 for j in range(len(rings)-1):
  for i in range(N):
   a=j*N+i;d=j*N+(i+1)%N;f=(a,a+N,d+N,d);fs.append(f[::-1] if rev else f)
 o=make(n,coords(''),fs,mt,g)
 if mt==skin:
  att=o.data.attributes.new('Transition','FLOAT','POINT')
  fade=np.clip((1-np.array(rings))/.43,0,1);fade=fade*fade*(3-2*fade)
  att.data.foreach_set('value',np.repeat(fade,N).astype('f'))
  o.visible_shadow=False
  pos=np.array(coords(''));norm=np.zeros_like(pos);norm[:,1]=-1
  norm[:,0]=pos[:,0]*.009 if g==eyes else pos[:,0]*.032
  norm[:,2]=(pos[:,2]-1675)*.003 if g==eyes else -.36
  norm/=np.linalg.norm(norm,axis=1)[:,None]
  o.data.normals_split_custom_set_from_vertices(norm.tolist())
 for k in keys:shape(o,k,coords(k))
 return o

for s,side in [(1,'L'),(-1,'R')]:
 blink='Blink.'+side
 def edge(a,k):
  c=cos(a);f=sin(a);x=s*(48+28*c)
  z=1674-1.7*c+(18.1 if f>0 else 18.4)*f
  if k==blink:z=1675-.8*c-5*f*f+.12*f
  if k=='Smile':z+=max(0,-f)*3.7+1.25*(c+1)
  return x,z
 def lens(x,z):
  return 164-.008*(abs(x)-48)**2-.004*(z-1675)**2-.31*(abs(x)-48)
 def orbit(a,t,k):
  x,z=edge(a,k);x1=s*(48+39*cos(a));z1=1676+33*sin(a)
  x=x*(1-t)+x1*t;z=z*(1-t)+z1*t
  w=t*t*(3-2*t)
  return x,-((lens(x,z)+1.06)*(1-w)+(depth(x,z)+2.6)*w+1.05*sin(pi*t)),z
 patch('Lids.'+side,orbit,np.linspace(0,1,14),skin,eyes,[blink,'Smile'],s<0)
 def line(a,t,k):
  x,z=edge(a,k);f=sin(a);c=cos(a)
  r=(.008+max(f,0)**.55*4.7+2.85*max(c,0)**8) if k!=blink else (.55+abs(f)*.77)
  z+=r*t*(1 if f>=0 else -1);x+=s*c*t*.62
  return x,-lens(x,z)-2.15-3.4*t,z
 patch('Lashes.'+side,line,[-.12,0,.32,.65,1],lash,eyes,[blink,'Smile'],s<0)
 target=b.data.objects.new('Gaze.'+side,None);rig.objects.link(target);target.empty_display_size=.002
 driver(target,'location','LookX',str(s*.045)+'+.006*v',0);driver(target,'location','LookZ','1.676+.004*v',2)
 iris=scl.copy();iris.name='Amber.'+side;nt=iris.node_tree
 def node(typ,x,y):
  n=nt.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
 co=node('TexCoord',-1300,0);co.object=target
 scale=node('VectorMath',-1090,0);scale.operation='MULTIPLY';scale.inputs[1].default_value=(64,0,43);nt.links.new(co.outputs['Object'],scale.inputs[0])
 def radial(offset,stops,y):
  l=node('VectorMath',-850,y);l.operation='DISTANCE';l.inputs[1].default_value=offset;nt.links.new(scale.outputs[0],l.inputs[0])
  r=node('ValToRGB',-620,y);r.color_ramp.elements.remove(r.color_ramp.elements[1])
  for j,(t,h) in enumerate(stops):
   e=r.color_ramp.elements.new(t) if j else r.color_ramp.elements[0];e.position=t;e.color=(*h,1)
  nt.links.new(l.outputs['Value'],r.inputs[0]);return r.outputs[0]
 out=radial((0,0,.16),[(0,(.013,.007,.012)),(.61,(.019,.011,.012)),(.68,(.21,.083,.022)),(.82,(1,.672,.19)),(.9,(.51,.25,.05)),(.955,(.44,.23,.067)),(.986,(.045,.02,.02)),(1,(1,.953,.93))],0)
 split=node('SeparateXYZ',-850,230);nt.links.new(scale.outputs[0],split.inputs[0])
 shade=node('MapRange',-630,260)
 for ix,value in enumerate([-.68,.24,1,.065],1):shade.inputs[ix].default_value=value
 nt.links.new(split.outputs[2],shade.inputs[0])
 tint=node('MixRGB',-310,240);tint.blend_type='MULTIPLY';tint.inputs[0].default_value=1;nt.links.new(out,tint.inputs[1]);nt.links.new(shade.outputs[0],tint.inputs[2])
 fac=radial((0,0,.16),[(0,(1,1,1)),(.93,(1,1,1)),(1,(0,0,0))],560)
 combine=node('MixRGB',-120,320);nt.links.new(fac,combine.inputs[0]);nt.links.new(out,combine.inputs[1]);nt.links.new(tint.outputs[0],combine.inputs[2]);out=combine.outputs[0]
 for j,(dx,dz,r) in enumerate([(-.46,.37,.188),(.36,-.53,.068)]):
  mask=radial((dx,0,dz),[(0,(1,1,1)),(r*.75,(1,1,1)),(r,(0,0,0))],-300*(j+1))
  mix=node('MixRGB',-320+j*165,-180);mix.blend_type='ADD';mix.inputs[0].default_value=1;nt.links.new(out,mix.inputs[1]);nt.links.new(mask,mix.inputs[2]);out=mix.outputs[0]
 nt.links.new(out,nt.nodes.get('Principled BSDF').inputs[0])
 def eyeball(a,t,k):
  x=s*(48+28.7*t*cos(a));z=1674+21*t*sin(a)-1.7*t*cos(a)
  return (x,-lens(x,z)+5,1675+(z-1675)*.06) if k==blink else (x,-lens(x,z),z)
 patch('Cornea.'+side,eyeball,np.linspace(.0001,1,24),iris,eyes,[blink],s<0)
def mouth(a,t,k):
 c=cos(a);f=sin(a);sm=k=='Smile';jaw=k=='Jaw'
 x=(24+3*sm)*c;z=1605+(4.8+3.6*sm)*c*c+f*(4.4+1.6*sm+(2 if f>0 else 9)*jaw)
 x=x*(1-t)+43*c*t;z=z*(1-t)+(1607+20*f)*t
 return x,-depth(x,z)-3.3-.92*exp(-((t-.17)/.15)**2),z
keys=['Smile','Jaw']
patch('Perioral',mouth,np.linspace(.2,1,16),skin,lips,keys)
patch('Lip rim',mouth,np.linspace(0,.2,6),rose,lips,keys)
def cavity(a,t,k):
 x,y,z=mouth(a,0,k);return x*t,-depth(x*t,1605+(z-1605)*t)-3.35,1605+(z-1605)*t
inner=patch('Mouth interior',cavity,np.linspace(.0001,1,10),inside,lips,keys)
inner.visible_shadow=False
def teeth(a,t,k):
 x,y,z=mouth(a,0,k);return x,y-.25,z-max(0,sin(a))*(0.38+1.6*(k=='Smile')+2*(k=='Jaw'))*t
patch('Upper teeth',teeth,[0,.5,1],scl,lips,keys)

def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,w,size,hue in [((-.42,-.65,2.14),8,.58,(1,.88,.76)),((.52,-.42,1.72),5,.5,(.8,.89,1)),((.2,.44,2.1),12,.4,(1,.9,.75))]:
 B.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=w;o.data.shape='DISK';o.data.size=size;o.data.color=hue;aim(o,(0,-.12,1.68))
S.world=b.data.worlds.new('Studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.28,.36,.41,1)
B.object.camera_add();cam=b.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.48;cam.data.clip_start=.001
S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;S.render.resolution_x=S.render.resolution_y=800;S.render.resolution_percentage=100
def pose(a,k,g,h):
 cam.location=(sin(a),-cos(a)-.07,1.747);aim(cam,(.023,-.07,1.72))
 for key,val in zip(['Blink.L','Blink.R','Smile','LookX'],(k,k,g,h)):ctrl[key]=float(val)
 ctrl.update_tag();b.context.view_layer.update()
pose(.32,0,0,0);B.object.select_all(action='DESELECT');ctrl.select_set(True);b.context.view_layer.objects.active=ctrl
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  a=area.spaces.active;a.region_3d.view_perspective='CAMERA';a.shading.color_type='MATERIAL';a.clip_start=.001;a.overlay.show_overlays=False

for n,args in [('Front',(0,0,0,0)),('Smile',(.52,0,.85,-.75)),('Blink',(-.36,1,.5,0)),('Original',(0,0,0,0))]:
 if n=='Original':
  source.hide_render=False;shell.hide_render=True;eyes.hide_render=lips.hide_render=True
 pose(*args);S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)

source.hide_render=True;shell.hide_render=False;eyes.hide_render=lips.hide_render=False
pose(.28,0,0,0);S.render.fps=30;S.frame_start=1;S.frame_end=100
for k,keys in {'LookX':[(1,.3),(18,.3),(28,-.73),(62,-.65),(81,0)],'LookZ':[(1,-.58),(18,-.58),(33,.27),(64,.18),(89,0)],'Blink.L':[(1,0),(35,0),(38,1),(39,1),(44,0),(100,0)],'Blink.R':[(1,0),(35,0),(38,1),(39,1),(44,0),(100,0)],'Smile':[(1,0),(39,0),(58,.9),(77,.85),(100,0)],'Jaw':[(1,0),(47,0),(59,.15),(75,0)]}.items():
 for frame,value in keys:
  ctrl[k]=float(value);ctrl.keyframe_insert(data_path='["'+k+'"]',frame=frame)
S.frame_set(1);S.render.filepath='//Preview/'
b.context.preferences.filepaths.save_version=0;B.wm.save_as_mainfile(filepath=root+'/Portrait.blend')

