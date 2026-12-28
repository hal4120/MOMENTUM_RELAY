import bpy as b, numpy as np,math,os
from mathutils import Vector
from math import pi,sin,cos
B=b.ops;B.wm.read_factory_settings(use_empty=True);S=b.context.scene
root=os.path.abspath("ResourceEdit/PlayerModel/OpeningHead/R08");os.makedirs(root,exist_ok=True)
def group(n):
 g=b.data.collections.new(n);S.collection.children.link(g);return g
head=group("01 | Sculpt");ear=group("02 | Auricles");eye=group("03 | Eyes");studio=group("04 | Studio")
def mat(n,col,r):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*col,1);p=m.node_tree.nodes.get("Principled BSDF");p.inputs[0].default_value=(*col,1);p.inputs['Roughness'].default_value=r
 return m
clay=mat("Pearl",(.63,.75,.78),.32);cornea=mat("Eyes",(.72,.82,.85),.22);deep=mat("Recess",(.12,.16,.17),.5)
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
x=r*np.sin(a);ax=np.abs(x)
y=mid+np.where(c>=0,(fr-mid)*c,(mid-bk)*c)
front=smooth(c/.57)
def G(cx,cz,sx,sz):return np.exp(-((ax-cx)/sx)**2-((z-cz)/sz)**2)
# Orbit, brow, cheeks, temporal hollow
dy=7*G(32,104,21,13)-4.4*G(33,117,25,9)-2*G(11,113,15,12)-8.4*G(43,87,21,15)+2.3*G(57,108,13,18)-4*G(34,65,24,20)
dy-=3.1*G(0,14,22,13)-1.6*G(0,25,16,4)
# Bridge, tip, alar cartilage, nostril hollows and philtrum
dy-=10*G(0,89,10,22)+12*G(0,76,12,14)+9.8*G(0,69.5,12,8.9)+6*G(0,63,4.2,6)
dy-=13*G(11,67,6.4,7.1)-9*G(8.3,64.1,4.9,2.65)-3.1*G(17.5,66,2.4,6)
dy-=1.6*G(4,54,2.8,6)-1.1*G(0,53,2,5)
# Vermilion
u=ax/24;line=40.5+2.1*u**2+.7*np.exp(-((ax-7)/4.5)**2)
lip=smooth((1.06-u)/.34)
dy+=lip*(2.15*np.exp(-((z-line)/.91)**2)-4.4*np.exp(-((z-line-3.6)/3.5)**2)-5.3*np.exp(-((z-line+5.1)/4.25)**2))+2.9*G(23,43,4,3)
y+=dy*front
# Almond shaped openings around independent globes
u=(ax-32)/14.8;f=np.maximum(0,1-u*u)**.72
lid=104+1.45*u;upper=lid+6.6*f;lower=lid-5.1*f
sphere=-64-np.sqrt(np.maximum(.01,17**2-(ax-32)**2-(z-104)**2))
dr=np.hypot(ax-32,z-104)
opening=smooth((upper-z)/1.35)*smooth((z-lower)/1.25)
env=-64-np.sqrt(np.maximum(2,19**2-dr**2))
env=np.where(dr>16,-74.25+1.56*(dr-16),env)
smin=np.minimum(y,env)-np.maximum(0,7-np.abs(y-env))**2/28
y+=front*smooth((28-dr)/6)*(smin-y)
y+=front*(sphere+2-y)*opening
y+=front*smooth((1.12-np.abs(u))/.38)*(1.6*np.exp(-((z-upper-3.5)/1.5)**2)-1.25*np.exp(-((z-upper)/1.15)**2)-.72*np.exp(-((z-lower)/1.15)**2))
for it in range(12):
 weight=.45*(1-.94*smooth((116-z)/4)*smooth((z-28)/5)*front)
 for field in [y,x]:
  field[1:-1]+=weight[1:-1]*((field[2:]+field[:-2])*.5-field[1:-1])
skull=grid('Head',x,y,z,head)
for s,k in [(-1,'R'),(1,'L')]:
 ell('Eye.'+k,(32*s,-64,104),(17,17,17),eye,cornea)
# Neck
t=np.linspace(0,1,72)[:,None];a=np.linspace(-pi,pi,120,endpoint=False)[None,:]
r=39+9*(1-t)**4+12*t**4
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
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,watts,size,tint in [((-.28,-.5,.43),3,.22,(.84,.93,1)),((.3,-.3,.24),1.4,.34,(.7,.89,1)),((.07,.23,.57),6,.27,(.92,1,1)),((-.3,-.1,-.12),.44,.32,(1,.78,.64))]:
 B.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=watts;o.data.shape='DISK';o.data.size=size;o.data.color=tint;aim(o,(0,0,.11))
S.world=b.data.worlds.new('Grey');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.088,.088,.088,1)
B.object.camera_add();cam=b.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.326;cam.data.clip_start=.001
S.render.engine='CYCLES';S.cycles.samples=12;S.cycles.use_denoising=True;S.render.resolution_x=S.render.resolution_y=1080;S.render.resolution_percentage=100
def pose(a):
 cam.location=(sin(a),-cos(a),.09);aim(cam,(0,0,.09))
for o in list(S.objects):
 if o.type in ['CAMERA','LIGHT']:
  for g in list(o.users_collection):g.objects.unlink(o)
  studio.objects.link(o)
pose(-1.05);B.object.select_all(action='DESELECT')
for obj in S.objects:
 if obj.type=='MESH':
  b.context.view_layer.objects.active=obj;obj.select_set(True);B.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS');obj.select_set(False)
skull.select_set(True);b.context.view_layer.objects.active=skull
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  q=area.spaces.active;q.region_3d.view_perspective='CAMERA';q.shading.color_type='MATERIAL';q.clip_start=.001;q.overlay.show_overlays=False
b.context.preferences.filepaths.save_version=0;B.wm.save_as_mainfile(filepath=root+'/Head08.blend')
for n,a in [('Study',-1.05),('Front',0),('Side',-pi/2),('Rear',2.5)]:
 pose(a);S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)

