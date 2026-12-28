import bpy as b, numpy as np,math,os
from mathutils import Vector
from math import pi,sin,cos
B=b.ops;B.wm.read_factory_settings(use_empty=True);S=b.context.scene
root=os.path.abspath("ResourceEdit/PlayerModel/OpeningHead/R09");os.makedirs(root,exist_ok=True)
def group(n):
 g=b.data.collections.new(n);S.collection.children.link(g);return g
head=group("01 | Sculpt");ear=group("02 | Auricles");eye=group("03 | Eyes");studio=group("04 | Studio")
def mat(n,col,r=.58):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*col,1);p=m.node_tree.nodes.get("Principled BSDF");p.inputs[0].default_value=(*col,1);p.inputs['Roughness'].default_value=r
 return m
clay=mat("Pearl",(1,.69,.495),.56);cornea=mat("Eyes",(.72,.82,.85),.22);deep=mat("Recess",(.12,.16,.17),.5)
def mesh(n,p,fs,g,m=clay):
 me=b.data.meshes.new(n);me.from_pydata((np.array(p)*.001).tolist(),[],fs);me.update();o=b.data.objects.new(n,me);g.objects.link(o);me.materials.append(m);me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool));return o
def grid(n,x,y,z,g,rev=False,closed=True):
 z,x,y=np.broadcast_arrays(z,x,y);h,w=x.shape
 a=np.arange((h-1)*w).reshape(h-1,w);d=np.roll(a,-1,axis=1)
 fs=np.stack((a,d,d+w,a+w),-1).reshape(-1,4).tolist()
 if closed:fs.extend([list(range(w))[::-1],list(range((h-1)*w,h*w))])
 if rev:fs=[f[::-1] for f in fs]
 return mesh(n,np.stack((x,y,z),-1).reshape(-1,3),fs,g)
def ell(n,xyz,scale,g,m=clay):
 B.mesh.primitive_uv_sphere_add(segments=64,ring_count=36,location=Vector(xyz)*.001)
 o=b.context.object;o.name=n;o.scale=Vector(scale)*.001;o.data.materials.append(m)
 for c in list(o.users_collection):c.objects.unlink(o)
 g.objects.link(o);o.data.polygons.foreach_set('use_smooth',np.ones(len(o.data.polygons),bool));return o
def spline(rows,t):
 a=np.array(rows,float);ts=a[:,0];v=a[:,1:];sl=np.gradient(v,ts,axis=0)
 i=np.searchsorted(ts,t,side="right").clip(1,len(ts)-1)-1
 h=ts[i+1]-ts[i];k=((t-ts[i])/h)[:,None]
 return ((1-k*k*(3-2*k))*v[i]+k*k*(3-2*k)*v[i+1]+k*(1-k)*h[:,None]*((1-k)*sl[i]-k*sl[i+1])).T[:,:,None]
def smooth(q):
 q=np.clip(q,0,1);return q*q*(3-2*q)
# z, width radius, anterior and posterior depth, lateral centre
rows=[(0,2,-73,-69,-71),(1.5,12,-82,-49,-66),(5,22,-87,-25,-52),(11,33,-88,-4,-37),(20,45,-88,19,-20),(30,52,-86,40,-8),(42,57,-91,53,-5),(55,60,-92,66,-3),(70,65,-91,80,0),(85,68,-91,94,1),(103,70,-89,103,1),(117,71,-96,105,1),(132,73,-97,103,0),(150,75,-92,97,0),(166,72,-84,88,0),(182,64,-69,75,1),(195,50,-51,57,2),(204,33,-31,36,2),(209,14,-12,16,2),(210,.5,1,3,2)]
z=(105-105*np.cos(np.linspace(0,pi,690)))[:,None];a=np.linspace(-pi,pi,480,endpoint=False)[None,:];c=np.cos(a)
r,fr,bk,mid=spline(rows,z[:,0])
top=smooth((z-140)/35);rad=np.sqrt(np.maximum(.000012,1-((z-137)/73)**2));r+=top*(76*rad-r);fr+=top*(2-98*rad-fr);bk+=top*(2+101*rad-bk)
x=r*np.sin(a)*(1-.135*np.exp(-((z-26)/22)**2));ax=np.abs(x)
y=mid+np.where(c>=0,(fr-mid)*c,(mid-bk)*c)
front=smooth(c/.57)
def G(cx,cz,sx,sz):return np.exp(-((ax-cx)/sx)**2-((z-cz)/sz)**2)
# Orbit, brow, cheeks, temporal hollow
dy=4*G(32,104,21,13)-2.1*G(33,117,25,9)-2*G(11,113,15,12)-8.4*G(43,87,21,15)+2.3*G(57,108,13,18)-4*G(34,65,24,20)
dy-=3.1*G(0,14,22,13)-1.6*G(0,25,16,4)
# Bridge, tip, alar cartilage, nostril hollows and philtrum
dy-=.52*(10*G(0,89,10,22)+12*G(0,76,12,14)+9.8*G(0,69.5,12,8.9)+6*G(0,63,4.2,6))
dy-=.37*(13*G(11,67,6.4,7.1)-9*G(8.3,64.1,4.9,2.65)-3.1*G(17.5,66,2.4,6))
dy-=.5*G(4,54,2.8,6)-1.1*G(0,53,2,5)
# Vermilion
u=ax/21;line=39.5+4.55*u**2+.22*np.exp(-((ax-7)/4.5)**2)
lip=smooth((1.06-u)/.34)
dy+=.37*lip*(2.15*np.exp(-((z-line)/.91)**2)-4.4*np.exp(-((z-line-3.6)/3.5)**2)-5.3*np.exp(-((z-line+5.1)/4.25)**2))+1.9*G(21,43,4,3)
y+=dy*front
# Almond shaped openings around independent globes
u=(ax-34)/20.2;f=np.maximum(0,1-u*u)**.65
lid=96-1.9*u;upper=lid+14*f;lower=lid-13*f
dr=np.hypot(ax-34,z-96)
sphere=-56-np.sqrt(np.maximum(.01,29**2-dr**2))
opening=smooth((upper-z)/1.65)*smooth((z-lower)/1.45)
env=-56-np.sqrt(np.maximum(4,30.5**2-dr**2))
env=np.where(dr>25,-73.47+1.45*(dr-25),env)
smin=np.minimum(y,env)-np.maximum(0,7-np.abs(y-env))**2/28
y+=front*smooth((45-dr)/10)*(smin-y)
y+=front*smooth((1.3-np.abs(u))/.35)*smooth((19-np.abs(z-lid))/5)*(sphere-1.6-y)
y+=front*(sphere+2-y)*opening
y+=front*smooth((1.09-np.abs(u))/.23)*(.6*np.exp(-((z-upper-4)/1.7)**2)-.82*np.exp(-((z-upper)/1.28)**2))
for it in range(12):
 weight=.45*(1-.94*smooth((116-z)/4)*smooth((z-28)/5)*front)
 for field in [y,x]:
  field[1:-1]+=weight[1:-1]*((field[2:]+field[:-2])*.5-field[1:-1])
skull=grid('Head',x,y,z,head)

def paint(obj,colors):
 m=clay.copy();obj.data.materials[0]=m;nt=m.node_tree;ch=nt.nodes.new("ShaderNodeVertexColor");ch.layer_name='Tint';ch.location=(-420,100);nt.links.new(ch.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
 attr=obj.data.color_attributes.new(name='Tint',type='FLOAT_COLOR',domain='POINT')
 attr.data.foreach_set('color',np.asarray(np.stack(np.broadcast_arrays(*colors,1),-1),dtype='f').ravel())
blush=G(41,71,16,10)*front
corner=G(20.6,44,2.3,1.3)*front
warm=G(0,68,9,7)*front
pink=smooth((1.05-ax/21)/.18)*smooth((4.4-(z-line))/1.3)*smooth((z-line+5)/1.8)*front
shade=(1-.71*corner-.28*G(6,64,2.55,1.5)*front)
paint(skull,[shade*(1-.11*pink),shade*(.696-.12*blush-.28*pink-.08*warm),shade*(.52-.07*blush-.17*pink-.05*warm)])
ink=mat('Espresso',(.016,.008,.012),.6);brow=mat('Walnut',(.08,.038,.026),.6)
def strip(n,s,xx,zz,material,off):
 pp=[]
 for row in zz:
  for X,Z in zip(xx,row):
   jj=np.searchsorted(z.ravel(),Z);k=(Z-z[jj-1,0])/(z[jj,0]-z[jj-1,0])
   Y=sum(np.interp(abs(X),x[l,240:361],y[l,240:361])*w for l,w in [(jj-1,1-k),(jj,k)])
   pp.append((X*s,Y-off,Z))
 w=len(xx);ob=mesh(n,pp,[(i,i+1,i+w+1,i+w) for i in range(w*(len(zz)-1)) if i%w<w-1],eye,material)
 ob.modifiers.new('Depth','SOLIDIFY').thickness=.00025
# Local-space iris atlas. The eye controller moves the projection with no UV sliding on the lids.
def iris_atlas(sign):
 h=w=768
 v,u=np.mgrid[-1.85:1.85:768j,-2.55:2.55:768j]
 u=u*sign
 def ease(x):
  x=np.clip(x,0,1);return x*x*(3-2*x)
 def mix(a,c,t):return a*(1-t[...,None])+np.asarray(c)*t[...,None]
 def blob(x,y,rx,ry):return np.exp(-((u-x)/rx)**2-((v-y)/ry)**2)
 r=(abs(u)**2.36+abs(v-.065)**2.36)**(1/2.36)
 th=np.arctan2(v-.065,u)
 wht=mix(np.array([1,.95,.9]),[.47,.34,.34],.54*ease((v-.15)/.57))
 # Honey crescent with a tapered pupil and broken rays
 t=ease((-v+.07)/.74)
 col=mix(np.array([.018,.009,.016]),[.96,.51,.079],t)
 col+=((.05*np.sin(39*th+3*r)+.025*np.sin(77*th-5*r))*t)[...,None]*np.array([1,.71,.22])
 col=mix(col,[.046,.021,.023],ease((r-.78)/.22)*(.61+.39*ease((v+.84)/.66)))
 pup=np.hypot(u*.90,(v-.36)*.84)+.22*abs(u)*ease(-v*6)-.014*np.cos(th*4)*ease(-v*6)
 col=mix(col,[.008,.005,.011],1-ease((pup-.659)/.085))
 col=mix(col,[1,.742,.26],.9*blob(0,-.73,.49,.21))
 col=mix(col,[.99,.97,.99],.92*ease((blob(-.565,.235,.175,.203)+.61*blob(-.45,.09,.077,.113)-.09)*2.8))
 col=mix(col,[1,.96,.89],.87*blob(.59,-.39,.092,.1))
 col=mix(col,wht,ease((r-.938)/.12))
 rgba=np.ones((768,768,4),'f');rgba[:,:,:3]=np.clip(col,0,1)
 im=b.data.images.new('Honey iris '+str(sign),768,768,alpha=True,float_buffer=True)
 im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(rgba.ravel());im.pack()
 return im

for s,side in [(-1,'R'),(1,'L')]:
 target=b.data.objects.new('Gaze.'+side,None);eye.objects.link(target);target.empty_display_size=.002;target.location=(s*.0328,0,.097)
 iris=cornea.copy();iris.name='Amber.'+side;nt=iris.node_tree
 def node(typ,x,y):
  n=nt.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
 co=node('TexCoord',-1300,0);co.object=target
 sep=node('SeparateXYZ',-1080,0);nt.links.new(co.outputs['Object'],sep.inputs[0])
 proj=node('CombineXYZ',-880,0);nt.links.new(sep.outputs[0],proj.inputs[0]);nt.links.new(sep.outputs[2],proj.inputs[1])
 uv=node('VectorMath',-680,0);uv.operation='MULTIPLY_ADD';uv.inputs[1].default_value=(17.8,17.3,0);uv.inputs[2].default_value=(.5,.5,0)
 nt.links.new(proj.outputs[0],uv.inputs[0])
 img=node('TexImage',-450,0);img.image=iris_atlas(s);img.extension='EXTEND';nt.links.new(uv.outputs[0],img.inputs[0])
 bs=nt.nodes.get('Principled BSDF');nt.links.new(img.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.32;bs.inputs['Specular IOR Level'].default_value=.085

 ell('Eye.'+side,(34*s,-56,96),(29,29,29),eye,iris)
 U=np.linspace(-1.005,1.034,98);F=np.maximum(0,1-U**2)**.65;Z=96-1.9*U+14*F
 strip('Lashes.'+side,s,34+20.2*U,[Z+.07+t*(3.12*F**.67+2.6*np.maximum(0,U)**6+.13) for t in np.linspace(0,1,6)],ink,.6)
 U=np.linspace(0,1,60);Z=124+3*np.sin(U*pi)-1.8*U
 strip('Brow.'+side,s,15+39*U,[Z+t*(3.2*np.sin(U*pi)**.56+.06) for t in [0,.5,1]],brow,.38)
U=np.linspace(-1,1,120);Z=39.5+4.55*U**2
strip('Smile',1,20.75*U,[Z+t*np.maximum(0,1-U*U)**.73 for t in np.linspace(-4.7,2.1,15)],mat('Rose',(.72,.278,.206)),.4)
strip('Lip line',1,20.75*U,[Z+t*np.maximum(0,1-U*U)**.68 for t in [1.9,2.3,2.68]],mat('Lip',(.19,.055,.05)),.59)
# Neck
t=np.linspace(0,1,72)[:,None];a=np.linspace(-pi,pi,120,endpoint=False)[None,:]
r=33+8*(1-t)**4+12*t**4
x=r*np.sin(a);y=9-9*(1-t)-(r+2)*np.cos(a)-19*t**4-12*np.cos(a)*t**4
z=-42+100*t-14*np.cos(a)*(1-t)**2
grid('Neck',x,y,z,head,closed=False)
for s,k in [(-1,'R'),(1,'L')]:
 a=np.linspace(-pi,pi,144,endpoint=False)[None,:];t=np.linspace(.005,pi-.005,94)[:,None]
 u=np.cos(a)*np.sin(t);v=np.sin(a)*np.sin(t);h=np.cos(t);rho=np.sin(t)
 def bump(x,y,w,r):return np.exp(-((u-x)/w)**2-((v-y)/r)**2)
 d=13*h+smooth(h/.29)*(6.4*np.exp(-((rho-.80)/.13)**2)-12*bump(-.12,.01,.52,.52)+3.9*np.exp(-((rho-.52)/.096)**2)*smooth((u+.39)/.65)+8*bump(-.57,-.06,.15,.18)+3*bump(-.04,-.74,.41,.22))
 length=19*u*(1+.19*v)+7*v
 x=s*(71+.32*length+.925*d);y=14+.925*length-.38*d;z=91+28.8*v
 grid('Ear.'+k,x,y,z,ear,rev=s>0)
data=np.load('ResourceEdit/PlayerModel/Work/Head09Source.npz')
v,vc,uv,inv,cnt=[data[k] for k in ['v','vc','uv','inv','count']]
start=np.cumsum(np.r_[0,cnt[:-1]])
x,y,z=v.T;X=abs(x);D=-y
tex=mat('HD | Equipment',(1,1,1))
nt=tex.node_tree;tn=nt.nodes.new('ShaderNodeTexImage');tn.location=(-400,200);tn.image=b.data.images.load(os.path.abspath('ResourceEdit/PlayerModel/HD/Texture/Cloth.png'));tn.image.pack();nt.links.new(tn.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
hair=group('05 | Hair');cap=group('06 | Cap and goggles')
keep=(z>1729)|((D<45)&(z>1581))|((X>86)&(z>1612))|((D>171)&(z>1662))|((D>143)&(X>70)&(z>1630))
keep &= ~((z<1735)&(vc[:,0]>.69)&(vc[:,1]>.41)&(vc[:,2]>.28)&(X<127)&(D>0))
keep &= ~((z<1700)&(X<68)&(D>45)&(D<172))
good=np.logical_and.reduceat(keep[inv],start)
hat=np.add.reduceat(z[inv],start)/cnt>1740
hat |= np.logical_or.reduceat(((X>135)&(z>1690)) [inv],start)
P=np.stack([x*.77,y*.832+43,(z-1676)*.826+97],axis=1)
for name,g,mask in [('Hair',hair,good&~hat),('Headgear',cap,good&hat)]:
 ids=np.repeat(mask,cnt);used,local=np.unique(inv[ids],return_inverse=True)
 o=mesh(name,P[used],np.split(local,np.cumsum(cnt[mask])[:-1]),g,tex);o.data.uv_layers.new().data.foreach_set('uv',uv[ids].ravel())
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,watts,size,tint in [((-.28,-.5,.43),3.9,.44,(1,.90,.83)),((.3,-.3,.24),2,.46,(.7,.89,1)),((.07,.23,.57),6,.27,(.92,1,1)),((-.3,-.1,-.12),.44,.32,(1,.78,.64))]:
 B.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=watts;o.data.shape='DISK';o.data.size=size;o.data.color=tint;aim(o,(0,0,.11))
S.world=b.data.worlds.new('Grey');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.158,.235,.265,1)
B.object.camera_add();cam=b.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.38;cam.data.clip_start=.001
S.render.engine='CYCLES';S.cycles.samples=4;S.cycles.use_denoising=True;S.render.resolution_x=S.render.resolution_y=640;S.render.resolution_percentage=100
def pose(a):
 cam.location=(sin(a),-cos(a),.127);aim(cam,(.015,0,.112))
for o in list(S.objects):
 if o.type in ['CAMERA','LIGHT']:
  for g in list(o.users_collection):g.objects.unlink(o)
  studio.objects.link(o)
pose(.44);B.object.select_all(action='DESELECT')
for obj in S.objects:
 if obj.type=='MESH':
  b.context.view_layer.objects.active=obj;obj.select_set(True);B.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS');obj.select_set(False)
skull.select_set(True);b.context.view_layer.objects.active=skull
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  q=area.spaces.active;q.region_3d.view_perspective='CAMERA';q.shading.color_type='MATERIAL';q.clip_start=.001;q.overlay.show_overlays=False
b.context.preferences.filepaths.save_version=0;B.wm.save_as_mainfile(filepath=root+'/Head09.blend')
for n,a in [('Front',0),('Portrait',.53),('Bare',.45)]:
 if n=='Bare':hair.hide_render=cap.hide_render=True
 pose(a);S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)

