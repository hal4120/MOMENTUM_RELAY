import bpy as b,bmesh,os,numpy as np
from mathutils import Vector as V
from math import sin,cos,pi,sqrt,exp
B=b.ops
root=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R12');os.makedirs(root,exist_ok=True)
B.wm.open_mainfile(filepath=os.path.abspath('ResourceEdit/PlayerModel/OpeningHead/R11/Mechanic11.blend'))
S=b.context.scene;cam=S.camera;ctrl=b.data.objects['Performance']
hair=b.data.collections['05 | Hair'];cap=b.data.collections['06 | Cap and goggles']
for g in (hair,cap):
 for o in list(g.objects):b.data.objects.remove(o,do_unlink=True)
cap.name='06 | Flight cap'
def group(name):
 g=b.data.collections.new(name);S.collection.children.link(g);return g
gear=group('07 | Optics and harness');tie=group('08 | Silk and ponytail')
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
def swatch(m):
 nt=m.node_tree;attr=nt.nodes.new('ShaderNodeVertexColor');attr.layer_name='Tone';attr.location=(-380,0);nt.links.new(attr.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
brown=material('Roasted chestnut',(.19,.091,.041),.53);swatch(brown)
cream=material('Ivory twill',(.94,.884,.785),.59)
amber=material('Marigold canvas',(1,.617,.146),.61)
edge=material('Honey piping',(1,.723,.283),.49)
seam=material('Ochre seam',(.52,.248,.043),.64)
thread=material('Flax stitches',(1,.839,.48),.6)
hide=material('Espresso leather',(.031,.018,.017),.42)
trim=material('Burnished welt',(.127,.052,.025),.42)
brass=material('Satin champagne',(.94,.591,.233),.245,.77)
bright=material('Polished bevel',(1,.804,.48),.16,.83)
shadow=material('Oxidised brass',(.24,.102,.035),.31,.69)
rubber=material('Graphite',(.009,.012,.019),.39)
def lock(n,points,width,depth,normal,tone=1,g=hair,m=brown,N=16,K=20):
 P=list(map(V,points));rings=[];colors=[]
 def bez(t):
  u=1-t;return u**3*P[0]+3*t*u*u*P[1]+3*t*t*u*P[2]+t**3*P[3]
 for i in range(K+1):
  t=i/K;p=bez(t);d=(bez(t+.001)-bez(t-.001)).normalized();v=V(normal).cross(d).normalized();out=d.cross(v)
  f=np.interp(t,[0,.22,.48,.7,.86,1],[.45,.91,1,.75,.44,.013])
  if m==cream:f=(.16+.9*sin(pi*t)**.92)*(1-.99*t**9)
  row=[]
  for a in angles(N):
   q=cos(a);h=sin(a)
   flute=.045*cos(10*q+1.8*t)*max(h,0)**2
   if m==cream:flute=.28*q*q+.12*sin(6*q+t)
   row.append(p+float(f)*(v*q*width+out*(h+flute)*depth))
   fade=(.51+.49*sin(t*pi*.82))*(.75+.25*h)*(1+.059*cos(10*q+1.8*t)+.09*cos(17*q-2*t)+.027*sin(38*q-2*t))
   if h>0:fade+=.22*exp(-((q+.46-.23*t)/.12)**2)*sin(pi*t)
   colors.append((.178*tone*fade,.088*tone*fade,.041*tone*fade,1))
  rings.append(row)
 o=shell(n,g,m,rings)
 if m==brown:
  attr=o.data.color_attributes.new(name='Tone',type='FLOAT_COLOR',domain='POINT');attr.data.foreach_set('color',np.asarray(colors,'f').ravel())
 return o
# Hair under the cap and layered tapered locks
base=material('Root shadow',(.084,.037,.016),.65)
shell('Crown',hair,base,[[(110*cos(t)*sin(a),-55-126*cos(t)*cos(a),1711+127*sin(t)+max(0,cos(a))**2*max(0,-sin(t))*135+max(0,cos(a))**2*39*cos(t)**3) for a in angles(64)] for t in np.linspace(-1.48,1.55,30)])
for j in range(17):
 a=1.06+j*(2*pi-2.12)/16
 def point(r,z,bend=0):return (r*sin(a+bend),-51-r*1.11*cos(a+bend),z)
 normal=(sin(a),-cos(a),0)
 lock('Nape', [point(86,1749),point(116,1680),point(120,1611),point(96+7*cos(j*4),1575+12*cos(j*2.6)+17*abs(sin(a)),.13*sin(j*3.7))],23,18,normal,.72+.09*sin(j))
 if j%2==0:
  lock('Wind curl',[point(99,1745),point(117,1692),point(144,1650),point(156+8*cos(j),1655+14*cos(3*j),.11)],26,17,normal,1)
for s in [-1,1]:
 def side(n,ps,w,h,k,normal=(.39,-1,0)):
  lock(n,[(s*x,y,z) for x,y,z in ps],w,h,(normal[0]*s,*normal[1:]),k)
 side('Temple',[(58,-115,1760),(88,-140,1730),(111,-159,1686),(78,-164,1646)],23,16,1.08)
 side('Ear fringe',[(64,-92,1758),(106,-126,1700),(124,-131,1662),(103,-138,1643)],20,14,.93)
 side('Flick',[(86,-91,1750),(106,-108,1690),(150,-94,1668),(178,-87,1694)],22,17,1.02,(.3,-1,.42))
 side('Flick short',[(92,-69,1755),(117,-78,1716),(136,-69,1705),(160,-73,1715)],17,14,.9)
 side('Under ear',[(93,-76,1708),(115,-62,1641),(130,-81,1633),(144,-88,1608)],20,18,.81)
lock('Fringe sweep',[(-16,-141,1794),(-24,-206,1738),(-10,-201,1697),(31,-193,1668)],37,21,(0,-1,0),1.02,N=28,K=28)
lock('Parting L',[(25,-147,1785),(38,-184,1749),(42,-190,1711),(18,-182,1691)],26,13,(0,-1,0),.94)
lock('Parting R',[(-39,-148,1784),(-52,-187,1740),(-67,-173,1721),(-82,-163,1691)],19,13,(0,-1,0),1)

# Shingled locks from the whorl around the natural curvature of the skull
for j in range(20):
 a=j*pi/10;front=max(0,cos(a))
 end=1.95-.63*front**3+.103*sin(j*2.3)
 rings=[];colors=[]
 for k in range(22):
  t=k/21;q=.08+t*(end-.08);u=a+.32*(1-t)**2+.077*sin(j*3.7)*t
  w=.208*(1-.992*t**8)
  row=[]
  for h in angles(14):
   l=u+w*cos(h)
   d=(3.6+5.2*sin(h))*(1-t**8)*sin(pi*t*.84)
   row.append(((112+d)*sin(q)*sin(l),-55-(135+d+12*front**4)*sin(q)*cos(l),1711+(132+d)*cos(q)))
   fade=(.77+.11*sin(8*cos(h)+t)+.1*sin(h)+.055*sin(j*2))*(.68+.32*sin(pi*t))
   colors.append((.186*fade,.088*fade,.039*fade,1))
  rings.append(row)
 o=shell('Crown sweep',hair,brown,rings)
 atr=o.data.color_attributes.new(name='Tone',type='FLOAT_COLOR',domain='POINT');atr.data.foreach_set('color',np.asarray(colors,'f').ravel())
bead('Whorl',hair,base,(0,-55,1842),(0,0,1),14,2.8)
for s in [-1,1]:
 lock('Temple taper',[(s*80,-117,1750),(s*110,-111,1713),(s*106,-110,1653),(s*89,-133,1629)],14,11,(s*.74,-1,0),.84)
 lock('Fine sweep',[(s*76,-94,1765),(s*89,-157,1736),(s*116,-167,1680),(s*98,-161,1656)],10,7,(s*.61,-1,0),1.18)
 lock('Nape accent',[(s*90,-1,1739),(s*125,5,1684),(s*133,19,1636),(s*118,26,1588)],15,12,(s,0,0),.89)

# Six panels with raised welts and a rolled bill
def dome(a,t,r=0):
 z=1740+13*cos(a)*cos(t)+149*sin(t)
 return V(((132*cos(t)+r)*sin(a),-55-(154*cos(t)+r)*cos(a),z+r*sin(t)))
shell('Canvas crown',cap,amber,[[dome(a,t) for a in angles(128)] for t in np.linspace(-.135,1.56,35)])
for a in angles(6):
 pipe('Panel joint',cap,seam,[dome(a,t,.18) for t in np.linspace(-.117,1.55,30)],1.55)
 pipe('Fold',cap,edge,[dome(a+.019,t,.15) for t in np.linspace(-.12,1.55,30)],1.54)
bead('Crown button',cap,edge,(0,-55,1890),(0,0,1),12,5)
def bill(u,t):
 a=1.01*u;f=cos(u*pi/2)**.68
 return V(((114+20*t*f)*sin(a),-55-(140+101*t*f)*cos(a),1734+25*cos(2.46*u)-t*(13+6*u*u)*f+4*sin(pi*t)*f))
def row(t,h):return [bill(u,t)+V((0,0,h)) for u in np.linspace(-.999,.999,85)]
shell('Curved visor',cap,amber,[row(t,3.85)+row(t,-3.85)[::-1] for t in np.linspace(0,1,15)])
pipe('Rolled edge',cap,edge,[bill(u,1) for u in np.linspace(-.963,.963,105)],4.26,False,12)
for i in range(53):
 u=-.974+i*.037
 pipe('Topstitch',cap,thread,[bill(v,.91)+V((0,0,3.95)) for v in (u,u+.021)],.63,False,5)
def band(a,r,h):
 r-=15*max(0,cos(a))**6
 return V(((134+r)*sin(a),-55-(156+r)*cos(a),1752+39*cos(a)+h))
shell('Goggle strap',gear,hide,[[band(a,r,h) for a in angles(120)] for r,h in [(-5,-15),(1,-16),(4,-14),(5,-12),(5,12),(4,14),(1,16),(-5,15)]],True)
for j in [-1,1]:
 pipe('Strap binding',gear,trim,[band(a,5,12*j) for a in angles(120)],1.25,True)
 for t in (1.32,1.67):
  pipe('Buckle post',gear,brass,[band(t*j,8,h) for h in (-19,19)],3.55,False,12)
 for h in (-19,19):
  pipe('Buckle rail',gear,brass,[band(t*j,8,h) for t in np.linspace(1.32,1.67,10)],3.1,False,12)
 bead('Stud',gear,bright,band(1.15*j,6,0),(j,-.4,0),5.5,2.4)
# Bow and bound side ponytail
knot=(98,82,1719)
for i in range(6):
 a=i*pi/3
 lock('Ponytail',[(98,85,1717),(99,142,1670),(97+21*sin(a),177+12*cos(a),1622+17*cos(a)),(99+39*sin(a),202+26*cos(a),1598+25*cos(a)+15*sin(a*4+.6))],23,21,(0,1,1),.94+.09*cos(a),tie)
lathe('Wrap',tie,cream,(99,128,1675),(.02,.86,-.65),[(26,-29),(33,-26),(34,-20),(33,-2),(36,20),(35,26),(29,28)])
for u in [-1,1]:
 lathe('Silk fold',tie,cream,(99,128+16*u,1675-13*u),(.02,.86,-.65),[(32,-3),(35.7,-2),(36,1),(33,4)],False,36)
bead('Bow knot',tie,cream,knot,(1,0,0),23,26)
for i in (-1,1):
 lock('Silk ribbon',[knot,(148,78,1726+i*39),(180,85,1739+i*71),(232 if i==1 else 212,99,1728+116*i)],27,13,(0,-1,.15),1,tie,cream,24,28)

# Recessed optics under a clear curved cover
glass=material('Optical glass',(.84,.962,1),.028)
nt=glass.node_tree;p=nt.nodes.get('Principled BSDF')
p.inputs['Transmission Weight'].default_value=1;p.inputs['IOR'].default_value=1.46
mix=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent')
mix.inputs[0].default_value= .32;nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(p.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],nt.nodes.get('Material Output').inputs[0])
tr.location=(-220,400);mix.location=(220,0);nt.nodes.get('Material Output').location=(480,0)
lens=material('Petrol mirror',(.025,.083,.118),.055,.67)
nt=lens.node_tree;p=nt.nodes.get('Principled BSDF');p.inputs['Coat Weight'].default_value=.5;p.inputs['Coat Roughness'].default_value=.09
tc=nt.nodes.new('ShaderNodeTexCoord');tc.location=(-870,0)
sep=nt.nodes.new('ShaderNodeSeparateXYZ');sep.location=(-650,0)
ramp=nt.nodes.new('ShaderNodeValToRGB');ramp.location=(-420,0)
r=ramp.color_ramp;r.elements[0].color=(.088,.28,.312,1);r.elements[1].color=(.008,.019,.041,1)
r.elements.new(.58).color=(.014,.049,.083,1)
nt.links.new(tc.outputs['Generated'],sep.inputs[0]);nt.links.new(sep.outputs['Z'],ramp.inputs[0]);nt.links.new(ramp.outputs[0],p.inputs[0])
for s in [-1,1]:
 org=V((s*55,-219,1816));z=V((s*.285,-1,.30)).normalized()
 def turn(n,m,ps,ring=True):return lathe(n,gear,m,org,z,ps,ring,88)
 turn('Leather cup',hide,[(36,-40),(45,-39),(50,-33),(51,-26),(49,-20),(45,-13),(36,-13)])
 turn('Barrel',shadow,[(33,-24),(46,-24),(47,-21),(47,6),(44,9),(33,8)])
 turn('Rolled brass bezel',brass,[(37,-15),(48,-15),(49,-13),(49,-10),(47,-8),(46,5),(48,6),(48,10),(46,13),(40,13),(38,11),(38,9)])
 turn('Polished rim',bright,[(44,12.8),(46,12.5),(45.6,13.6),(44.7,13.9)])
 turn('Gasket',rubber,[(35,-9),(39,-9),(39,10),(37,11),(35,9)])
 turn('Inner reflector',lens,[(.1,-7)]+[(r,-4-r*r*.006) for r in np.linspace(36,.2,18)],False)
 turn('Coated cover',glass,[(r,7+8*(1-(r/36)**2)) for r in np.linspace(.1,36,20)]+[(r,8.5+8*(1-(r/36)**2)) for r in np.linspace(36,.1,20)],False)
 turn('Internal ring',shadow,[(32,-10),(35,-10),(35,-5),(32,-5)])
 turn('Inner glint',brass,[(31.6,-8),(32.4,-8),(32.4,-5),(31.6,-5)])
 turn('Baffle',rubber,[(30,-10),(31.6,-10),(31.6,-7),(30,-7)])
 u=V((1,s*.285,0)).normalized();v=z.cross(u)
 for a in angles(6):
  q=org+42*(u*cos(a)+v*sin(a))+z*13
  bead('Screw',gear,shadow,q,z,1.69,.69)
  pipe('Slot',gear,bright,[q+z*.73+u*k for k in [-1,1]],.22,False,5)
 q=band(s*.94,7,1);dir=V((s*.79,-.67,0)).normalized()
 pipe('Temple anchor',gear,hide,[q,V((s*106,-176,1794)),org+u*s*41-z*14],11,False,16)
 lathe('Hinge',gear,brass,q,dir,[(12,-7),(14,-5),(14,10),(12,12)],False,36)
 lathe('Hinge inset',gear,shadow,q,dir,[(9,12),(9,13)],False,36)
 bead('Pin',gear,bright,q+dir*13,dir,5,1.6)
pipe('Bridge',gear,hide,[(x,-221-5*cos(x/26),1815+6*cos(x/21)) for x in range(-19,20,2)],13,False,18)
pipe('Bridge inlay',gear,brass,[(x,-234-5*cos(x/26),1815+6*cos(x/21)) for x in range(-20,21,2)],3.5,False,12)

# Strip lights visible only in specular rays.
for o in S.objects:
 if o.type=='LIGHT':o.visible_glossy=False;o.data.shape='RECTANGLE';o.data.size_y=o.data.size*.32;o.data.size*=1.2
studio=b.data.collections['05 | Studio']
def card(x,y,z,w,h,strength,c,tilt):
 m=material('Softbox',c);nt=m.node_tree
 em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(*c,1);em.inputs[1].default_value=strength;nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs[0])
 m.cycles.emission_sampling='NONE'
 org=V((x,y,z));d=(V((0,-210,1810))-org).normalized()
 u=d.cross(V((0,0,1))).normalized();v=d.cross(u)
 a=u*cos(tilt)+v*sin(tilt);bb=v*cos(tilt)-u*sin(tilt)
 o=shell('Studio strip',studio,m,[[org+a*i*w+bb*j*h+d*k for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]] for k in [0,1]])
 o.hide_viewport=True;o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=o.visible_volume_scatter=False
card(-370,-690,2490,228,73,3.6,(.88,.964,1),-.22)
card(-370,-690,2490+182,222,24,3.1,(.79,.94,1),-.22)
card(520,-620,2370,112,220,2.8,(.9,.97,1),.17)
card(220,-740,1580,240,28,1.65,(.56,.84,1),.12)

S.cycles.samples=14;S.render.use_persistent_data=True
for o in S.objects:
 if o.type=='LIGHT':o.data.specular_factor=.65
B.object.select_all(action='DESELECT');ctrl.select_set(True);b.context.view_layer.objects.active=ctrl
b.context.preferences.filepaths.save_version=0
B.wm.save_as_mainfile(filepath=root+'/Mechanic12.blend')
def shot(n,a,c=(.018,-.036,1.715),scale=.56,e=.04,res=540):
 cam.data.ortho_scale=scale;cam.location=V(c)+V((sin(a),-cos(a),e));cam.rotation_euler=(V(c)-cam.location).to_track_quat('-Z','Y').to_euler()
 S.render.resolution_x=S.render.resolution_y=res;S.render.filepath=root+'/'+n+'.png';B.render.render(write_still=True)
shot('Front',-.023,(.023,-.07,1.72),.48,.027,800)
shot('Angle',.66)
shot('Side',1.57,scale=.61)
shot('Rear',3.14)
S.cycles.samples=30
shot('Glass',.34,(.036,-.214,1.808),.30,.28,720)

