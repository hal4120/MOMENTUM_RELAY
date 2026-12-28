import bpy as b,math,os
from math import sin,cos,pi,sqrt,exp
from mathutils import Vector
B=b.ops;B.wm.read_factory_settings(use_empty=True)
S=b.context.scene
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead');os.makedirs(root,exist_ok=True)
S.unit_settings.system='METRIC';S.unit_settings.scale_length=.01
def color(h):return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(n,h,metal=0,rough=.55):
 m=b.data.materials.new(n);m.diffuse_color=color(h);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=color(h);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
skin=mat('Peach','ffdbbf');hair=mat('Chestnut','60392a');light=mat('Honey','835035');dark=mat('Umber','402520');ink=mat('Lash','291a23');lip=mat('Lip','cf7867');mouth=mat('Mouth','632e36');yellow=mat('Ochre','ffbc27');gold=mat('Brass','ebaf53',.65,.27);black=mat('Leather','292430');steel=mat('Gunmetal','565366',.72,.25);glass=mat('Midnight glass','1b374b',.56,.16);white=mat('Ribbon','fff6e6');glint=mat('Reflection','e7ffff',.1,.2)
def finish(o,n,m):
 o.name=n;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def ball(n,p,r,m):
 B.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=p);o=finish(b.context.object,n,m);o.scale=r;return o
def grid(n,N,M,fn,m,loop=False,sub=0):
 vs=[fn(i/N,j/M) for j in range(M+1) for i in range(N+int(not loop))]
 L=N+int(not loop);fs=[]
 for j in range(M):
  for i in range(N):
   a=j*L+i;d=j*L+(i+1)%L;fs.append((a,d,d+L,a+L))
 me=b.data.meshes.new(n);me.from_pydata(vs,[],fs);o=b.data.objects.new(n,me);S.collection.objects.link(o);finish(o,n,m)
 if sub:o.modifiers.new('Smooth','SUBSURF').levels=sub
 return o
def path(n,pts,r,m):
 c=b.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;c.resolution_u=12
 sp=c.splines.new('BEZIER');sp.bezier_points.add(len(pts)-1)
 for k,p in zip(sp.bezier_points,pts):k.co=p[:3];k.handle_left_type=k.handle_right_type='AUTO';k.radius=p[3] if len(p)>3 else 1
 o=b.data.objects.new(n,c);S.collection.objects.link(o);c.materials.append(m);return o
def lock(n,pts,m=hair,flat=.46):
 def fn(u,t):
  v=1-t
  a,b1,c,d=[Vector(p[:3]) for p in pts];q=v**3*a+3*v*v*t*b1+3*v*t*t*c+t**3*d
  axis=(v*v*(b1-a)+2*v*t*(c-b1)+t*t*(d-c)).normalized()
  side=axis.cross(Vector((0,-1,0))).normalized();depth=axis.cross(side)
  r=sum(x[3]*w for x,w in zip(pts,[v**3,3*v*v*t,3*v*t*t,t**3]))
  return q+r*(cos(u*2*pi)*side+flat*sin(u*2*pi)*depth)
 return grid(n,16,24,fn,m,True,1)
profile=[(-10,.05,1,-6),(-9.5,2.1,4,-3.7),(-8,4.9,7,-1.7),(-6,7.5,9.1,-.4),(-3.5,9.3,10,0),(0,10,10.2,0),(4,10.8,10.7,.3),(8,10.6,10,.6),(12,8,7,.8),(14,.1,.1,1)]
def dims(z):
 for i,(a,d) in enumerate(zip(profile,profile[1:])):
  if z<=d[0]+1e-5:
   l=profile[max(0,i-1)];r=profile[min(len(profile)-1,i+2)]
   h=d[0]-a[0];t=(z-a[0])/h
   return [a[j]+(d[j]-a[j])*t*t*(3-2*t)+h*t*(1-t)*((1-t)*(d[j]-l[j])/(d[0]-l[0])-t*(r[j]-a[j])/(r[0]-a[0])) for j in (1,2,3)]
def front(x,z):
 w,h,y=dims(z)
 return y-h*sqrt(max(0,1-(x/w)**2)) - 1.01*exp(-(x/.88)**2-((z+2.55)/1.08)**2)-.45*exp(-(x/.76)**2-((z+1)/2.2)**2)-.32*exp(-(x/3.2)**2-((z+5.6)/1.35)**2)
def face(u,v):
 z=-10+24*v;a=u*2*pi;w,h,y=dims(z);x=w*sin(a)
 return x,front(x,z) if cos(a)>0 else y-h*cos(a),z
head=grid('Face',144,104,face,skin,True,1)
grid('Neck',64,16,lambda u,v:((3.82+.75*(1-v)**4)*sin(2*pi*u),1-(3.9+.6*(1-v)**4)*cos(2*pi*u),-15+10*v),skin,True)
blush=b.data.materials.new('Cheeks');blush.use_nodes=True;nt=blush.node_tree
att=nt.nodes.new('ShaderNodeVertexColor');att.layer_name='Peach';att.location=(-420,120)
nt.links.new(att.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
attr=head.data.color_attributes.new(name='Peach',type='FLOAT_COLOR',domain='POINT')
for vert in head.data.vertices:
 x,y,z=vert.co;w=.55*exp(-((abs(x)-5.6)/2.45)**2-((z+2.76)/1.45)**2) if y<0 else 0
 attr.data[vert.index].color=[a+(d-a)*w for a,d in zip(color('ffdbbf'),color('ff8d79'))]
head.data.materials[0]=blush
ctrl=b.data.objects.new('Expression',None);S.collection.objects.link(ctrl)
for key in ['Blink','Smile','Gaze X','Gaze Z']:
 ctrl[key]=0.;ctrl.id_properties_ui(key).update(min=-1 if 'Gaze' in key else 0,max=1)
def drive(obj,prop,key,idx=None,expr='v'):
 f=obj.driver_add(prop) if idx==None else obj.driver_add(prop,idx)
 d=f.driver;v=d.variables.new();v.name='v';v.targets[0].id=ctrl;v.targets[0].data_path='["'+key+'"]';d.expression=expr
def morph(n,N,M,fn,m,key):
 o=grid(n,N,M,lambda u,v:fn(u,v,0),m);o.shape_key_add(name='Basis');k=o.shape_key_add(name=key)
 for i,p in enumerate(k.data):p.co=fn((i%(N+1))/N,(i//(N+1))/M,1)
 drive(k,'value',key);return o
for s in [-1,1]:
 side='L' if s>0 else 'R'
 ball('Ear.'+side,(s*9.65,-.4,-2),(1.46,1.35,2.52),skin)
 ball('Concha.'+side,(s*10.13,-1.55,-2),(.66,.27,1.45),lip)
 ball('Stud.'+side,(s*10.04,-1.55,-3.65),(.4,.4,.4),gold)
 target=b.data.objects.new('Iris.'+side,None);S.collection.objects.link(target);target.empty_display_size=.35
 drive(target,'location','Gaze X',0,str(4.3*s)+'+.64*v');drive(target,'location','Gaze Z',2,'.03+.45*v')
 m=mat('Amber.'+side,'ffffff',0,.38);nodes=m.node_tree.nodes;links=m.node_tree.links
 def node(t,x,y):
  a=nodes.new('ShaderNode'+t);a.location=(x,y);return a
 co=node('TexCoord',-1200,0);co.object=target
 scale=node('VectorMath',-1000,0);scale.operation='MULTIPLY';scale.inputs[1].default_value=(.65,0,.505);links.new(co.outputs['Object'],scale.inputs[0])
 def radial(offset,stops,y):
  l=node('VectorMath',-760,y);l.operation='DISTANCE';l.inputs[1].default_value=offset;links.new(scale.outputs[0],l.inputs[0])
  r=node('ValToRGB',-520,y);r.color_ramp.elements.remove(r.color_ramp.elements[1])
  for j,(t,h) in enumerate(stops):
   e=r.color_ramp.elements.new(t) if j else r.color_ramp.elements[0];e.position=t;e.color=color(h)
  links.new(l.outputs['Value'],r.inputs[0]);return r.outputs[0]
 out=radial((0,0,0),[(0,'160f1c'),(.48,'241625'),(.54,'865024'),(.76,'f6b547'),(.89,'9e571f'),(.94,'301929'),(.987,'2a1921'),(.999,'fff9f4')],0)
 for j,(x,z,r) in enumerate([(-.34,.39,.19),(.36,-.48,.083)]):
  mask=radial((x,0,z),[(0,'ffffff'),(r*.87,'ffffff'),(r,'000000')],-280*(j+1))
  mix=node('MixRGB',-220+j*190,-180);mix.blend_type='ADD';mix.inputs[0].default_value=1;links.new(out,mix.inputs[1]);links.new(mask,mix.inputs[2]);out=mix.outputs[0]
 p=nodes.get('Principled BSDF');links.new(out,p.inputs[0])
 def eye(u,v,k,lash=0):
  a=2*u-1;x=s*(4.45+2.62*a);f=max(0,1-a*a)**.63
  z=.22*a+f*((1-k)*(-1.62+3.6*v)-.49*k)
  y=front(x,z)-.065-.6*f*(1-(2*v-1)**2)*(1-k)
  return x,y,z
 morph('Eye.'+side,72,32,eye,m,'Blink')
 def lash(u,v,k):
  x,y,z=eye(u,1,k);z+=(v-.25)*(.09+.34*sin(pi*u)**.6+.18*u)*(1-.36*k)
  return x,front(x,z)-.16,z
 morph('Lid.'+side,64,4,lash,ink,'Blink')
 path('Wing',[(s*6.76,-7.6,.27),(s*7.18,-7.21,.5,.78),(s*7.6,-6.96,.83,.03)],.18,ink)
 path('Brow',[(s*x,front(s*x,z)-.17,z,r) for x,z,r in [(2.1,3.04,.36),(4.5,3.68,1),(6.95,3.17,.08)]],.21,dark)
def lips(u,v,k):
 a=2*u-1;x=a*(2.15+.53*k);z=-5.76+(.20+.5*k)*a*a+(v-.5)*(.12+.27*k)*(1-a*a)**.45
 return x,front(x,z)-.11,z
morph('Smile',64,5,lips,mouth,'Smile')
def lower(u,v,k):
 x,y,z=lips(u,0,k);z-=.18*sin(pi*u)*v
 return x,front(x,z)-.06,z
morph('Lower lip',64,3,lower,lip,'Smile')
ball('Back hair',(0,4.6,3),(11.35,9.5,12.2),hair)
for s in (-1,1):
 for j in range(5):
  y=-3+j*2.6
  lock('Layer',[(s*8,y,7,2),(s*11,y-1,3,3.4),(s*10,y,-4,2),(s*(12.5+j*.73),y+3,-3.7+j*1.19,.025)],hair if j%2==0 else dark,.8)
 lock('Temple',[(s*7,-7,8,2),(s*9,-7.6,5,3),(s*10,-6.8,-2,1.6),(s*8.2,-6.2,-4,.016)],hair,.76)
 lock('Fringe',[(s*5,-9,8,1.8),(s*6,-10,5,2.3),(s*8.2,-8,4,1.4),(s*8.1,-7.4,.5,.02)],light)
for j in range(6):
 x=(j-2.5)*1.14
 lock('Ponytail',[(x*.55,12,6,1.35),(x,19,8,3),(x,21,-1,2.2),(x*1.8,24+j%2,-3+j*.68,.02)],hair if j%2 else light,.88)
ball('Tie',(0,13.7,6),(3.2,2.6,3.2),gold)
lock('Sweep',[(-4,-9.8,8,2.4),(-3,-12.6,4,2.5),(-.8,-12.5,1.4,1.85),(1.42,-11.6,-.28,.02)])
lock('Part',[(2,-10,8,2.7),(2,-12,6,3.8),(2.2,-12,3,2.3),(.7,-12.2,1.3,.025)],light)
lock('Accent',[(-3.8,-11.76,6,.06),(-3,-13.59,4,.22),(-1.7,-13.7,2.1,.21),(.55,-12.45,.45,.012)],light)
def dome(u,v):
 a=u*2*pi;t=v*pi*.4999
 return 12.5*sin(a)*cos(t),-13.4*cos(a)*cos(t),5.85+11.1*sin(t)
grid('Cap',96,36,dome,yellow,True)
def band(n,r,z,h,m):
 grid(n,120,4,lambda u,v:(r*sin(2*pi*u),-(r+.94)*cos(2*pi*u),z+h*v),m,True)
band('Band',12.56,6,2.2,black);band('Piping',12.61,5.66,.41,gold)
for a in [-1.24,-.04,.04,1.24]:
 path('Panel',[(*dome(a/(2*pi),j/12),1) for j in range(13)],.085,gold)
ball('Button',(0,0,17),(.94,.94,.44),yellow)
def visor(u,v):
 a=2*u-1
 return a*11.3,-13.4+7*a*a-5.6*v*(1-.75*a*a),6.03-1.54*a*a-.91*v+.38*sin(pi*v)
br=grid('Visor',72,14,visor,yellow);br.modifiers.new('Leather core','SOLIDIFY').thickness=.39
path('Edge',[visor(j/40,1) for j in range(41)],.17,gold)
path('Stitch',[visor(j/40,.88) for j in range(41)],.052,white)
ball('Bridge',(0,-13.44,9),(3,.76,1.14),black)
for s in (-1,1):
 x=s*5.18
 for j,(r,y,m) in enumerate([(4.03,-12.3,black),(3.76,-12.97,gold),(3.4,-13.33,steel),(2.89,-13.66,glass)]):
  o=ball('Optic',(x,y,9.55),(r,.92,r),m)
 for j in range(8):
  a=pi*j/4;ball('Rivet',(x+3.56*cos(a),-13.36,9.55+3.56*sin(a)),(.135,.15,.135),gold)
 path('Sky reflection',[(x-2.11,-14.36,9.83,.06),(x-1.44,-14.42,11,.87),(x-.45,-14.39,11.58,.26)],.23,glint)
 ball('Pin light',(x+1.44,-14.43,8.23),(.23,.13,.22),glint)
ball('Knot',(12.64,1,7),(1.64,1.48,1.52),white)
for a in (-1,1):
 lock('Ribbon',[(12.8,1,7,1),(15,1,7+a*3,2.7),(17,3,7+a*3,2.35),(20,4,7+a*7,.015)],white,.32)
def look(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,w,size,h in [((-24,-36,36),43000,26,'ffe8d3'),((28,-20,10),17000,24,'d5ebff'),((0,-40,0),8500,26,'ffead9'),((8,25,26),40000,20,'ffdda2')]:
 B.object.light_add(type='AREA',location=pos);l=b.context.object;l.data.energy=w;l.data.shape='DISK';l.data.size=size;l.data.color=color(h)[:3];look(l,(0,0,3))
S.world=b.data.worlds.new('Studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.105,.18,.20,1)
B.object.camera_add();cam=b.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=44;cam.data.clip_end=500
S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;S.render.resolution_x=800;S.render.resolution_y=800;S.render.resolution_percentage=100
def pose(a,k,g,h):
 cam.location=(100*sin(a),-100*cos(a),8);look(cam,(1,0,2))
 for key,v in zip(['Blink','Smile','Gaze X','Gaze Z'],(k,g,h,0)):ctrl[key]=float(v)
 ctrl.update_tag();b.context.view_layer.update()
pose(.38,0,.3,0);B.object.select_all(action='DESELECT');ctrl.select_set(True);b.context.view_layer.objects.active=ctrl
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.color_type='MATERIAL'
b.context.preferences.filepaths.save_version=0;B.wm.save_as_mainfile(filepath=root+'/MechanicHead.blend')
for n,args in [('Front',(0,0,0,0)),('Smile',(.53,0,1,-.8)),('Blink',(-.38,1,.75,0))]:
 pose(*args);S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)

