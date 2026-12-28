import bpy as b,numpy as np,os,math
from math import sin,cos,pi,sqrt,exp
from mathutils import Vector
B=b.ops
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R11');os.makedirs(root,exist_ok=True)
B.wm.read_factory_settings(use_empty=True);S=b.context.scene

def group(n):
 c=b.data.collections.new(n);S.collection.children.link(c);return c
base=group('01 | Head and neck');eyes=group('02 | Eyes and brows');lips=group('03 | Mouth');rig=group('04 | Performance');studio=group('05 | Studio')
def mat(n,c,rough=.65):
 m=b.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Specular IOR Level'].default_value=.18;m.diffuse_color=(*c,1);return m
def make(n,pts,fs,material,g):
 me=b.data.meshes.new(n);me.from_pydata((np.asarray(pts)*.001).tolist(),[],fs);me.update()
 o=b.data.objects.new(n,me);g.objects.link(o);me.materials.append(material);me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool));return o
skin=mat('Skin',(1,.699,.53));lash=mat('Eyeliner',(.009,.005,.007));rose=mat('Vermilion',(.94,.545,.43));inside=mat('Oral cavity',(.77,.327,.276));scl=mat('Porcelain',(.98,.935,.88))
ctrl=b.data.objects.new('Performance',None);rig.objects.link(ctrl);ctrl.empty_display_size=.02;ctrl.location=(.24,0,1.58)
for k in ['Blink.L','Blink.R','Smile','LookX','LookZ','Jaw']:
 ctrl[k]=0.;ctrl.id_properties_ui(k).update(min=-1 if 'Look' in k else 0,max=1)
def driver(o,prop,key,expr='v',ix=None):
 f=o.driver_add(prop) if ix==None else o.driver_add(prop,ix);d=f.driver;var=d.variables.new();var.name='v';var.targets[0].id=ctrl;var.targets[0].data_path='["'+key+'"]';d.expression=expr
def shape(o,key,pts):
 if not o.data.shape_keys:o.shape_key_add(name='Basis')
 k=o.shape_key_add(name=key);k.data.foreach_set('co',(np.array(pts,dtype='f')*.001).ravel());driver(k,'value',key)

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
(1572,[0,5,10,14,17,20,22,24,25,25,25,25,24],[161,160,156,151,146,140,134,128,122,116,110,104,98]),
(1581,[0,8,16,23,29,33,37,40,41,42,42,42,41],[169,168,164,158,149,143,135,126,119,112,105,98,91]),
(1593,[0,10,19,28,36,43,49,53,55,56,56,55,54],[173,172,168,162,155,147,138,128,119,110,101,92,83]),
(1605,[0,10,20,30,40,49,56,62,66,68,68,67,66],[177,176,171,166,160,151,142,132,122,112,102,92,82]),
(1617,[0,10,20,30,40,50,59,67,73,76,77,77,76],[185,183,177,171,165,159,151,141,130,119,108,97,86]),
(1628,[0,10,20,30,40,50,60,69,76,81,83,84,83],[186,184,179,173,167,161,155,146,135,124,113,102,91]),
(1640,[0,10,20,30,40,50,60,70,78,84,87,88,88],[193,187,179,172,167,162,157,151,139,128,117,106,95]),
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
 if abs(u)>120:
  x,y,_=section(math.copysign(120,u),z);t=(abs(u)-120)/30
  return x*(1-.31*t*t),y+36*t,z
 j=max(0,min(11,int(abs(u)/10)));t=abs(u)/10-j
 k=next(i for i in range(len(rows)-1) if rows[i+1][0]>=z)
 def value(axis):
  def v(i):
   r=rows[min(len(rows)-1,max(0,i))][axis]
   return cubic(r[j-1] if j else (-r[1] if axis==1 else r[1]),r[j],r[j+1],r[min(j+2,12)],t)
  return cubic(v(k-1),v(k),v(k+1),v(k+2),(z-rows[k][0])/(rows[k+1][0]-rows[k][0]))
 return math.copysign(value(1),u),-value(2),z
def surface(u,z,k):
 sign=1 if u>=0 else -1
 r=abs(u);ang=u*pi/240
 zz=max(1566,min(z,1740))
 x,y,_=section(sign*min(r,110),zz)
 if r>110:
  a=(r-110)/130*pi*.5
  end=np.interp(zz,[1566,1581,1605,1628,1665,1700],[ -111,-71,-15,24,52,58])
  x=x*cos(a);y+=(end-y)*sin(a)
 if z<1566:
  a=(1566-z)/12
  x*=1-a;y=-128+(y+128)*(1-a);z=1566+a*1.6
 if z>=1620:
  weight=min(1,max(0,(r-76)/65))*min(1,(z-1620)/67)
  x+=sign*weight*6.5*sin(r*pi/240)
 if z>1707:
  f=min(1,(z-1707)/60);f=f*f*(3-2*f)
  a=max(0,(z-1719)/108)*pi/2
  x=x*(1-f)+f*103*sin(ang)*cos(a)
  y=y*(1-f)+f*(-57-121*cos(ang)*cos(a))
  z=1719+103*sin(a) if z>1719 else z
 if k=='Smile':
  cheek=exp(-((abs(x)-49)/29)**2-((z-1638)/23)**2);z+=2.8*cheek;y-=1.75*cheek
 if k=='Jaw':z-=4.8*exp(-((z-1580)/28)**2-(x/50)**2)
 return x,y,z
# Shared outer box vertices. Four quadrants around each opening.
cells={};fs=[];coords=[];loops=[]
def vertex(u,z):
 if u==240:u=-240
 key=(u,z)
 if key not in cells:cells[key]=len(coords);coords.append(key)
 return cells[key]
boxes=[(12,84,1644,1716),(-84,-12,1644,1716),(-48,48,1584,1632)]
for z in range(1560,1824,6):
 for u in range(-240,240,6):
  if not any(a<=u<b1 and c<=z<d for a,b1,c,d in boxes):
   fs.append((vertex(u,z),vertex(u+6,z),vertex(u+6,z+6),vertex(u,z+6)))
for a,b1,c,d in boxes:
 mid=(c+d)//2
 border=[(b1,z) for z in range(mid,d,6)]+[(u,d) for u in range(b1,a,-6)]+[(a,z) for z in range(d,c,-6)]+[(u,c) for u in range(a,b1,6)]+[(b1,z) for z in range(c,mid,6)]
 assert len(border)==48
 loops.append([cells[p] for p in border])
sizes=[8,8,7]
n=len(coords)
for ring,num in zip(loops,sizes):
 for _ in range(num):
  nxt=list(range(n,n+48));n+=48
  for j in range(48):fs.append((ring[j-1],ring[j],nxt[j],nxt[j-1]))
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
 r=(abs(u)**2.18+abs(v-.065)**2.18)**(1/2.18)
 th=np.arctan2(v-.065,u)
 wht=mix(np.array([1,.95,.9]),[.47,.34,.34],.68*ease((v+.03)/.72))
 # Honey crescent with a tapered pupil and broken rays
 t=ease((-v+.07)/.74)
 col=mix(np.array([.009,.005,.008]),[.96,.51,.079],t)
 col+=((.05*np.sin(39*th+3*r)+.025*np.sin(77*th-5*r))*t)[...,None]*np.array([1,.71,.22])
 col=mix(col,[.046,.021,.023],ease((r-.78)/.22)*(.61+.39*ease((v+.84)/.66)))
 pup=np.hypot(u*.86,(v-.31)*.83)+.48*abs(u)*ease(-v*6)-.02*np.cos(th*5)*ease(-v*6)+.023*np.sin(th*17)*ease(-v*5)
 col=mix(col,[.004,.002,.004],1-ease((pup-.659)/.085))
 col=mix(col,[1,.704,.204],.82*blob(0,-.75,.48,.18))
 col=mix(col,[.99,.97,.99],.88*ease((blob(-.57,.29,.127,.18)+.44*blob(-.49,.085,.079,.117)-.075)*2.05))
 col=mix(col,[1,.96,.89],.36*blob(.59,-.39,.071,.08))
 wht=mix(wht,[1,.715,.552],.80*ease((-v-.47)/.52))
 col=mix(col,wht,ease((r-.925)/.15))
 rgba=np.ones((768,768,4),'f');rgba[:,:,:3]=np.clip(col,0,1)
 im=b.data.images.new('Honey iris '+str(sign),768,768,alpha=True,float_buffer=True)
 im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(rgba.ravel());im.pack()
 return im
def lens(x,z):
 return 161.8-.006*(abs(x)-48)**2-.0035*(z-1675)**2-.28*(abs(x)-48)
def edge(a,k,s):
 c=cos(a);f=sin(a);x=s*(48.6+27.3*c)
 z=1674.6-2.55*c+(17.1 if f>0 else 18.85)*f*(1+(.12 if f>0 else .31)*c*c)
 if k=='Blink.'+('L' if s>0 else 'R'):z=1675-1.2*c-4.1*f*f+.09*f
 if k=='Smile':z+=1.65+.42*c
 return x,z
def mouth(a,t,k):
 c=cos(a);f=sin(a);sm=k=='Smile';jaw=k=='Jaw'
 x=(28.4+1.9*sm)*c;z=1604.8+(5.85+3.1*sm)*c*c+f*((4.12 if f>0 else 6.42)+1.45*sm+(1 if f>0 else 8)*jaw)
 return x,-179.4+.014*x*x-.285*(z-1605),z
def topology(k):
 pts=[surface(u,z,k) for u,z in coords]
 for index,(ring,num) in enumerate(zip(loops,sizes)):
  for r in range(num,0,-1):
   t=((r-1)/num)**1.28
   for j,idx in enumerate(ring):
    a=j*pi/24;ox,oy,oz=pts[idx]
    if index==2:
     x,y,z=mouth(a,0,k)
     x=x*(1-t)+ox*t;z=z*(1-t)+oz*t
     y=y*(1-t)+oy*t-1.8*sin(pi*t)*exp(-3*t)-1.25*sin(2*pi*t)*sin(a)**2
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
 end=len(coords)+sum(sizes[:j+1])*48;pinned[end-48:end]=True
for j,(u,z) in enumerate(coords):
 if z in (1560,1824):pinned[j]=True
def fair(p):
 for _ in range(5):
  avg=np.stack([np.bincount(ii,weights=a[jj],minlength=n)/val for a in p.T],axis=1)
  p[~pinned]+=.57*(avg-p)[~pinned]
 p[:,1]-=1.05*np.exp(-(p[:,0]/6.8)**2-((p[:,2]-1640)/8.6)**2)
 x=p[:,0];z=p[:,2]
 weight=np.clip((z-1626)/6,0,1)*np.clip((1661-z)/7,0,1)*np.clip((16-np.abs(x))/5,0,1)
 p[:,1]-=weight*(1.25*np.exp(-(x/6.7)**2-((z-1640)/7.2)**2)+1.4*np.exp(-(x/5.5)**2-((z-1651)/13)**2)+1.35*np.exp(-((np.abs(x)-6)/3.6)**2-((z-1637)/3.8)**2))
 for _ in range(10):
  weight=.63*np.maximum(np.clip((p[:,2]-1708)/34,0,1),np.clip((p[:,1]+105)/50,0,1))
  weight[pinned]=0
  avg=np.stack([np.bincount(ii,weights=a[jj],minlength=n)/val for a in p.T],axis=1)
  p+=(avg-p)*weight[:,None]
 # A softer subnasal break and a narrower chin pad.
 x,y,z=p.T
 y+=1.75*np.exp(-(x/10)**2-((z-1628)/5.1)**2)-1.45*np.exp(-(x/17)**2-((z-1582)/7.8)**2)
 x*=1-.075*np.exp(-((z-1579)/14)**2)
 return p
P=topology('')
cap=[[vertex(u,z) for u in range(-240,240,6)] for z in (1560,1824)]
face=make('Head | Face and cranium',P,fs+[cap[0][::-1],cap[1]],skin,base)
seam=set(vertex(-240,z) for z in range(1560,1825,6))
for e in face.data.edges:
 if all(v in seam for v in e.vertices) or any(all(v in ring for v in e.vertices) for ring in cap):e.use_seam=True
for k in ['Blink.L','Blink.R','Smile','Jaw']:shape(face,k,topology(k))
uvface=face.data.uv_layers.new(name='Face')
B.object.select_all(action='DESELECT')
face.select_set(True);b.context.view_layer.objects.active=face
B.object.mode_set(mode='EDIT');B.mesh.select_all(action='SELECT')
B.uv.unwrap(method='ANGLE_BASED',margin=.024)
B.object.mode_set(mode='OBJECT')
face.modifiers.new('Surface refinement','SUBSURF').levels=1
for j,key in enumerate(['Eye.L','Eye.R','Lips']):
 first=len(coords)+48*sum(sizes[:j]);face.vertex_groups.new(name=key).add(list(range(first,first+sizes[j]*48)),1,'REPLACE')
att=face.data.color_attributes.new(name='Complexion',type='FLOAT_COLOR',domain='POINT')
for j,(x,y,z) in enumerate(P):
 blush=exp(-((abs(x)-50)/22)**2-((z-1640)/14)**2)
 a=max(0,1-(len(P)-1-j)//48/3) if j>=len(P)-48*3 else 0
 att.data[j].color=(1-.046*a,.70-.087*blush-.148*a,.53-.049*blush-.084*a,1)
 if abs(x)<14 and 1628<z<1647:
  shade=.19*exp(-((abs(x)-4.8)/2.6)**2-((z-1634.5)/2.4)**2)+.052*exp(-(x/8)**2-((z-1633)/3)**2)
  att.data[j].color=(1-shade,.70*(1-shade),.53*(1-shade),1)
nt=skin.node_tree;ch=nt.nodes.new('ShaderNodeVertexColor');ch.layer_name='Complexion';ch.location=(-420,100);nt.links.new(ch.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
for s,side in [(1,'L'),(-1,'R')]:
 blink='Blink.'+side
 def line(a,t,k):
  x,z=edge(a,k,s);f=sin(a);c=cos(a)
  r=(.001+max(f,0)**.54*5.85+(5.15 if f>=0 else 2.2)*max(c,0)**10) if k!=blink else (.25+max(0,f)*1.85)
  z+=r*t*(1 if f>=0 else -1);x+=s*c*t*(.36 if k==blink else (1.15+1.9*max(c,0)**4 if f>=0 else .06))
  return x,-lens(x,z)-1.75-(1.7*t if f>=0 or k==blink else .004*t),z
 patch('Lashes.'+side,line,[-.12,0,.32,.65,1],lash,eyes,[blink,'Smile'],s<0)
 def brow(a,t,k):
  u=a/(2*pi);x=s*(20+51*u);z=1715+4.1*sin(u*pi)-2*u+1.6*(k=='Smile')+(t-.5)*3.6*sin(u*pi)**.48
  return x,surface(x,z,k)[1]-2.8,z
 verts=[brow(a*2*pi/32,t,'') for t in [0,1] for a in range(33)]
 ob=make('Brow.'+side,verts,[(j,j+1,j+34,j+33) for j in range(32)],mat('Chestnut.'+side,(.128,.061,.042)),eyes)
 shape(ob,'Smile',[brow(a*2*pi/32,t,'Smile') for t in [0,1] for a in range(33)])
 target=b.data.objects.new('Gaze.'+side,None);rig.objects.link(target);target.empty_display_size=.002
 driver(target,'location','LookX',str(s*.0485)+'+.006*v',0);driver(target,'location','LookZ','1.6758+.005*v',2)
 iris=scl.copy();iris.name='Amber.'+side;nt=iris.node_tree
 def node(typ,x,y):
  n=nt.nodes.new('ShaderNode'+typ);n.location=(x,y);return n
 co=node('TexCoord',-1300,0);co.object=target
 sep=node('SeparateXYZ',-1080,0);nt.links.new(co.outputs['Object'],sep.inputs[0])
 proj=node('CombineXYZ',-880,0);nt.links.new(sep.outputs[0],proj.inputs[0]);nt.links.new(sep.outputs[2],proj.inputs[1])
 uv=node('VectorMath',-680,0);uv.operation='MULTIPLY_ADD';uv.inputs[1].default_value=(13.03,11.60,0);uv.inputs[2].default_value=(.5,.5,0)
 nt.links.new(proj.outputs[0],uv.inputs[0])
 img=node('TexImage',-450,0);img.image=iris_atlas(s);img.extension='EXTEND';nt.links.new(uv.outputs[0],img.inputs[0])
 bs=nt.nodes.get('Principled BSDF');nt.links.new(img.outputs[0],bs.inputs[0]);bs.inputs['Roughness'].default_value=.32;bs.inputs['Specular IOR Level'].default_value=.085
 def eyeball(a,t,k):
  x=s*(48.6+29.5*t*cos(a));z=1674+23.5*t*sin(a)-2.25*t*cos(a)
  return (x,-lens(x,z)+5,1675+(z-1675)*.06) if k==blink else (x,-lens(x,z),z)
 patch('Cornea.'+side,eyeball,np.linspace(.0001,1,24),iris,eyes,[blink],s<0)

keys=['Smile','Jaw']
def cavity(a,t,k):
 x,y,z=mouth(a,0,k);x*=t;z=1605+(z-1605)*t
 return x,-179.4+.014*x*x-.285*(z-1605)+.65*(1-t),z
inner=patch('Mouth interior',cavity,np.linspace(.0001,1,12),inside,lips,keys)
attr=inner.data.color_attributes.new(name='Lip shade',type='FLOAT_COLOR',domain='POINT')
for j,vert in enumerate(inner.data.vertices):
 w=min(1,abs(vert.co.x*1000/26.6)**6+.48*max(0,sin(2*pi*j/96))*(j//96/11)**1.45+.08*(j//96/11)**4)
 attr.data[j].color=(.94-.91*w,.395-.38*w,.31-.302*w,1)
nt=inside.node_tree;shade=nt.nodes.new('ShaderNodeVertexColor');shade.layer_name='Lip shade';shade.location=(-370,0);nt.links.new(shade.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
def teeth(a,t,k):
 x,y,z=mouth(a,0,k);return x,y-.25,z-sin(a)*(.05+.94*(k=='Smile')+2*(k=='Jaw'))*t
def dental(k):return [teeth(j*pi/48,t,k) for t in [0,.5,1] for j in range(1,48)]
ob=make('Upper teeth',dental(''),[(j,j+47,j+48,j+1) for j in range(94) if j%47!=46],scl,lips)
for k in keys:shape(ob,k,dental(k))


# Signed independent controls, applied in rest space.
extra=['BrowHeight.L','BrowHeight.R','BrowTilt.L','BrowTilt.R','Corner.L','Corner.R','Round','LipSeal','Wide.L','Wide.R','Squint.L','Squint.R']
for k in extra:
 ctrl[k]=0.;ctrl.id_properties_ui(k).update(min=-1 if k.startswith(('Corner','Brow')) else 0,max=1)
def points(obj):
 p=np.empty(len(obj.data.vertices)*3,'f');obj.data.vertices.foreach_get('co',p);return p.reshape(-1,3)*1000
for obj in [face]+list(lips.objects)+[o for o in eyes.objects if o.type=='MESH']:
 p=points(obj);x,y,z=p.T;ax=abs(x)
 for key in extra:
  d=np.zeros_like(p)
  side=1 if key.endswith('L') else -1
  if key.startswith('Brow'):
   if not obj.name.startswith('Brow') or obj.name[-1]!=key[-1]:continue
   d[:,2]=7 if 'Height' in key else (ax-43)*.29
   d[:,1]=-.15*abs(d[:,2])
  elif key.startswith(('Squint','Wide')):
   if obj!=face and not obj.name.startswith(('Lashes','Cornea')):continue
   if obj.name.startswith('Cornea'):continue
   mask=np.clip((x*side-4)/12,0,1)*np.clip((86-ax)/12,0,1)*np.clip((36-abs(z-1674))/14,0,1)*np.clip((-y-114)/20,0,1)
   d[:,2]=mask*(z-1674)*(-.33 if key.startswith('Squint') else .13)
  else:
   if obj!=face and obj not in list(lips.objects):continue
   mask=np.clip((47-ax)/15,0,1)*np.clip((27-abs(z-1606))/14,0,1)*np.clip((-y-120)/27,0,1)
   if key.startswith('Corner'):
    d[:,2]=mask*np.clip(x*side/27,0,1)**2*9.3
   if key=='Round':
    d[:,0]=-x*mask*.28;d[:,1]=-3.5*mask;d[:,2]=(z-1606)*.34*mask
   if key=='LipSeal':
    delta=z-1604.8-5.85*(ax/28.4)**2
    d[:,2]=-np.clip(delta,-6.65,4.25)*mask*.90
    d[:,1]=-.285*d[:,2]
  if np.any(d):
   shape(obj,key,p+d)
   sh=obj.data.shape_keys.key_blocks[key]
   if key.startswith(('Corner','Brow')):sh.slider_min=-1
   if key.startswith(('Squint','Wide')):
    dr=next(f.driver for f in obj.data.shape_keys.animation_data.drivers if key in f.data_path)
    v=dr.variables.new();v.name='blink';v.targets[0].id=ctrl;v.targets[0].data_path='["Blink.'+key[-1]+'"]';v=dr.variables.new();v.name='grin';v.targets[0].id=ctrl;v.targets[0].data_path='["Smile"]'
    dr.expression=('(v+(1-v)*0.23*grin)*(1-blink)' if key.startswith('Squint') else 'v*(1-blink)')

# Limit competing muscle displacements before they reach the mouth loops.
for obj in [face]+list(lips.objects):
 for fc in obj.data.shape_keys.animation_data.drivers:
  dr=fc.driver;key=dr.variables[0].targets[0].data_path.split('"')[1]
  if key not in ('Smile','Jaw','Round','Corner.L','Corner.R','LipSeal'):continue
  for alias,prop in [('seal','LipSeal'),('grin','Smile'),('oo','Round'),('jaw','Jaw')]:
   v=dr.variables.new();v.name=alias;v.targets[0].id=ctrl;v.targets[0].data_path='["'+prop+'"]'
  dr.expression={'Smile':'v*(1-0.90*seal)*(1-0.45*oo)','Jaw':'v*(1-seal)*(1-0.28*grin)*(1-0.22*oo)','Round':'v*(1-0.65*seal)*(1-0.3*grin)','LipSeal':'v'}.get(key,'v*(1-0.47*oo)*(1-0.38*grin)*(1-0.24*jaw*(1-seal))')

# Dark contact line appears only when the lips meet.
nt=inside.node_tree
mix=nt.nodes.new('ShaderNodeMixRGB');mix.location=(-175,0)
mix.inputs[2].default_value=(.114,.033,.026,1)
driver(mix.inputs[0],'default_value','LipSeal','v*v')
nt.links.new(shade.outputs[0],mix.inputs[1]);nt.links.new(mix.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])


ears=group('04A | Ears')
neckMat=mat('Neck skin',(.91,.61,.46))
def neck(a,t,k):
 radius=43+5*(1-t)**4+3*t**4
 return radius*sin(a),-50-(radius+3)*cos(a)-7*t,1510+t*116
neckObj=patch('Neck',neck,np.linspace(0,1,30),neckMat,base,[])
earMat=skin.copy();earMat.name='Ear skin'
for side,s in [('L',1),('R',-1)]:
 def ear(a,t,k):
  u=cos(a)*sin(t*pi);w=sin(a)*sin(t*pi)
  h=cos(t*pi);rho=math.hypot(u,w)
  d=9*h
  if h>0:d+=4*exp(-((rho-.8)/.13)**2)-5.8*exp(-((u+.08)/.5)**2-((w-.02)/.51)**2)+2.3*exp(-((rho-.49)/.11)**2)
  r=17*u*(1+.2*w)+4.8*w
  return s*(96+.71*r+.70*d),-86+.70*r-.71*d,1656+26*w
 obj=patch('Ear.'+side,ear,np.linspace(.001,.999,44),earMat,ears,[],s<0)
 tone=obj.data.color_attributes.new(name='Complexion',type='FLOAT_COLOR',domain='POINT')
 for j,v in enumerate(obj.data.vertices):
  f=exp(-((j//96-5)/5)**2)
  tone.data[j].color=(.98-.26*f,.66-.34*f,.51-.26*f,1)
for ob in list(S.objects):
 if ob.type=='MESH':
  b.context.view_layer.objects.active=ob;ob.select_set(True)
  B.object.origin_set(type='ORIGIN_GEOMETRY',center='BOUNDS')
  ob.select_set(False)

for grp in [eyes,lips]:
 for o in list(grp.objects):
  if o.type=='EMPTY':
   rig.objects.link(o);grp.objects.unlink(o)
for o in list(eyes.objects):
 key=o.name.split('.')[0]
 if not b.data.collections.get(key):group(key)
 b.data.collections[key].objects.link(o);eyes.objects.unlink(o)
b.data.collections.remove(eyes)
for n in ['Brow','Lashes','Cornea']:
 g=b.data.collections.get(n)
 if g:g.name={'Brow':'02A | Brows','Lashes':'02B | Lashes','Cornea':'02C | Eyes'}[n]

data=np.load('ResourceEdit/PlayerModel/Work/Head09Source.npz')
v,vc,uv,inv,cnt=[data[k] for k in ['v','vc','uv','inv','count']]
start=np.cumsum(np.r_[0,cnt[:-1]])
x,y,z=v.T;X=abs(x);D=-y
tex=mat('HD | Equipment',(1,1,1))
nt=tex.node_tree;tn=nt.nodes.new('ShaderNodeTexImage');tn.location=(-400,200);tn.image=b.data.images.load(os.path.abspath('ResourceEdit/PlayerModel/HD/Texture/Cloth.png'));tn.image.pack();nt.links.new(tn.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
hair=group('05 | Hair');cap=group('06 | Cap and goggles')
skinHD=(vc[:,0]>.74)&(vc[:,1]>.48)&(vc[:,2]>.34)
drop=(D>35)&(z<1732)&(X<112)&skinHD
drop |= (X<81)&(D>66)&(D<172)&(z<1716)&((X<70)|(D<152))
drop |= (z<1620)&(X<80)&(D>-15)
drop |= (D>10)&(D<136)&(X<91)&(z<1680)
drop |= (D>126)&(D<172)&(z<1738)&(X<69)
drop |= (z<1604)&(D>-63)&(X<104)
drop |= (z<1666)&(D>32)&(X<118)&(D<117)
drop |= (z<1666)&(D>-20)&(X<97)&(vc[:,0]>.64)
drop |= (X<76)&(X>38)&(D<184)&(z<1704)&(z>1681)
drop &= ~((X>79)&(X<102)&(D>144)&(z>1643)&(z<1690)&(vc[:,0]<.74))
good=~np.logical_or.reduceat(drop[inv],start)
hat=np.add.reduceat(z[inv],start)/cnt>1740
hat |= np.logical_or.reduceat(((X>135)&(z>1690)) [inv],start)
P=v.copy();P[:,1]-=5*np.clip((D-136)/30,0,1)
for name,g,mask in [('Hair',hair,good&~hat),('Headgear',cap,good&hat)]:
 ids=np.repeat(mask,cnt);used,local=np.unique(inv[ids],return_inverse=True)
 o=make(name,P[used],np.split(local,np.cumsum(cnt[mask])[:-1]),tex,g);o.data.uv_layers.new().data.foreach_set('uv',uv[ids].ravel())

 # Remove isolated scraps of the source face left by the trim.
 import bmesh
 bm=bmesh.new();bm.from_mesh(o.data)
 unseen=set(bm.verts);scraps=[]
 while unseen:
  chunk=[unseen.pop()]
  for pt in chunk:
   for e in pt.link_edges:
    q=e.other_vert(pt)
    if q in unseen:unseen.remove(q);chunk.append(q)
  if len(chunk)<24:scraps.extend(chunk)
 if scraps:bmesh.ops.delete(bm,geom=scraps,context='VERTS')
 bm.to_mesh(o.data);bm.free()
# Close the nape behind the locks without changing the front silhouette.
N=24
def lock(n,root,tip,rad,colour):
 def sweep(a,t,k):
  x,y,z=root;X,Y,Z=tip
  w=rad*(.02+sin(t*pi)**.6)
  return x+(X-x)*t+w*cos(a),y+(Y-y)*t+w*.8*sin(a),z+(Z-z)*t
 return patch(n,sweep,np.linspace(0,1,22),colour,hair,[],True)
dark=mat('Nape',(.079,.042,.025));lit=mat('Chestnut',(.133,.071,.041))
for j in range(-5,6):
 a=j*.27
 lock('Underlayer', (95*sin(a),-53+116*cos(a),1728),(110*sin(a),-34+95*cos(a),1566+abs(j)*7),24,dark if j%2 else lit)
for s in (-1,1):
 lock('Temple curl',(s*95,-149,1701),(s*78,-153,1644),9,lit)
 lock('Sideburn',(s*90,-108,1748),(s*98,-115,1624),19,dark)

def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for pos,w,size,hue in [((-.42,-.65,2.14),8,.58,(1,.88,.76)),((.52,-.42,1.72),5,.5,(.8,.89,1)),((.2,.44,2.1),12,.4,(1,.9,.75))]:
 B.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=w;o.data.shape='DISK';o.data.size=size;o.data.color=hue;aim(o,(0,-.12,1.68))
S.world=b.data.worlds.new('Studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.28,.36,.41,1)
B.object.camera_add();cam=b.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale= .48;cam.data.clip_start=.001
S.render.engine='CYCLES';S.cycles.samples=7;S.cycles.use_denoising=True;S.render.resolution_x=S.render.resolution_y=800;S.render.resolution_percentage=100
def pose(a,k,g,h):
 cam.location=(sin(a),-cos(a)-.07,1.747);aim(cam,(.023,-.07,1.72))
 for key,val in zip(['Blink.L','Blink.R','Smile','LookX'],(k,k,g,h)):ctrl[key]=float(val)
 ctrl.update_tag();b.context.view_layer.update()
for o in list(S.objects):
 if o.type in ['CAMERA','LIGHT']:
  for g in list(o.users_collection):g.objects.unlink(o)
  studio.objects.link(o)
pose(.32,0,0,0);B.object.select_all(action='DESELECT');ctrl.select_set(True);b.context.view_layer.objects.active=ctrl
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  a=area.spaces.active;a.region_3d.view_perspective='CAMERA';a.shading.color_type='MATERIAL';a.shading.type='MATERIAL';a.clip_start=.001;a.overlay.show_overlays=False


def setpose(a,values):
 for k in list(ctrl.keys()):ctrl[k]=float(values.get(k,0))
 pose(a,0,values.get('Smile',0),values.get('LookX',0))
 for k,val in values.items():ctrl[k]=float(val)
 ctrl.update_tag();b.context.view_layer.update()
def render(n,a,values={}):
 setpose(a,values);S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)
setpose(0,{})
S.render.filepath='//Preview/'
b.context.preferences.filepaths.save_version=0;B.wm.save_as_mainfile(filepath=root+'/Mechanic11.blend')
B.wm.open_mainfile(filepath=root+'/Mechanic11.blend')
S=b.context.scene;cam=S.camera;ctrl=b.data.objects['Performance'];hair=b.data.collections['05 | Hair'];cap=b.data.collections['06 | Cap and goggles']
S.render.use_persistent_data=True
render('Front',0)
S.cycles.samples=4;S.render.resolution_x=S.render.resolution_y=600;cam.data.ortho_scale=.565
render('Angle',.52,{'Smile':.8,'LookX':-.7})
render("Wink",-.33,{'Blink.L':1,'Corner.R':.9,'BrowHeight.R':.8,'Smile':.36})
render("Concern",0,{'Corner.L':-1,'Corner.R':-1,'BrowTilt.R':-1,'BrowTilt.L':-1,'LookZ':-.7,'LipSeal':.76})
render("Half",.25,{'Blink.L':.5,'Blink.R':.5,'Smile':.67})
render("Side",1.57)
render("Rear",3.14)
render("Seal",.12,{'LipSeal':1,'Jaw':1,'Smile':1,'Corner.L':-1,'Corner.R':-1})
render("Strong",-.47,{'Round':1,'Jaw':1,'Smile':1,'Corner.L':-1,'Corner.R':1,'Wide.L':1,'Squint.R':1,'LookX':.8})
hair.hide_render=cap.hide_render=True
cam.data.ortho_scale=.385
render('Base',.36)
render('Back',2.2)

