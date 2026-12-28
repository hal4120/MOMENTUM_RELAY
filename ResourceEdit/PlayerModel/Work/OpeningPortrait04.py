import bpy as b,numpy as np,os,math
from math import sin,cos,pi,sqrt,exp
from mathutils import Vector
B=b.ops;B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/HD/PlayerHD.blend'))
S=b.context.scene;q=next(o for o in S.objects if o.type=='MESH');m=q.data
def arr(data,name,n,t='f'):
 a=np.empty(len(data)*n,dtype=t);data.foreach_get(name,a);return a.reshape(-1,n)
v=arr(m.vertices,'co',3)*1000;i=arr(m.loops,'vertex_index',1,'i').ravel()
part=arr(m.attributes['MeshyPart'].data,'value',1,'i').ravel()

root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R04');os.makedirs(root,exist_ok=True)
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
skin=mat('Skin',(1,.699,.53));lash=mat('Eyeliner',(.021,.012,.016));rose=mat('Vermilion',(.94,.545,.43));inside=mat('Oral cavity',(.77,.327,.276));scl=mat('Porcelain',(.98,.935,.88))
ctrl=b.data.objects.new('Performance',None);rig.objects.link(ctrl);ctrl.empty_display_size=.02;ctrl.location=(.24,0,1.58)
for k in ['Blink.L','Blink.R','Smile','LookX','LookZ','Jaw']:
 ctrl[k]=0.;ctrl.id_properties_ui(k).update(min=-1 if 'Look' in k else 0,max=1)
def driver(o,prop,key,expr='v',ix=None):
 f=o.driver_add(prop) if ix==None else o.driver_add(prop,ix);d=f.driver;var=d.variables.new();var.name='v';var.targets[0].id=ctrl;var.targets[0].data_path='["'+key+'"]';d.expression=expr
def shape(o,key,pts):
 if not o.data.shape_keys:o.shape_key_add(name='Basis')
 k=o.shape_key_add(name=key);k.data.foreach_set('co',(np.array(pts,dtype='f')*.001).ravel());driver(k,'value',key)

# Keep hair, ears and equipment, remove the original facial surface.
x,y,z=v.T;X=abs(x);D=-y
region=(z>1569)&(z<1728)&(D>100)&(X<88)
region &= ((z<1649)|((D<173)&(X<77))|((X<20)&(z<1664)&(D<191)))
region &= ~((z>1647)&(X>69)&(vc[:,0]<.61)&(D>151)&(z<1662))
region &= (X<np.interp(z,[1569,1580,1590,1600,1610,1620,1630,1640,1650],[6,29,43,56,66,72,76,79,81]))
region &= (D>np.interp(z,[1569,1580,1600,1630,1650,1700],[149,135,122,112,125,127]))
region &= ~((z>1706)&(vc[:,0]<.66)&(D>158))
region &= ~((X>73)&(z>1664)&(vc[:,0]<.52)&(D>158))
region |= (z<1590)&(D>-27)&(D<55)&(X<88)
region |= (z<1621)&(D>-1)&((D>66)|((vc[:,0]>.69)&(D>20)))&(X<np.interp(z,[1545,1575,1605,1621],[55,56,75,82]))
region |= (z<1655)&(z>=1621)&(X<82)&(D>24)&(D<133)&(vc[:,0]>.68)
region |= (D>-28)&(((z<1596)&(D<38)&(X<106))|((z<1611)&(D<48)&(X<77)))
region |= (z<1589)&(D>-56)&(D<28)&(X<86)
removed=np.logical_or.reduceat(region[inv],np.cumsum(np.r_[0,counts[idx][:-1]]))
keep=~removed
sub=inv[np.repeat(keep,counts[idx])];used,local=np.unique(sub,return_inverse=True)
# Tuck original neck under the new jaw without moving the ears.
neck=(z<1630)&(D>68)&(X<84)
v[neck,1]+=np.clip((D[neck]-102)/30,0,1)*np.clip((1630-z[neck])/23,0,1)*19
v[neck,0]*=1-.16*np.clip((D[neck]-107)/24,0,1)*np.clip((1630-z[neck])/28,0,1)
# Keep the hair mass behind the ear; tuck any hidden neck remnants inside.

shell=make('HD | Hair cap ears and neck',v[used],np.split(local,np.cumsum(counts[idx][keep])[:-1]),tex,base)
shell.data.uv_layers.new().data.foreach_set('uv',uv[np.repeat(keep,counts[idx])].ravel())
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
 for k in keys:shape(o,k,coords(k))
 return o

# Section guides from the reference, in mm. Bicubic interpolation between guides.
rows=[
(1566,[0,3,5,7,9,10,11,11,11,11,10,9,8],[147,146,144,142,140,138,136,134,132,130,128,126,124]),
(1572,[0,5,10,14,17,20,22,24,25,25,25,25,24],[158,157,154,150,146,140,134,128,122,116,110,104,98]),
(1581,[0,8,16,23,29,33,37,40,41,42,42,42,41],[165,164,161,156,149,143,135,126,119,112,105,98,91]),
(1593,[0,10,19,28,36,43,49,53,55,56,56,55,54],[173,172,168,162,155,147,138,128,119,110,101,92,83]),
(1605,[0,10,20,30,40,49,56,62,66,68,68,67,66],[177,176,171,166,160,151,142,132,122,112,102,92,82]),
(1617,[0,10,20,30,40,50,59,67,73,76,77,77,76],[185,183,177,171,165,159,151,141,130,119,108,97,86]),
(1628,[0,10,20,30,40,50,60,69,76,81,83,84,83],[189,186,179,173,167,161,155,146,135,124,113,102,91]),
(1640,[0,10,20,30,40,50,60,70,78,84,87,88,88],[196,188,179,172,167,162,157,151,139,128,117,106,95]),
(1652,[0,10,20,30,40,50,60,70,80,88,91,92,92],[190,183,177,170,165,161,157,153,147,134,121,108,95]),
(1665,[0,10,20,30,40,50,60,70,80,89,94,96,96],[182,179,173,167,162,158,155,152,146,137,125,112,99]),
(1680,[0,10,20,30,40,50,60,70,80,89,95,98,98],[178,175,170,164,160,156,154,151,145,136,125,112,99]),
(1700,[0,10,20,30,40,50,60,70,80,90,96,99,99],[179,177,173,169,165,162,159,155,148,138,126,113,100]),
(1720,[0,10,20,30,40,50,60,70,80,90,96,99,99],[181,180,178,175,171,167,164,159,152,141,128,115,102]),
(1740,[0,10,20,30,40,50,60,70,80,90,96,99,99],[180,179,177,174,170,166,163,158,151,140,127,114,101])]
from functools import lru_cache
def cubic(a,b,c,d,t):
 return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))
@lru_cache(None)
def section(u,z):
 if z<1566:
  t=(1566-z)/21
  x,y,_=section(u,1566)
  a=u*pi/211
  return x*(1-t)+45*sin(a)*t,y*(1-t)+(-54-45*cos(a))*t,z
 if abs(u)>100:
  x,y,_=section(math.copysign(100,u),z)
  a=(abs(u)-100)/111*pi/2
  return x*cos(a)+math.copysign(4*sin(2*a),u),y+(-y-6)*sin(a),z
 j=max(0,min(11,int(abs(u)/10)));t=abs(u)/10-j
 k=next(i for i in range(len(rows)-1) if rows[i+1][0]>=z)
 def value(axis):
  def v(i):
   r=rows[min(len(rows)-1,max(0,i))][axis]
   return cubic(r[j-1] if j else (-r[1] if axis==1 else r[1]),r[j],r[j+1],r[min(j+2,12)],t)
  return cubic(v(k-1),v(k),v(k+1),v(k+2),(z-rows[k][0])/(rows[k+1][0]-rows[k][0]))
 return math.copysign(value(1),u),-value(2),z
def surface(u,z,k):
 x,y,z=section(u,z)
 if z<1628:
  a=u*pi/211
  w=max(0,min(1,(1628-z)/44));w=w*w*(3-2*w)
  b=min(1,abs(u)/104);b=b*b*(3-2*b)
  r=43+max(0,z-1580)*.65
  blend=w*b*b
  x=x*(1-blend)+r*sin(a)*blend
  y=y*(1-blend)+(-51-r*cos(a))*blend
  if z<=1566:
   r=44+(1566-z)/12
   h=np.interp(z,[1545,1551,1554,1557,1560,1563,1566],[0,0,1,6,19,39,52])
   lift=np.interp(z,[1545,1551,1554,1557,1560,1563,1566],[0,2,5,8,6,1,0])
   x=r*sin(a)*(1-.31*exp(-(u/57)**2)*h/52)
   y=-51-r*cos(a)-h*exp(-(u/65)**2)
   z+=lift*exp(-(u/86)**2)
 if z<1599:
  y+=3.1*exp(-((z-1560)/11)**2)*exp(-(u/63)**2)
 if k=='Smile':
  cheek=exp(-((abs(x)-49)/29)**2-((z-1638)/23)**2);z+=2.8*cheek;y-=1.75*cheek
 if k=='Jaw':z-=4.8*exp(-((z-1580)/28)**2-(x/50)**2)
 return x,y,z
# Shared outer box vertices. Four quadrants around each opening.
cells={};fs=[];coords=[];loops=[]
def vertex(u,z):
 key=(u,z)
 if key not in cells:cells[key]=len(coords);coords.append(key)
 return cells[key]
boxes=[(9,87,1644,1710),(-87,-9,1644,1710),(-45,45,1581,1635)]
for z in range(1545,1740,3):
 for u in range(-210,210,3):
  if not any(a<=u<b1 and c<=z<d for a,b1,c,d in boxes):
   fs.append((vertex(u,z),vertex(u+3,z),vertex(u+3,z+3),vertex(u,z+3)))
for a,b1,c,d in boxes:
 mid=(c+d)//2
 border=[(b1,z) for z in range(mid,d,3)]+[(u,d) for u in range(b1,a,-3)]+[(a,z) for z in range(d,c,-3)]+[(u,c) for u in range(a,b1,3)]+[(b1,z) for z in range(c,mid,3)]
 assert len(border)==96
 loops.append([cells[p] for p in border])
sizes=[15,15,12]
n=len(coords)
for ring,num in zip(loops,sizes):
 for _ in range(num):
  nxt=list(range(n,n+96));n+=96
  for j in range(96):fs.append((ring[j-1],ring[j],nxt[j],nxt[j-1]))
  ring=nxt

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
def lens(x,z):
 return 161.8-.006*(abs(x)-48)**2-.0035*(z-1675)**2-.28*(abs(x)-48)
def edge(a,k,s):
 c=cos(a);f=sin(a);x=s*(48+27.8*c)
 z=1673.6-3.0*c+(18.3 if f>0 else 18.55)*f*(1+.34*c*c)
 if k=='Blink.'+('L' if s>0 else 'R'):z=1675-1.2*c-4.1*f*f+.09*f
 if k=='Smile':z+=max(0,-f)*4.8+.82*(c+1)
 return x,z
def mouth(a,t,k):
 c=cos(a);f=sin(a);sm=k=='Smile';jaw=k=='Jaw'
 x=(26.8+2.35*sm)*c;z=1605+(5.25+3.2*sm)*c*c+f*((4.1 if f>0 else 5.7)+1.45*sm+(1 if f>0 else 8)*jaw)
 return x,-177.6+.015*x*x-.37*(z-1605),z
def topology(k):
 pts=[surface(u,z,k) for u,z in coords]
 for index,(ring,num) in enumerate(zip(loops,sizes)):
  for r in range(num,0,-1):
   t=((r-1)/num)**1.28
   for j,idx in enumerate(ring):
    a=j*pi/48;ox,oy,oz=pts[idx]
    if index==2:
     x,y,z=mouth(a,0,k)
     x=x*(1-t)+ox*t;z=z*(1-t)+oz*t
     y=y*(1-t)+oy*t-1.7*sin(pi*t)*exp(-3*t)-1.06*sin(2*pi*t)*sin(a)**2
    else:
     s=1 if index==0 else -1
     x,z=edge(a if s==1 else pi-a,k,s)
     x=x*(1-t)+ox*t;z=z*(1-t)+oz*t
     w=t*t*(3-2*t);y=-(lens(x,z)+.95)*(1-w)+oy*w-.66*sin(pi*t)
    pts.append((x,y,z))
 return fair(np.array(pts))
# Relax the valence changes around the eyes and lips while pinning their inner rims.
pairs=np.array([(a,b) for f in fs for a,b in zip(f,f[1:]+f[:1])])
ii,jj=pairs.T;val=np.bincount(ii,minlength=n)
pinned=np.zeros(n,bool)
for j,t in enumerate(sizes):
 end=len(coords)+sum(sizes[:j+1])*96;pinned[end-96:end]=True
for j,(u,z) in enumerate(coords):
 if abs(u)==210 or z in (1545,1740):pinned[j]=True
def fair(p):
 for _ in range(15):
  avg=np.stack([np.bincount(ii,weights=a[jj],minlength=n)/val for a in p.T],axis=1)
  p[~pinned]+=.39*(avg-p)[~pinned]
 x=np.abs(p[:,0]);z=p[:,2]
 def gauss(x0,z0,rx,rz):return np.exp(-((x-x0)/rx)**2-((z-z0)/rz)**2)
 # Relax the underside of the jaw into a cylindrical neck.
 for _ in range(20):
  avg=np.stack([np.bincount(ii,weights=a[jj],minlength=n)/val for a in p.T],axis=1)
  weight=np.clip((1588-p[:,2])/22,0,1)*.62
  weight[pinned]=0
  p+=(avg-p)*weight[:,None]
 p[:,1]-=3.65*gauss(0,1640,7.1,7.5)+2.3*gauss(0,1651,5.7,14)+1.5*gauss(6.1,1637,3.5,3.4)-1.15*gauss(4.1,1634,3.1,2.5)-.9*gauss(0,1626,2.4,6)
 p[:,1]-=0.31*gauss(0,1597,15,3.55)+.7*gauss(5,1612,6,2.7)
 # Set the chin in front of the throat and soften the shadow break at the jaw.
 p[:,2]-=5.8*np.exp(-((p[:,1]+146)/22)**2-((z-1569)/13)**2-(x/34)**2)
 p[:,1]-=2.4*gauss(0,1581,21,9)
 return p
P=topology('')
face=make('Face | Quad flow',P,fs,skin,eyes)
for k in ['Blink.L','Blink.R','Smile','Jaw']:shape(face,k,topology(k))
uvface=face.data.uv_layers.new(name='Face')
B.object.select_all(action='DESELECT')
face.select_set(True);b.context.view_layer.objects.active=face
B.object.mode_set(mode='EDIT');B.mesh.select_all(action='SELECT')
B.uv.unwrap(method='ANGLE_BASED',margin=.024)
B.object.mode_set(mode='OBJECT')
face.modifiers.new('Surface refinement','SUBSURF').levels=1
for j,key in enumerate(['Eye.L','Eye.R','Lips']):
 first=len(coords)+96*sum(sizes[:j]);face.vertex_groups.new(name=key).add(list(range(first,first+sizes[j]*96)),1,'REPLACE')
att=face.data.color_attributes.new(name='Complexion',type='FLOAT_COLOR',domain='POINT')
for j,(x,y,z) in enumerate(P):
 blush=exp(-((abs(x)-50)/22)**2-((z-1640)/14)**2)
 a=max(0,1-(len(P)-1-j)//96/3) if j>=len(P)-96*3 else 0
 nose=exp(-(x/10)**2-((z-1638)/7)**2)
 nostril=exp(-((abs(x)-4.8)/2.45)**2-((z-1634.4)/1.9)**2)
 rim=exp(-((abs(x)-26)/3.8)**2-((z-1610)/2.35)**2)
 shade=1-.22*nostril-.72*rim-.056*exp(-(x/7)**2-((z-1633)/2.9)**2)
 throat=1/(1+exp(min(60,(z-1583-.29*abs(x))/3.4)))/(1+exp(min(60,(-y-110)/5)))
 shade*=1-.32*throat
 att.data[j].color=((1-.08*a)*shade,(.70-.109*blush-.185*a-.098*nose)*shade,(.53-.059*blush-.11*a-.073*nose)*shade,1)
nt=skin.node_tree;ch=nt.nodes.new('ShaderNodeVertexColor');ch.layer_name='Complexion';ch.location=(-420,100);nt.links.new(ch.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
bs=nt.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.52;bs.inputs['Subsurface Weight'].default_value=.025;bs.inputs['Subsurface Scale'].default_value=.002
for s,side in [(1,'L'),(-1,'R')]:
 blink='Blink.'+side
 def line(a,t,k):
  x,z=edge(a,k,s);f=sin(a);c=cos(a)
  r=(.001+max(f,0)**.48*4.8+5.0*max(c,0)**9+.22*max(c,0)**4*max(0,-f)) if k!=blink else (.25+max(0,f)*1.85)
  z+=r*t*(1 if f>=0 else -1);x+=s*c*t*(.39 if f>=0 or k==blink else .005)
  return x,-lens(x,z)-1.75-(1.7*t if f>=0 or k==blink else .004*t),z
 lashes=patch('Lashes.'+side,line,[-.12,0,.32,.65,1],lash,eyes,[blink,'Smile'],s<0)
 solid=lashes.modifiers.new('Lash depth','SOLIDIFY');solid.thickness=.00026;solid.offset=0
 bev=lashes.modifiers.new('Soft lash edge','BEVEL');bev.width=.00015;bev.segments=2
 def brow(a,t,k):
  u=a/(2*pi);x=s*(20+51*u);z=1717+3.7*sin(u*pi)-2*u+1.6*(k=='Smile')+(t-.5)*3.6*sin(u*pi)**.48
  return x,section(x,z)[1]-1.7,z
 verts=[brow(a*2*pi/32,t,'') for t in [0,1] for a in range(33)]
 ob=make('Brow.'+side,verts,[(j,j+1,j+34,j+33) for j in range(32)],mat('Chestnut.'+side,(.128,.061,.042)),eyes)
 shape(ob,'Smile',[brow(a*2*pi/32,t,'Smile') for t in [0,1] for a in range(33)])
 target=b.data.objects.new('Gaze.'+side,None);rig.objects.link(target);target.empty_display_size=.002
 driver(target,'location','LookX',str(s*.0482)+'+.006*v',0);driver(target,'location','LookZ','1.6768+.004*v',2)
 iris=scl.copy();iris.name='Amber.'+side;nt=iris.node_tree
 def node(typ,x,y):
  n=nt.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
 co=node('TexCoord',-1300,0);co.object=target
 sep=node('SeparateXYZ',-1080,0);nt.links.new(co.outputs['Object'],sep.inputs[0])
 proj=node('CombineXYZ',-880,0);nt.links.new(sep.outputs[0],proj.inputs[0]);nt.links.new(sep.outputs[2],proj.inputs[1])
 uv=node('VectorMath',-680,0);uv.operation='MULTIPLY_ADD';uv.inputs[1].default_value=(12.65,12.55,0);uv.inputs[2].default_value=(.5,.5,0)
 nt.links.new(proj.outputs[0],uv.inputs[0])
 img=node('TexImage',-450,0);img.image=iris_atlas(s);img.extension='EXTEND';nt.links.new(uv.outputs[0],img.inputs[0])
 bs=nt.nodes.get('Principled BSDF');nt.links.new(img.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.32;bs.inputs['Specular IOR Level'].default_value=.085
 def eyeball(a,t,k):
  x=s*(48+28.45*t*cos(a));z=1673.6+20.7*t*sin(a)-3.1*t*cos(a)
  return (x,-lens(x,z)+5,1675+(z-1675)*.06) if k==blink else (x,-lens(x,z),z)
 patch('Cornea.'+side,eyeball,np.linspace(.0001,1,24),iris,eyes,[blink],s<0)

keys=['Smile','Jaw']
def cavity(a,t,k):
 x,y,z=mouth(a,0,k);x*=t;z=1605+(z-1605)*t
 return x,-177.6+.015*x*x-.37*(z-1605)+5*(1-t*t),z
inner=patch('Mouth interior',cavity,np.linspace(.0001,1,12),inside,lips,keys)
attr=inner.data.color_attributes.new(name='Lip shade',type='FLOAT_COLOR',domain='POINT')
for j,vert in enumerate(inner.data.vertices):
 w=min(1,abs(vert.co.x*1000/26)**8+.16*max(0,sin(2*pi*j/96)))
 attr.data[j].color=(.53-.47*w,.21-.19*w,.143-.122*w,1)
nt=inside.node_tree;shade=nt.nodes.new('ShaderNodeVertexColor');shade.layer_name='Lip shade';shade.location=(-370,0);nt.links.new(shade.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
def teeth(a,t,k):
 x,y,z=mouth(a,0,k);return x,y+.04,z-sin(a)*(.2+.7*(k=='Smile')+2*(k=='Jaw'))*t
def dental(k):return [teeth(j*pi/48,t,k) for t in [0,.5,1] for j in range(1,48)]
ob=make('Upper teeth',dental(''),[(j,j+47,j+48,j+1) for j in range(94) if j%47!=46],scl,lips)
for k in keys:shape(ob,k,dental(k))

for item in (ob,):
 mod=item.modifiers.new('Incisor arc','SOLIDIFY');mod.thickness=.00058
def tongue(k):
 pts=[]
 for j in range(11):
  t=j/10
  for i in range(47):
   a=(i+1)*pi/48
   x,y,z=mouth(-a,0,k)
   z+=sin(a)*(.04+t*(8.23+1.7*(k=='Smile')+4*(k=='Jaw')))
   pts.append((x,-177.6+.015*x*x-.37*(z-1605)+(.065+.74*t*t)*sin(a),z))
 return pts
tongueMat=mat('Tongue | rose',(.82,.365,.303),.49)
ob=make('Tongue',tongue(''),[(j,j+47,j+48,j+1) for j in range(470) if j%47!=46],tongueMat,lips)
for k in keys:shape(ob,k,tongue(k))

# Layered nape locks behind the ear
for s in [-1,1]:
 for j in range(3):
  material=mat('Chestnut | nape',[(.124,.065,.034),(.162,.093,.049),(.107,.058,.031)][j])
  def lock(a,t,k):
   r=(25-2*j)*sin((.23+.769*t)*pi)**.7
   x=50+15*j+9*t+7*t*t
   return s*(x+r*cos(a)),-37+16*j+14*t+r*sin(a),1664-(93-8*j)*t+3*cos(a)*r/20
  ob=patch('Nape',lock,np.linspace(0,1,22),material,eyes,[],s>0)

def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,w,size,hue in [((-.52,-.53,2.18),10,.39,(1,.88,.76)),((.52,-.42,1.75),3.35,.52,(.8,.89,1)),((.2,.44,2.1),12,.4,(1,.9,.75))]:
 B.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=w;o.data.shape='DISK';o.data.size=size;o.data.color=hue;aim(o,(0,-.12,1.68))
S.world=b.data.worlds.new('Studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.24,.29,.35,1)
B.object.camera_add();cam=b.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=.48;cam.data.clip_start=.001
S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=True;S.render.resolution_x=S.render.resolution_y=800;S.render.resolution_percentage=100
def pose(a,k,g,h):
 cam.location=(sin(a),-cos(a)-.07,1.747);aim(cam,(.023,-.07,1.72))
 for key,val in zip(['Blink.L','Blink.R','Smile','LookX'],(k,k,g,h)):ctrl[key]=float(val)
 ctrl.update_tag();b.context.view_layer.update()
pose(.32,0,0,0);B.object.select_all(action='DESELECT');ctrl.select_set(True);b.context.view_layer.objects.active=ctrl
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  a=area.spaces.active;a.region_3d.view_perspective='CAMERA';a.shading.color_type='MATERIAL';a.shading.type='MATERIAL';a.clip_start=.001;a.overlay.show_overlays=False

for n,args in [('Front',(0,0,0,0)),('Smile',(.52,0,.85,-.75)),('Blink',(-.36,1,.5,0)),('Half',(.32,.52,.2,-.46)),('Profile',(-.88,.0,.25,.62)),('Side',(1.24,0,0,0)),('OriginalSmile',(.52,0,0,0)),('Original',(0,0,0,0))]:
 if n.startswith('Original'):
  source.hide_render=False;shell.hide_render=True;eyes.hide_render=lips.hide_render=True
 pose(*args);S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)

source.hide_render=True;shell.hide_render=False;eyes.hide_render=lips.hide_render=False
pose(.28,0,0,0);S.render.fps=30;S.frame_start=1;S.frame_end=100
for k,keys in {'LookX':[(1,.3),(18,.3),(28,-.73),(62,-.65),(81,0)],'LookZ':[(1,-.58),(18,-.58),(33,.27),(64,.18),(89,0)],'Blink.L':[(1,0),(35,0),(38,1),(39,1),(44,0),(100,0)],'Blink.R':[(1,0),(35,0),(38,1),(39,1),(44,0),(100,0)],'Smile':[(1,0),(39,0),(58,.9),(77,.85),(100,0)],'Jaw':[(1,0),(47,0),(59,.15),(75,0)]}.items():
 for frame,value in keys:
  ctrl[k]=float(value);ctrl.keyframe_insert(data_path='["'+k+'"]',frame=frame)
S.frame_set(1);S.render.filepath='//Preview/'
b.context.preferences.filepaths.save_version=0;B.wm.save_as_mainfile(filepath=root+'/Portrait04.blend')

