import bpy as b,bmesh,numpy as np,os,math
from mathutils import Vector as V, Matrix
from math import sin,cos,pi,sqrt,exp
B=b.ops
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R14');os.makedirs(root,exist_ok=True)
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R13/Pose13.blend'))
B.object.mode_set(mode='OBJECT')
r=b.data.objects['SmartRigArmature'];S=b.context.scene;cam=S.camera
def xyz(o):
 x=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',x.ravel());return x*1000
def material(n,c,rough=.5,metal=0):
 m=b.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1)
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 return m
def shell(n,g,mat,rings,closed=False):
 h=len(rings);w=len(rings[0]);fs=[]
 for j in range(h if closed else h-1):
  for i in range(w):
   a=j*w+i;d=j*w+(i+1)%w;fs.append((a,d,(d+w)%(w*h),(a+w)%(w*h)))
 if not closed:fs.extend([list(reversed(range(w))),list(range((h-1)*w,h*w))])
 me=b.data.meshes.new(n);me.from_pydata([tuple(V(p)*.001) for row in rings for p in row],[],fs)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(me);bm.free()
 me.materials.append(mat);me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
 o=b.data.objects.new(n,me);g.objects.link(o);return o
def angles(n):return [j*2*pi/n for j in range(n)]
def pipe(n,g,m,pts,r,closed=False,segs=8):
 pts=list(map(V,pts));rings=[];last=None
 for i,p in enumerate(pts):
  d=(pts[(i+1)%len(pts) if closed else min(i+1,len(pts)-1)]-pts[i-1 if closed else max(i-1,0)]).normalized()
  if last is None:last=d.orthogonal()
  v=d.cross(last).normalized();u=v.cross(d);last=u
  rings.append([p+r*(cos(a)*u+sin(a)*v) for a in angles(segs)])
 return shell(n,g,m,rings,closed)
def lathe(n,g,m,org,axis,profile,closed=False,num=64):
 z=V(axis).normalized();x=z.orthogonal().normalized();y=z.cross(x)
 return shell(n,g,m,[[V(org)+z*float(h)+float(r)*(x*cos(a)+y*sin(a)) for a in angles(num)] for r,h in profile],closed)
def bead(n,g,m,p,z,r,h):
 return lathe(n,g,m,p,z,[(r*cos(a),h*sin(a)) for a in np.linspace(-1.53,1.53,12)],False,24)

def group(n):
 g=b.data.collections.new(n);S.collection.children.link(g);return g
coat=group('10 | Tailored jacket');sleeve=group('11 | Short sleeves');collar=group('12 | Collar and lining');strap=group('13 | Chest harness');clasp=group('14 | Buckles and insignia')
def mat(n):return b.data.materials[n]
gold=mat('Satin champagne');rim=mat('Polished bevel');bronze=mat('Oxidised brass');black=mat('Graphite');light=mat('Flax stitches')
def weave(name,c,rough=.64,k=.10):
 m=material(name,c,rough);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-830,-200)
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-580,-200);noise.inputs['Scale'].default_value=790;noise.inputs['Detail'].default_value=1.5
 bump=nt.nodes.new('ShaderNodeBump');bump.location=(-270,-200);bump.inputs['Strength'].default_value=k;bump.inputs['Distance'].default_value=.00038
 nt.links.new(tex.outputs['Object'],noise.inputs['Vector']);nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
 return m
yellow=weave('Flight canvas | honey',(1,.595,.121));ochre=weave('Shoulder twill',(.795,.386,.057));pale=weave('Folded canvas',(1,.69,.232));line=material('Seam shadow',(.48,.208,.04))
ivory=weave('Cream cotton',(.96,.881,.724));shirt=weave('Piqué knit',(.80,.791,.748));navy=weave('Storm binding',(.025,.032,.042));hide=weave('Harness leather',(.028,.021,.022),.41,.18);edge=material('Leather edge',(.113,.051,.024),.46);teal=material('Enamel | lagoon',(.02,.155,.18),.22,.36)
def trim(obj,test):
 bm=bmesh.new();bm.from_mesh(obj.data)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if test(*v.co)],context='VERTS')
 bm.to_mesh(obj.data);bm.free();obj.data.update()
trim(b.data.objects['Legs and boots'],lambda x,y,z:z>1.149)
arms=b.data.objects['Jacket and arms'];b.data.objects.remove(arms,do_unlink=True)
pack=b.data.objects['Pack and harness'];trim(pack,lambda x,y,z:y<.055 and z>1.145);pack.name='Rucksack'
for key in ['Cravat','Undershirt','Ribbed neckline','Collar piping']:b.data.objects.remove(b.data.objects[key],do_unlink=True)
def seq(a,b,n):return [float(v) for v in np.linspace(a,b,n)]
def curve(points,t):
 # Catmull-Rom guide
 n=len(points);u=max(0,min(t,1))*(n-1);i=min(int(u),n-2);f=u-i
 a,b,c,d=[V(points[max(0,min(n-1,j))]) for j in (i-1,i,i+1,i+2)]
 return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))
def profile(rows,z):
 i=next((j for j in range(len(rows)-1) if z<=rows[j+1][0]),len(rows)-2)
 return curve([row[1:] for row in rows],(i+(z-rows[i][0])/(rows[i+1][0]-rows[i][0]))/(len(rows)-1))
def panel(n,g,m,func,us,ts,th=2,bev=.7):
 vs=[func(u,t) for t in ts for u in us];w=len(us)
 fs=[(j,j+1,j+w+1,j+w) for j in range(len(vs)-w) if (j+1)%w]
 me=b.data.meshes.new(n);me.from_pydata([V(p)*.001 for p in vs],[],fs);me.update();me.materials.append(m);me.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
 o=b.data.objects.new(n,me);g.objects.link(o)
 if th:
  md=o.modifiers.new('Cloth thickness','SOLIDIFY');md.thickness=th*.001;md.offset=0
 if bev:
  md=o.modifiers.new('Soft hem','BEVEL');md.width=bev*.001;md.segments=2;md.limit_method='ANGLE'
 return o
def stitches(n,g,m,fn,count,r=.62):
 # Disconnected stitch segments combined into one weighted object
 vs=[];fs=[]
 for j in range(count):
  p,q=[V(fn((j+t)/count)) for t in (.12,.77)]
  d=(q-p).normalized();u=d.orthogonal().normalized();v=d.cross(u);k=len(vs)
  vs.extend([a+r*(u*cos(h)+v*sin(h)) for a in [p,q] for h in angles(5)])
  for i in range(5):
   a=k+i;c=k+(i+1)%5;fs.append((a,c,c+5,a+5))
 me=b.data.meshes.new(n);me.from_pydata([p*.001 for p in vs],[],fs);me.materials.append(m);me.update();o=b.data.objects.new(n,me);g.objects.link(o)
def snap(n,g,p,d,rad):
 d=V(d).normalized();p=V(p)
 lathe(n,g,bronze,p,d,[(rad*.8,-2),(rad,0),(rad,1.5),(rad*.93,2)],False,24)
 lathe(n+' | cap',g,gold,p,d,[(rad*.89,1),(rad*.88,2.6),(rad*.65,3.7),(rad*.35,3.9)],False,24)
def bound(t):return min(1,max(0,t))
def ease(t):
 t=bound(t);return t*t*(3-2*t)

# Millimetre pattern sections: width, depth, centre, front opening
rows=[(1162,179,139,-65,48),(1173,181,141,-65,49),(1186,174,138,-65,48),(1200,176,141,-65,46),(1233,168,135,-65,42),(1260,174,138,-65,41),(1305,184,141,-65,42),(1355,190,144,-61,39),(1400,196,141,-57,43),(1452,203,131,-53,57),(1486,204,115,-50,74),(1508,183,90,-48,78),(1522,131,63,-49,76)]
from functools import lru_cache
@lru_cache(None)
def dims(z):return profile(rows,z)
def fabric(a,z,h=0):
 w,d,c,gap=dims(z)
 t=sin(a);k=cos(a)
 wrinkle=(2.55*sin((z-1175)/9+2*t)+1.55*sin((z-1200)/6-5*t))*exp(-((z-1225)/61)**2)*(.32+abs(t))
 tuck=2.8*sin(11*a+.007*z)*exp(-((z-1440)/65)**2)+1.75*sin(15*a+z*.011)*exp(-((z-1310)/98)**2)
 return V(((w+h+wrinkle)*t,c-(d+h+wrinkle+tuck)*k,z))
def fold(p,z,t,h):
 f=ease((z-1395)/68)*ease((90-t)/53)
 s=1 if p.x>0 else -1
 if f:
  p.x=p.x*(1-f)+s*(51+t*.9)*f
  p.y=p.y*(1-f)+(-180+.85*t-h+max(0,z-1450)*.54)*f
 return p
def jacket(u,z,h=0):
 w,d,c,gap=dims(z);a=math.asin(gap/w)
 p=fabric(a+(2*pi-2*a)*u,z,h)
 if p.y<-56:
  t=min(u,1-u)*(2*pi-2*a)*w*cos(a)
  fold(p,z,t,h)
  p.z-=43*bound((z-1455)/67)*ease((105-t)/75)
 return p
def front(x,z,h=0):
 w=dims(z)[0]
 return fabric(math.asin(max(-.999,min(.999,x/w))),z,h)
zs=seq(1162,1522,61)
panel('Cutaway shell',coat,yellow,jacket,seq(0,1,97),zs,6,1.8)
def inner(a,z):
 w,d,c,_=dims(z);t=ease((z-1430)/85)
 return V(((w-18-82*t)*sin(a),c-(d-12-48*t-18*ease((abs(sin(a))-.17)/.24)*exp(-((z-1440)/48)**2)+max(0,1162-z)*.045)*cos(a),z-20*t*max(0,cos(a))**5))
panel('Pique shirt',coat,shirt,inner,seq(-pi,pi,73),seq(1090,1514,50),2,0)
for a in [-.046,.046]:
 pipe('Shirt fly',coat,ivory,[inner(a,z)+V((0,-1.2,0)) for z in seq(1142,1452,32)],1.1)
for z in [1174,1227,1280,1386]:
 snap('Shirt stud',coat,inner(0,z)+V((0,-1,0)),(0,-1,0),4)
for s in [-1,1]:
 def placket(t,z,h=6):
  p=front(s*(dims(z)[3]+t),z,h)
  return fold(p,z,t,h)
 panel('Front facing',coat,pale,placket,seq(0,21,6),seq(1162,1471,58),3,1)
 for x,m,w in [(0,ochre,2.2),(21,line,1.05)]:
  pipe('Edge welt',coat,m,[placket(x,z,7) for z in seq(1162,1471,58)],w)
 stitches('Facing stitch',coat,light,lambda t:placket(17,1166+300*t,8),39)
 for z in [1176,1240,1394,1442]:
  snap('Jacket snap',coat,placket(9,z,8),(s*.24,-1,.04),6.4)
 panel('Side gusset',coat,ochre,lambda u,z:fabric(s*u,z,3.5),seq(1.31,1.94,14),seq(1181,1395,35),2)
 for a in [1.31,1.94,2.56]:
  pipe('Princess seam',coat,line,[fabric(s*a,z,4.6) for z in seq(1182,1447,38)],1.15)
  pipe('Rolled seam',coat,pale,[fabric(s*(a+.02),z,4.6) for z in seq(1182,1447,38)],1.45)
panel('Bottom band',coat,ochre,lambda u,z:jacket(u,z,4),seq(.02,.98,85),seq(1162,1183,6),2.5)
for z in [1163,1183]:
 pipe('Waist cord',coat,pale,[jacket(u,z,5.6) for u in seq(.02,.98,90)],1.8)
stitches('Waist seam',coat,light,lambda u:jacket(.022+.956*u,1179,6),114)
# Double-faced, flared stand collar. Cutaway points blend onto front facings.
def stand(u,t,h=0):
 a=.454+.104*t+u*(2*pi-2*(.454+.104*t))
 top=1570+13*sin(a)**2-15*max(0,cos(a))**6
 low=1456-9*max(0,cos(a))**6
 return V(((115+36*t+5*t*t+h)*sin(a),-52-(114+19*t+h)*cos(a)-35*max(0,cos(a))**4*(1-t),low+(top-low)*t))
for h,m,n in [(0,yellow,'Collar outer'),(-6,ivory,'Collar lining')]:
 panel(n,collar,m,lambda u,t:stand(u,t,h),seq(0,1,81),seq(0,1,13),6,1)
pipe('Collar binding',collar,pale,[stand(u,1,-3) for u in seq(0,1,108)],5.3,False,12)
stitches('Felled top seam',collar,light,lambda u:stand(u,.925,3.4),88,.8)
for u,s in [(0,1),(1,-1)]:
 pipe('Lapel fold',collar,pale,[stand(u,t,-3) for t in seq(0,1,21)],5)
 snap('Collar fastener',collar,stand(u+s*.014,.78,4),(s*.57,-.84,-.1),7.6)
# Neck insert
for mat1,z0,z1 in [(navy,1488,1522),(ivory,1499,1503)]:
 def rib(a,z):
  t=(1522-z)/31;w=54+36*t+int(mat1==ivory)*2
  return V((w*sin(a),-52-(w+4)*cos(a),z-(17+16*t)*max(0,cos(a))**5))
 panel('Crew knit',collar,mat1,rib,seq(-pi,pi,65),seq(z0,z1,7),3)

# Facing under the collar around the shoulder seam
def facing(a,t):
 return V(((68+64*t)*sin(a),-52-(64+54*t)*cos(a),1505-7*t-30*max(0,cos(a))**6))


# Sleeve cap, eased gathers, cuff and badge
armrows=[(133,45,51,1454),(158,68,72,1455),(185,83,86,1450),(211,91,94,1444),(238,89,92,1440),(267,85,88,1439),(302,81,83,1438),(322,84,85,1436),(332,80,81,1436),(361,80,81,1435)]
@lru_cache(None)
def armdim(x):return profile(armrows,x)
armtone=material('Arm skin',(1,.692,.526),.62)
for s in [-1,1]:
 def arm(a,x,h=0):
  d,w,z=armdim(x)
  gather=(2.1*cos(8*a+x*.014)+1.9*sin(5*a-x*.016))*exp(-((x-260)/90)**2)+2.6*sin(x*.19+sin(a)*3)*exp(-((x-309)/22)**2)
  return V((s*x,-42-(d+gather+h)*cos(a),z+(w+gather+h)*sin(a)))
 panel('Balloon sleeve',sleeve,yellow,arm,seq(-pi/2,3*pi/2,57),seq(133,341,45),4,1)
 for x,m,rad in [(227,line,1.3),(230,pale,2.1),(328,ochre,2.4),(333,ivory,3.1),(358,ivory,3.1)]:
  pipe('Sleeve piping',sleeve,m,[arm(a,x,2.5) for a in angles(64)],rad,True)
 panel('Turned cuff',sleeve,ivory,lambda a,x:arm(a,x,3),seq(-pi/2,3*pi/2,65),seq(332,360,8),6,1.8)
 stitches('Cuff stitch',sleeve,ochre,lambda u:arm(2*pi*u,353,6.2),59,.64)
 # Cuff return and skin hidden within the roll
 shell('Cuff return',sleeve,shirt,[[arm(a,x,h) for a in angles(56)] for x,h in [(353,1),(361,2),(362,-3),(357,-13),(349,-18),(336,-15),(333,-2)]],True)
 skinrows=[(290,50,-36,1442),(342,47,-36,1442),(377,44,-35,1444),(397,40,-32,1445),(409,38,-31,1445),(422,38,-30,1444),(441,40,-31,1442),(462,41,-32,1441),(486,39,-35,1440),(520,34,-40,1438),(550,30,-44,1436),(575,28,-46,1434),(587,22,-46,1434)]
 def skinring(x):
  radius,y,z=profile(skinrows,x)
  return [(s*x,y-radius*cos(a),z+radius*1.073*sin(a)) for a in angles(36)]
 shell('Upper arm',sleeve,armtone,[skinring(x) for x in seq(290,587,51)])
 def badge(u,v,h=5):
  return arm(.65+s*u/90,277-v,h)
 def disk(rad,m,h):
  shell('Flight patch',sleeve,m,[[badge(rad*t*cos(a),rad*t*sin(a),h+dh) for a in angles(48)] for t,dh in [(.02,-2),(.78,-2),(1,-1),(1,0),(.93,.45),(.65,.6),(.3,.6),(.02,.6)]])
 disk(36,navy,4);disk(31,ochre,5);disk(28,navy,6)
 for i in [-1,1]:
  for k in range(3):
   pipe('Embroidered wing',sleeve,light,[badge(5*i,k*5-6,8),badge((13-2*k)*i,k*5-6,8),badge((21-2*k)*i,k*5+1,8)],1.75)
 pipe('Patch hub',sleeve,gold,[badge(6*cos(a),6*sin(a),9) for a in angles(24)],1.8,True)

# Curved padded straps and edge dressing
def belt(n,g,guide,width,m,thick=10,grain=True,step=58):
 # Each guide returns centre and outward normal
 def coord(u,t,h):
  p,normal=guide(t)
  d=(guide(min(t+.002,1))[0]-guide(max(0,t-.002))[0]).normalized()
  w=normal.cross(d).normalized();nn=d.cross(w).normalized()
  return p+u*w+nn*h
 w=width/2;d=thick/2
 prof=[(-w+2,-d),(w-2,-d),(w,-d+2),(w,d-2),(w-2,d),(0,d+1),(-w+2,d),(-w,d-2),(-w,-d+2)]
 shell(n,g,m,[[coord(u,t,h) for u,h in prof] for t in seq(0,1,step)])
 for i in [-1,1]:
  pipe(n+' | edge',g,edge,[coord(i*(w-1),t,d-.8) for t in seq(0,1,step)],1.15,False,6)
  if grain:stitches(n+' | stitch',g,mat('Ochre seam'),lambda t:coord(i*(w-4),t,d+.48),step,.48)
 return coord
def buckle(n,g,fn,t,hw,half,material):
 # Generate a rounded frame on the tangent plane
 p=fn(0,t,7);x=(fn(1,t,7)-p).normalized();y=(fn(0,t+.001,7)-p).normalized()
 norm=(fn(0,t,8)-p).normalized()
 def point(u,v,h):return p+x*u+y*v+norm*h
 loop=[]
 for j in range(4):
  a0=j*pi/2
  for a in seq(a0,a0+pi/2,7):
   loop.append(point((hw-5)*(1 if j in [0,3] else -1)+5*cos(a),(half-5)*(1 if j<2 else -1)+5*sin(a),2))
 pipe(n,g,material,loop,3.6,True,12)
 pipe(n+' | crossbar',g,bronze,[point(i*hw,0,2) for i in [-1,1]],3.5,False,12)
 pipe(n+' | tongue',g,material,[point(0,0,5),point(0,half,5)],2.3,False,10)
for s in [-1,1]:
 points=[(138,181,1382),(151,100,1479),(162,25,1518),(173,-33,1539),(171,-96,1517),(158,-138,1472),(148,-165,1418),(142,-177,1361),(146,-174,1318),(169,-137,1282),(190,-78,1242),(177,-4,1207),(144,64,1171),(114,107,1150)]
 normals=[(0,1,0),(0,.8,.55),(0,.5,.9),(0,0,1),(.08,-.6,.8),(.32,-.84,.52),(.48,-1,.19),(.52,-1,0),(.67,-.9,0),(.85,-.65,0),(1,-.05,0),(.85,.54,0),(.57,.94,0),(.3,1,0)]
 def path(t):
  p=curve(points,t);p.x*=s;v=curve(normals,t);v.x*=s;return p,v.normalized()
 # Soft broad load-bearing pad sits between the webbing and shoulder.
 def pad(t):
  p,n=path(.043+.346*t);return p-n*12,n
 belt('Shoulder cushion',strap,pad,46,navy,17,False,28)
 rail=belt('Padded shoulder strap',strap,path,40,hide,12,True,91)
 buckle('Pack adjuster',strap,rail,.102,22,12,bronze)
 buckle('Shoulder adjuster',strap,rail,.465,23,18,gold)
 for t in [.348,.595]:
  shell('Leather keeper',strap,edge,[[rail(i,t+v,h) for i,h in [(-22,-4),(22,-4),(22,8),(19,11),(-19,11),(-22,8)]] for v in [-.009,.009]])
  snap('Retention pin',strap,rail(0,t,11),rail(0,t,12)-rail(0,t,11),4.6)
 for t in [.063,.16]:
  snap('Pack anchor',strap,rail(0,t,7),rail(0,t,8)-rail(0,t,7),5)
 for k in [-1,1]:
  stitches('Load stitch',strap,light,lambda t:rail(k*14*(2*t-1),.367+t*.058,7.4),9,.52)
 # Small side entry pocket with a standing bound lip
 def pocket(x,t):
  return front(s*(96+39*x+8*t),1207+x*69+t*8,9+2*sin(pi*x))
 panel('Slant pocket',coat,ochre,pocket,seq(0,1,17),[-1,0,1],4,1.6)
 pipe('Pocket opening',coat,edge,[pocket(x,0)+V((s*2,-2,0)) for x in seq(.06,.94,20)],2.8)
 for x in [.04,.96]:snap('Pocket rivet',coat,pocket(x,0)+V((s*2,-2,0)),(s*.55,-1,0),4.3)
# Recessed placket stop
def cross(t):
 x=-140+280*t;z=1388-75*t+4*sin(pi*t)
 return V((x,-219+27*(x/146)**2,z)),V((x*.0033,-1,.04))
bridge=belt('Sternum belt',strap,cross,29,hide,10,True,44)
buckle('Chest slide',clasp,bridge,.805,18,14,gold)
for t in [.03,.97]:
 snap('Harness pivot',strap,bridge(0,t,6),bridge(0,t,7)-bridge(0,t,6),7)
c=bridge(0,.48,6);d=V((0,-1,0))
def boss(n,m,prof):
 lathe(n,clasp,m,c,d,prof,False,56)
boss('Bayonet housing',black,[(28,-9),(32,-6),(33,0),(32,6),(29,8)])
boss('Bayonet rim',gold,[(29,7),(30,9),(29,12),(26,14),(24,14)])
boss('Enamel inset',navy,[(24,12),(24,14),(22,15)])
boss('Hub',teal,[(13,15),(13,16),(11,17)])
for s in [-1,1]:
 for j in range(2):
  pipe('Wing motif',clasp,rim,[c+V((s*x,-18,z+j*6)) for x,z in [(0,-9),(9,-3),(18-j*4,5)]],1.85,False,10)
for j in range(4):
 a=pi/2*j
 bead('Rim pin',clasp,bronze,c+V((26.6*cos(a),-14,26.6*sin(a))),d,1.5,.66)

# Consistent bind weights across panels, trim and hardware.
def torso(x,y,z):
 f=ease((z-1100)/184);h=ease((z-1200)/185)
 return {'Spine02':1-f,'Spine01':f*(1-h),'Spine':f*h}
for g in [coat,collar,sleeve,strap,clasp]:
 for ob in g.objects:
  coords=xyz(ob);fixed=g==clasp or ob.name.startswith(('Shoulder adjuster','Pack adjuster'))
  mid=coords.mean(0)
  groups={}
  for i,pt in enumerate(coords):
   x,y,z=map(float,mid if fixed else pt)
   side='Left' if x>0 else 'Right'
   weights=torso(x,y,z)
   if g==sleeve:
    u=ease((abs(x)-127)/95);f=.82*ease((abs(x)-112)/62)
    weights={'Spine':(1-u)*(1-f),side+'Shoulder':(1-u)*f,side+'Arm':u}
    if ob.name.startswith('Upper arm'):
     f=ease((abs(x)-353)/110)
     weights={side+'Arm':1-f,side+'ForeArm':f}
   if g in [coat,strap]:
    f=.63*ease((abs(x)-98)/90)*ease((z-1370)/122)
    weights={n:w*(1-f) for n,w in weights.items()};weights[side+'Shoulder']=f
   for n,w in weights.items():
    if w<1e-6:continue
    if n not in groups:groups[n]=ob.vertex_groups.new(name=n)
    groups[n].add([i],w,'REPLACE')
  md=ob.modifiers.new('Follow rig','ARMATURE');md.object=r;md.use_deform_preserve_volume=ob.name.startswith("Upper arm");ob.parent=r;ob.matrix_parent_inverse=r.matrix_world.inverted()
S.render.use_persistent_data=True
def frame(a,center=(0,0,.96),size=2.15):
 cam.location=V(center)+V((math.sin(a)*4,-math.cos(a)*4,.27));cam.rotation_euler=(V(center)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=size
def action(k,t):
 a=b.data.actions[k];r.animation_data_create();r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];S.frame_start=int(a.frame_range.x);S.frame_end=int(a.frame_range.y);S.frame_set(t)
def save(n):
 b.context.preferences.filepaths.save_version=0;S.render.filepath='//Preview/'
 B.wm.save_as_mainfile(filepath=root+'/'+n+'.blend',relative_remap=True)
def shot(n):
 S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':
  sp=area.spaces.active;sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=4


# Save independent motion and pose scenes
S.render.resolution_x=900;S.render.resolution_y=1080;S.cycles.samples=9
frame(0,size=2.38)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.overlay.show_overlays=True
b.context.view_layer.objects.active=r;r.select_set(True);B.object.mode_set(mode='POSE')
save('Pose14')
B.object.mode_set(mode='OBJECT')
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.overlay.show_overlays=False
frame(-.32,(0,-.08,1.354),1.144);action('Idle',1);save('Mechanic14')
shot('Portrait')
S.cycles.samples=10
frame(.39,(0,-.10,1.317),.72);shot('Macro')
S.render.resolution_x=720;S.render.resolution_y=864;S.cycles.samples=5
frame(-.4,(0,-.09,1.44),1.14);shot('Chest')
frame(.27);shot('Idle')
frame(.35,(0,-.15,1.50),1.18);action('KomaWake',171);shot('Wake')
frame(1.02,(0,-.07,1.34),1.36);action('Run',10);shot('RunDetail')
frame(1.85,(0,0,1.36),.91);shot('BackDetail')
frame(.23,(0,-.08,1.385),1.14);action('JumpLoop',5);shot('Jump')
frame(-.3,(0,-.05,1.4),1.1);action('KomaWake',60);shot('Reach')
frame(-1.15,(0,-.04,1.38),1.2);action('Run',8);shot('Side')
frame(0,(0,-.06,1.365),1.21);r.data.pose_position='REST';shot('Fit')

