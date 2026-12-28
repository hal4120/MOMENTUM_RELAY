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
# Replace the belt zone while retaining the hanging rear straps below it.
trim(shorts,lambda x,y,z:(x>.105 and y<-.104 and z>.874) or (x>.17 and y<-.032 and z>.931) or (x<-.166 and y<-.094 and z>.944))
bm=bmesh.new();bm.from_mesh(shorts.data);free=set(bm.verts);p=xyz(shorts)
while free:
 ch=[free.pop()]
 for v in ch:
  for e in v.link_edges:
   w=e.other_vert(v)
   if w in free:ch.append(w);free.remove(w)
 q=p[[v.index for v in ch]]
 if len(ch)>60:print(len(ch),q.min(0).round(),q.max(0).round())

