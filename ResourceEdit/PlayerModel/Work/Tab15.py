import bpy as b,bmesh,numpy as np,os,math
from mathutils import Vector as V, Matrix
from math import sin,cos,pi,sqrt,exp
B=b.ops
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R15');os.makedirs(root,exist_ok=True)
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningBody/R14/Pose14.blend'))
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
def mat(n):return b.data.materials[n]
gold=mat('Satin champagne');rim=mat('Polished bevel');bronze=mat('Oxidised brass');black=mat('Graphite');light=mat('Flax stitches')
def weave(name,c,rough=.64,k=.10):
 m=material(name,c,rough);nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-830,-200)
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-580,-200);noise.inputs['Scale'].default_value=790;noise.inputs['Detail'].default_value=1.5
 bump=nt.nodes.new('ShaderNodeBump');bump.location=(-270,-200);bump.inputs['Strength'].default_value=k;bump.inputs['Distance'].default_value=.00038
 nt.links.new(tex.outputs['Object'],noise.inputs['Vector']);nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal'])
 return m
def trim(obj,test):
 bm=bmesh.new();bm.from_mesh(obj.data)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if test(*v.co)],context='VERTS')
 bm.to_mesh(obj.data);bm.free();obj.data.update()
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

glove=group('15 | Fingerless gloves');cuff=group('16 | Wrist guards');waist=group('17 | Utility belt');kit=group('18 | Hip tools');pack=group('19 | Satchel');pocket=group('20 | Pack fittings')
yellow=mat('Flight canvas | honey');ochre=mat('Shoulder twill');pale=mat('Folded canvas');ivory=mat('Cream cotton');navy=mat('Storm binding');hide=mat('Harness leather');edge=mat('Leather edge');teal=mat('Enamel | lagoon');skin=mat('Arm skin')
indigo=weave('Deep ocean twill',(.022,.034,.059),.58)
pad=weave('Padded nappa',(.047,.041,.041),.46,.14)
steel=material('Gunmetal',(.067,.082,.102),.33,.6)
blue=material('Cobalt enamel',(.025,.158,.352),.25,.22)
aqua=material('Energy glass',(.049,.398,.67),.19,.32)
silk=mat('Shirt | pearl')
for name in ['Gloves and fingers','Rucksack']:b.data.objects.remove(b.data.objects[name],do_unlink=True)
trim(b.data.objects['Legs and boots'],lambda x,y,z:z>.98)
shorts=b.data.objects['Shorts and tool belt'];shorts.name='Shorts'
trim(shorts,lambda x,y,z:z>1.053)
def bind(o,fn):
 gs={}
 for j,p in enumerate(xyz(o)):
  for k,w in fn(j,p).items():
   if w<1e-6:continue
   if k not in gs:gs[k]=o.vertex_groups.new(name=k)
   gs[k].add([j],float(w),'REPLACE')
 mod=o.modifiers.new('R14 motion','ARMATURE');mod.object=r
 o.parent=r;o.matrix_parent_inverse=r.matrix_world.inverted()
def fixed(o,key):bind(o,lambda j,p:{key:1})
def sp(x,k):return math.copysign(abs(x)**k,x)
def rect(w,h,r,n=6):
 for i in range(4):
  for a in seq(i*pi/2,(i+1)*pi/2,n):
   yield (w-r)*(1 if i in (0,3) else -1)+r*cos(a),(h-r)*(1 if i<2 else -1)+r*sin(a)
def box(name,g,m,c,ex,ey,sz,rad,bevel=2):
 x=V(ex).normalized();y=V(ey).normalized();d=x.cross(y).normalized();w,h,t=sz
 return shell(name,g,m,[[V(c)+x*u+y*v+d*z for u,v in rect(w-q,h-q,max(.25,rad-q))] for z,q in [(-t,bevel),(-t+bevel*.8,.25),(-t+bevel,0),(t-bevel,0),(t-bevel*.8,.25),(t,bevel)]])
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def cord(n,g,m,p,ex,ey,w,h,rad,d):
 return pipe(n,g,m,[V(p)+V(ex)*u+V(ey)*v for u,v in rect(w,h,rad)],d,True,8)
def dial(n,g,c,axis,rad,gem):
 lathe(n,g,bronze,c,axis,[(rad*.95,-3),(rad,0),(rad,3),(rad*.93,4)],False,36)
 lathe(n,g,gold,c,axis,[(rad*.94,3),(rad*.91,5),(rad*.8,6)],False,36)
 lathe(n,g,gem,c,axis,[(rad*.79,5),(rad*.74,6.5),(rad*.61,7.3),(rad*.3,8)],False,36)
def pair(n1,n2,t):return {n1:1-t,n2:t}

# Separate each digit at the knuckle, including flexion transition on the proximal phalanx
for s,side in [(1,'Left'),(-1,'Right')]:
 arm=side+'ForeArm';hand=side+'Hand'
 def hp(x,y,z):return V((s*x,y,z))
 def general(j,v):
  return pair(arm,hand,ease((abs(v[0])-609)/55))
 def palm(x,a,h=0):
  w,d,y,z=profile([(603,36,35,-45,1434),(635,40,34,-45,1434),(666,50,33,-46,1434),(700,60,30,-46,1434),(729,64,28,-41,1436),(749,64,25,-39,1436),(760,58,20,-40,1435),(766,49,15,-42,1435)],x)
  return hp(x-11*ease((x-730)/36)*max(0,sin(a))**2,y+(w+h)*sp(sin(a),.82),z+(d+h)*sp(cos(a),.83))
 shell('Glove body',glove,black,[[palm(x,a) for a in angles(36)] for x in seq(603,766,30)])
 for a in [-1.16,1.16,2.18,-2.18]:
  pipe('Gusset',glove,pad,[palm(x,a,.6) for x in seq(640,750,16)],1.15,False,6)
 for i in [-1,1]:
  stitches('Hand seam',glove,bronze,lambda t:palm(649+97*t,i*.96,1),14,.49)
 def back(u,t):
  return palm(659+69*t+6*cos(pi*u),u*(.53+.14*t),2)
 panel('Back protector',glove,pad,back,seq(-1,1,17),seq(0,1,12),4,1.3)
 for i in [-1,1]:pipe('Patch piping',glove,edge,[back(i,t)+Z*2 for t in seq(0,1,14)],1)
 c=hp(696,-46,1469)
 cord('Inlaid edging',glove,gold,c,X,Y,20,16,7,1.8)
 for i in [-1,1]:
  pipe('Wing stud',glove,light,[c+hp(6,0,1),c+hp(-2,8*i,1),c+hp(-6,11*i,1)],1.65)
 for k in range(4):
  a=(k-1.5)*.49
  bead('Knuckle',glove,pad,palm(744,a,0),(0,sin(a),cos(a)),9,3.8)
 for tag,base in [('Thumb',19.7),('Index',15.9),('Middle',16.1),('Ring',15.5),('Pinky',13.65)]:
  bones=[hand+tag+str(i) for i in range(1,4)]
  guides=[r.matrix_world@r.pose.bones[k].head*1000 for k in bones]+[r.matrix_world@r.pose.bones[bones[-1]].tail*1000]
  th=tag=='Thumb'
  a0=guides[0];axis=(guides[-1]-a0).normalized();width=Z.cross(axis).normalized();up=axis.cross(width)
  L=(guides[1]-a0).length;M=(guides[2]-a0).length;end=(guides[3]-a0).length
  def ring(t,radius):
   return [a0+axis*t+radius*(width*sp(cos(a),.94)+up*sp(sin(a),.96)) for a in angles(18)]
  def digit(name,material,rows):
   o=shell(name,glove,material,[ring(t,base*w) for t,w in rows])
   def weights(j,p):
    t=rows[j//18][0]
    if t<L*.46:return pair(hand,bones[0],ease((t+base*.85)/(base*1.65)))
    if t<(L+M)*.5:return pair(bones[0],bones[1],ease((t-L+base*.82)/(base*1.64)))
    return pair(bones[1],bones[2],ease((t-M+base*.67)/(base*1.34)))
   bind(o,weights);o.modifiers[-1].use_deform_preserve_volume=True
  tip=23 if th else 18
  digit(tag+' | half finger',navy,[(-26,.84),(-15,1.12),(-6,1.16),(2,1.09),(tip-6,1.04),(tip,1.06),(tip+1,.88)])
  digit(tag+' | binding',pad,[(tip-5,1.04),(tip-4,1.1),(tip-.6,1.1),(tip+1.3,1.05),(tip+1.4,.94)])
  digit(tag+' | skin',skin,[(6,.86),(14,.945),(L-10,.94),(L-5,.947),(L-2,.946),(L,.94),(L+2,.929),(L+5,.9),((L+M)/2,.873),(M-5,.862),(M-2,.864),(M,.865),(M+2,.858),(M+5,.843),(end-13,.814),(end-8,.776),(end-4,.624),(end-1,.37),(end,.13)])
 # Raised palm grip and double topstitch following the palm curvature
 for i in [-1,1]:
  def grip(u,t):
   return palm(661+67*t+5*cos(pi*u),pi+i*(.42+.31*u+.09*cos(t*pi)),1.2)
  panel('Suede palm',glove,pad,grip,seq(-1,1,9),seq(0,1,12),2.3,.6)
  stitches('Palm piping',glove,edge,lambda t:grip(.81,t)-Z*1.2,11,.48)
  stitches('Patch seam',glove,mat('Ochre seam'),lambda t:back(.83*i,t)+Z*2.5,11,.44)
 for ob in glove.objects:
  if not ob.parent:bind(ob,general)
 # Flexible cuff and articulated wrist ring
 def wr(x,rad,a):return hp(x,-45+rad*sin(a),1434+rad*cos(a))
 def band(n,m,prof):
  shell(n,cuff,m,[[wr(x,w,a) for a in angles(52)] for x,w in prof],True)
 band('Gauntlet',hide,[(517,33),(517,43),(522,47),(548,46),(558,43),(563,42),(599,42),(609,47),(625,46),(631,42),(631,30)])
 for x in [524,544,616]:
  band('Welt',pad,[(x-2,44),(x-2,46),(x,47.3),(x+2,46),(x+2,44)])
 stitches('Cuff saddle stitch',cuff,ochre,lambda t:wr(535,46.8,t*2*pi),37,.68)
 band('Band',gold,[(552,40),(552,48),(555,50),(600,50),(604,48),(604,40)])
 band('Inset leather',edge,[(557,48),(558,50.6),(560,51),(596,51),(598,50),(598,48)])
 for a in [0,pi/2,pi,3*pi/2]:
  axis=V((0,sin(a),cos(a)))
  if a==0:
   dial('Wrist compass',cuff,wr(578,51,a),axis,24,teal)
   c=wr(578,59,a)
   for tick in range(12):
    t=tick*pi/6
    pipe('Index mark',cuff,rim,[c+hp(cos(t)*h,sin(t)*h,-.9) for h in [14,16]],.72,False,6)
   for i in [-1,1]:pipe('Chevron',cuff,rim,[c+hp(7,0,.1),c+hp(-4,10*i,.1)],1.6)
  else:
   box('Brass tile',cuff,gold,wr(578,51,a),X,(0,cos(a),-sin(a)),(14,16,2.7),4,1.5)
   snap('Cuff rivet',cuff,wr(578,53,a),axis,5)
 for ob in cuff.objects:
  if not ob.parent:fixed(ob,arm)

# Replace the belt zone while retaining the hanging rear straps below it.
trim(shorts,lambda x,y,z:(x>.105 and y<-.104 and z>.874) or (x>.17 and y<-.032 and z>.931) or (x<-.166 and y<-.094 and z>.944))
bm=bmesh.new();bm.from_mesh(shorts.data);free=set(bm.verts);scraps=[]
while free:
 ch=[free.pop()]
 for v in ch:
  for e in v.link_edges:
   q=e.other_vert(v)
   if q in free:ch.append(q);free.remove(q)
 if len(ch)<1100:scraps.extend(ch)
bmesh.ops.delete(bm,geom=scraps,context='VERTS')
# Roll the trouser opening in under the new outer hip panels.
for v in bm.verts:
 x,y,z=v.co
 if y<.004 and z>.80:
  t=ease((z-.80)/.11)*ease((abs(x)-.079)/.072)
  v.co.x=x*(1-.16*t);v.co.y=y*(1-.29*t)
for v in bm.verts:
 x,y,z=v.co
 if x>.11 and y<-.08 and .673<z<.88:
  t=ease((z-.673)/.04)*ease((x-.11)/.054)*ease((-y-.08)/.07)
  v.co.y+=.038*t
# Retire the old painted hardware in the cloth beneath the keeper.
shorts.data.materials.append(navy)
for f in bm.faces:
 x,y,z=f.calc_center_median()
 if x>.095 and y<-.058 and .65<z<.905:f.material_index=len(shorts.data.materials)-1
bm.to_mesh(shorts.data);bm.free()
def contour(a,z,h=0):
 t=bound((z-990)/150)
 return V(((198-12*t+h)*sp(sin(a),.77),-74-(128+1*t+h)*sp(cos(a),.81),z))
def tangent(a):return (contour(a+.002,1080)-contour(a-.002,1080)).normalized()
def loopband(n,m,prof):
 shell(n,waist,m,[[contour(a,z,h) for a in angles(96)] for z,h in prof],True)
loopband('Trouser yoke',navy,[(984,-35),(1010,-4),(1018,1),(1041,2),(1117,-4),(1117,-26)])
for s in [-1,1]:
 for a in [s*2.38,s*2.82]:
  u=tangent(a);d=u.cross(Z);p=contour(a,1032,2)
  box('Webbing loop',waist,pad,p,u,Z,(18,36,6),6)
  snap('Ring pin',waist,p+d*6-Z*18,d,6)

loopband('Lined belt',hide,[(1037,-14),(1036,4),(1039,10),(1045,11),(1080,12),(1112,11),(1120,9),(1122,3),(1120,-18)])
for z in [1044,1115]:
 pipe('Saddle welt',waist,edge,[contour(a,z,11) for a in angles(112)],2.4,True)
 stitches('Waxed linen',waist,mat('Ochre seam'),lambda t:contour(2*pi*t,z+(6 if z<1080 else -6),12),116,.68)

for a in [-2.72,-2.18,-1.56,-1.08,-.61,-.25,.34,.71,1.13,1.61,2.2,2.72]:
 u=tangent(a);normal=u.cross(Z);c=contour(a,1079,15)
 box('Belt keeper',waist,pad,c,u,Z,(13,44,7),6,2)
 for j in (-1,1):
  box('Ferrule',waist,gold,c+Z*35*j+normal*5,u,Z,(14,5,4),2.6,1.6)
 snap('Keeper stud',waist,c+normal*7,normal,4)
for a in [-.49,-.4,.204,.262]:
 center=contour(a,1080,13);norm=tangent(a).cross(Z)
 lathe('Eyelet',waist,bronze,center,norm,[(4.6,0),(5.6,1),(4.8,2.5),(3,2.6)],False,20)
 bead('Hole',waist,black,center+norm*2.4,norm,3,.5)
c=V((0,-227,1079))
box('Clasp backing',waist,pad,c+Y*5,X,Z,(51,33,6),11)
cord('Waist buckle',waist,gold,c,X,Z,48,35,11,6)
cord('Edge gleam',waist,rim,c-Y*5.5,X,Z,47,34,10,1.1)
box('Latch',waist,steel,c-Y*2,X,Z,(35,20,3),7)
for s in [-1,1]:
 box('Slide',waist,gold,c+X*31*s-Y*6,X,Z,(10,9,3),3,1)
dial('Relay insignia',waist,c-Y*7,-Y,19,teal)
for s in [-1,1]:
 pipe('Wing',waist,rim,[c-Y*15.5+V((i*s,0,z)) for i,z in [(0,-5),(6,-1),(10,4)]],1.55)
# Split flaps protect the base of each hip fixture
for s in [-1,1]:
 def flap(t,z,h=0):
  a=s*(.344+t*1.92)
  return contour(a,1033,15+h+14*ease((1020-z)/135))+Z*(z-1033-26*sin(t*pi))+X*s*max(0,(1020-z)*.095)
 panel('Hip guard',kit,indigo,flap,seq(0,1,25),seq(911 if s>0 else 917,1066,14),5,1.4)
 pipe('Guard binding',kit,edge,[flap(t,911 if s>0 else 917,2) for t in seq(0,1,33)],2.6)
 stitches('Guard thread',kit,mat('Ochre seam'),lambda t:flap(t,920 if s>0 else 926,3.4),45)
 for t in [.008,.992]:
  pipe('Guard binding',kit,edge,[flap(t,z,2) for z in seq(911 if s>0 else 917,1060,20)],2)
# Left hip blue relay canister
c=V((176,-180,1016));axis=V((.87,.49,-.12)).normalized();out=axis.cross(Z).normalized()
lathe('Charge cell',kit,blue,c,axis,[(42,-78),(48,-71),(49,-57),(49,56),(46,67),(40,71)],False,48)
for t in [-26,-17,16,25]:
 lathe('Cell grooves',kit,aqua,c+axis*t,axis,[(49,-1.8),(49.7,-.8),(49.7,1.1),(49,1.9)],False,44)
for s in [-1,1]:
 p=c+axis*s*58;d=axis*s
 lathe('Shock collar',kit,navy,p,d,[(48,-8),(53,-6),(54,4),(53,14),(46,18)],False,44)
 lathe('Rolled brass cap',kit,gold,p,d,[(52,6),(54,8),(54,13),(52,15)],False,44)
 dial('Cell window',kit,p+d*17,d,34,teal)
 box('Hanger',kit,hide,p+Z*44-out*15,axis,Z,(12,49,8),5)
 snap('Hanger pin',kit,p+Z*69+out*2,out,6)
ring=V((160,-248,922))
pipe('Carabiner',kit,gold,[ring+V((cos(a)*41,cos(a)*13,sin(a)*43)) for a in angles(48)],10,True,12)
pipe('Ring hanger',kit,hide,[c-Z*38,ring+Z*46],11)
box('Swivel',kit,steel,ring+Z*46,X,Z,(20,17,16),6)
snap('Clevis pin',kit,ring+Z*46-Y*17,-Y,8)
# Right hip tool wallet
c=V((-196,-154,1003));u=V((.71,-.705,0)).normalized();d=u.cross(Z)
box('Field wallet',kit,hide,c,u,Z,(78,68,31),17,7)
box('Wallet inset',kit,edge,c+d*29,u,Z,(70,62,8),12,3)
box('Gusseted pouch',kit,pad,c+d*35-Z*18,u,Z,(68,42,10),10)
box('Pocket flap',kit,ochre,c+d*43+Z*26,u,Z,(73,32,8),11,4)
cord('Bound flap',kit,pale,c+d*51+Z*26,u,Z,68,27,9,1.6)
for s in [-1,1]:
 v=c+s*u*40+d*53+Z*5
 box('Flap tab',kit,hide,v,u,Z,(10,40,4),6)
 snap('Wallet latch',kit,v+d*4-Z*25,d,6)
box('Nameplate',kit,gold,c+d*53+Z*28,u,Z,(20,8,2),3,1)
# Reinforcement beneath the cell hides the severed top of the original thigh loop.
def tab(t):
 return curve([(149,-132,964),(171,-154,884),(194,-162,807),(204,-158,694)],t),V((.13,-1,.06))
strip=belt('Thigh keeper',kit,tab,68,ivory,10,True,26)
buckle('Thigh adjuster',kit,strip,.804,36,23,gold)
box('Thigh tab base',kit,hide,(198,-141,737),X,Z,(38,47,16),8,5)
snap('Thigh rivet',kit,strip(0,.925,6),-Y,6)
for g in [waist,kit]:
 for o in g.objects:
  if o.name.startswith('Thigh'):
   fixed(o,'LeftUpLeg')
  elif o.name.startswith(('Guard','Hip guard')):
   bind(o,lambda j,p:pair('Hips',('Left' if p[0]>0 else 'Right')+'UpLeg',.76*ease((1034-p[2])/130)))
  else:
   fixed(o,'Hips')
   if g==kit:
    left=xyz(o)[:,0].mean()>0
    # Rotate the entire module about its upper hinge without shearing the brass.
    A='min(1.34,max(0.0,(lift-0.24)*1.36))'
    y=-.174 if left else -.154;z=1.076
    for key,i,expn in [('rotation_euler',0,f'-{A}'),('location',1,f'{y}*(1-cos({A}))-{z}*sin({A})'),('location',2,f'{z}*(1-cos({A}))+({y})*sin({A})')]:
     dr=o.driver_add(key,i).driver;v=dr.variables.new();v.name='lift';v.type='TRANSFORMS';t=v.targets[0];t.id=r;t.bone_target=('Left' if left else 'Right')+'UpLeg';t.transform_type='ROT_X';t.rotation_mode='XYZ';t.transform_space='LOCAL_SPACE'
     dr.expression=expn

# Backpack, rounded volume lofted from the padded back to the outer shell
def packform(n,g,m,c,profiles):
 return shell(n,g,m,[[V(c)+V((x,y,z)) for x,z in rect(w,h,rad,10)] for y,w,h,rad in profiles])
def border(n,g,m,c,w,h,rad,size):return cord(n,g,m,c,X,Z,w,h,rad,size)
C=V((0,0,1290))
packform('Lumbar pad',pack,hide,C,[(26,107,140,40),(46,132,181,52),(64,142,202,55),(111,142,198,51)])
packform('Main compartment',pack,indigo,C,[(58,131,190,42),(72,147,203,48),(107,157,210,59),(156,161,210,65),(205,154,203,64),(234,142,192,58),(248,127,178,50),(258,94,150,39),(262,48,90,22)])
for y,w,h,rad,m in [(88,154,209,58,navy),(149,162,211,64,edge),(164,162,211,64,hide),(180,161,210,65,edge)]:
 border('Zip welt',pack,m,C+Y*y,w,h,rad,3.4)
for s in [-1,1]:
 for i in range(31):
  z=-132+i*9
  box('Zip tooth',pack,bronze,C+X*161*s+Y*165+Z*z,Y,Z,(5,2,1.8),1.4,.65)
 p=C+X*162*s+Y*165+Z*133
 box('Slider',pack,gold,p,Y,Z,(12,13,5),5)
 cord('Zip pull',pack,gold,p+X*10*s-Z*20,Y,Z,7,19,5,2)
 box('Pull tab',pack,hide,p+X*11*s-Z*49,Y,Z,(9,22,4),5)
 snap('Pull pin',pack,p+X*15*s-Z*45,X*s,4)
# Carry handle, base patch and reinforced piping
def handle(t):
 p=curve([(-79,145,1488),(-62,145,1520),(-36,146,1531),(36,146,1531),(62,145,1520),(79,145,1488)],t)
 return p,Y
belt('Handle',pack,handle,22,hide,14,True,28)
box('Bottom boot',pack,pad,(0,175,1112),X,Z,(143,37,72),24,18)
border('Base welt',pack,edge,(0,245,1112),130,28,21,2.5)
P=V((0,0,1298))
packform('Front pocket',pocket,navy,P,[(201,121,143,33),(243,132,150,37),(270,131,150,40),(286,120,140,37),(292,106,132,31),(296,65,105,23)])
border('Pocket seam',pocket,pad,P+Y*282,124,142,40,4)
# White flap retains the original blue spiral device
def flapface(x,z,h=0):
 return V((x,307-7*(x/118)**2-55*ease((z-1422)/64)+h,z))
panel('Ivory foldover',pocket,ivory,lambda x,z:flapface(x,z),seq(-115,115,31),seq(1252,1475,44),8,3)
for s in [-1,1]:
 pipe('Rolled flap',pocket,silk,[flapface(115*s,z,0) for z in seq(1254,1474,34)],4.6)
 stitches('Flap seam',pocket,edge,lambda u:flapface(106*s,1265+u*202,4.5),27,.5)
pipe('Flap hem',pocket,silk,[flapface(x,1252) for x in seq(-114,114,41)],4.7)
stitches('Flap saddle stitch',pocket,edge,lambda t:flapface(-105+210*t,1261,4.45),28,.53)
for k in range(3):
 def vortex(u,t):
  a=2*pi*k/3+3.42*t-.6
  rad=9+47*t+u*(1+10*sin(pi*t)**.8)
  return flapface(rad*cos(a),1343+rad*sin(a),4.65)
 panel('Relay swirl',pocket,blue,vortex,[-1,0,1],seq(0,1,45),.8,0)
 def vane(u,t):
  a=2*pi*k/3+1.64*t+.56
  rad=59-10*t+u*(.5+5*t)
  return flapface(rad*cos(a),1343+rad*sin(a),4.69)
 panel('Rotor',pocket,blue,vane,[-1,0,1],seq(0,1,28),.8,0)
box('Maker plate',pocket,gold,flapface(0,1429,7),X,Z,(29,13,4),4)
box('Inset tag',pocket,steel,flapface(0,1429,11),X,Z,(20,7,3),2)
for s in [-1,1]:
 for j in range(2):pipe('Insignia',pocket,rim,[flapface(0,1425+j*5,16),flapface(10*s,1430+j*5,17)],1)
 for z in [1284,1440]:
  snap('Flap pin',pocket,flapface(s*91,z,4),Y,7)
 p=V((s*70,303,1234))
 box('Pocket fastener',pocket,edge,p,X,Z,(15,49,9),9,3)
 cord('Buckle',pocket,gold,p+Y*11,X,Z,18,18,5,3.5)
 box('Latch',pocket,gold,p+Y*12-Z*23,X,Z,(12,16,4),4)
 snap('Rivet',pocket,p+Y*10+Z*32,Y,5)
 # Side tool pods
 c=V((s*174,143,1265))
 box('Side pod',pack,pad,c,Y,Z,(83,142,50),37,22)
 box('Inset panel',pack,indigo,c+X*s*43,Y,Z,(68,115,12),26,10)
 cord('Edge binding',pack,edge,c+X*s*54,Y,Z,60,107,24,3)
 for z in [-80,73]:
  box('Pod wrap',pack,ochre,c+Z*z,Y,Z,(88,15,57),11,7)
  box('Strap',pack,pale,c+Z*z+X*s*56,Y,Z,(71,11,2),6,1.5)
  cord('Slider frame',pack,gold,c+Z*z+X*s*60,Y,Z,21,15,5,3.4)
  box('Tongue',pack,edge,c+Z*z+X*s*61,Y,Z,(4,12,2),2,1)
 dial('Side port',pack,c+X*s*56,X*s,39,steel)
 dial('Port glass',pack,c+X*s*64,X*s,26,teal)
 for a in angles(6):bead('Port screw',pack,rim,c+X*s*69+32*(Y*cos(a)+Z*sin(a)),X*s,2,1.2)
 for i in [-1,1]:
  pipe('Port wing',pack,rim,[c+X*s*72+Y*i*k+Z*z for k,z in [(0,-7),(7,-2),(14,7)]],1.9)
 # Shoulder anchor
 p=V((s*122,162,1410))
 box('Pack stay',pack,hide,p,Y,Z,(47,44,17),11,6)
 snap('Fastener',pack,p+X*s*18,X*s,8)
 # Lower end of R14 webbing tucked into the back pad
 def stay(t):return curve([(s*132,40,1188),(s*123,96,1149),(s*122,144,1136)],t),V((s*.78,-.22,-.6))
 belt('Lower anchor',pack,stay,43,hide,14,True,15)
 box('Anchor keeper',pack,pad,(s*120,105,1145),X,Z,(31,34,28),11,6)
 # Slim ivory insert on the side pockets
 for i in [-1,1]:
  box('Side seam',pack,ivory,c+X*s*54+Y*49*i-Z*4,Y,Z,(4,55,2),3,1)
for g in [pack,pocket]:
 for ob in g.objects:fixed(ob,'Spine')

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


S.cycles.samples=4;S.render.resolution_x=620;S.render.resolution_y=700
def view(n,a,c,h):
 frame(a,c,h);shot(n)
def focus(n,a,objs,h):
 b.context.view_layer.update();dp=b.context.evaluated_depsgraph_get()
 pts=np.concatenate([xyz(o.evaluated_get(dp)) for o in objs])
 c=V((pts.min(0)+pts.max(0))*.0005)
 print(n,tuple(c))
 view(n,a,c,h)
# Separate pose-editing and action playback versions.
S.render.resolution_x=840;S.render.resolution_y=950;S.cycles.samples=8
frame(0,size=2.38)
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.overlay.show_overlays=True
B.object.select_all(action='DESELECT');b.context.view_layer.objects.active=r;r.select_set(True);B.object.mode_set(mode='POSE')
save('Pose15')
B.object.mode_set(mode='OBJECT')
for area in b.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.overlay.show_overlays=False
frame(.29);action('Idle',1);save('Mechanic15')
shot('Idle')
view('Hip',.32,(0,-.09,1.015),.89)
focus('Glove',.94,[o for o in glove.objects if xyz(o)[:,0].mean()>0],.47)
view('Quarter',2.37,(0,.10,1.32),.88)
S.cycles.samples=6;S.render.resolution_x=660;S.render.resolution_y=746
view('Rear',3.15,(0,.10,1.30),.875)
view('Wallet',-.72,(0,-.09,1.015),.88)
view('Low',-2.5,(0,0,1.02),1.21)
view('FullBack',2.96,(0,.04,.96),2.14)
action('Run',10);view('Run',1.4,(0,0,1.20),1.55)
action('KomaWake',171);view('Back',2.07,(0,0,1.32),1.1)
view('Wake',.32,(0,-.22,1.403),1.09)
focus('Grip',-.29,[o for o in glove.objects if xyz(o)[:,0].mean()<0],.475)
focus('Palm',.39,[o for o in glove.objects if xyz(o)[:,0].mean()>0],.45)
action('JumpLoop',5);view('Jump',.12,(0,-.08,1),1.02)
view('Knee',1.15,(0,-.12,1.01),1.13)

action('Idle',1);view('Hip',.32,(0,-.09,1.015),.89)
focus('Glove',.94,[o for o in glove.objects if xyz(o)[:,0].mean()>0],.47)
action('JumpLoop',5);view('Jump',.12,(0,-.08,1),1.02)

