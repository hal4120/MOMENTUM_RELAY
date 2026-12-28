import bpy as b, os
from math import *
from mathutils import Vector as V
B=b.ops
B.wm.read_factory_settings(use_empty=True)
S=b.context.scene
folder=os.path.dirname(os.path.abspath(__file__))
def mat(name,color,metal=0):
 m=b.data.materials.new(name);m.use_nodes=True
 c=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
 m.diffuse_color=c;p=m.node_tree.nodes.get('Principled BSDF');p.inputs[0].default_value=c;p.inputs['Metallic'].default_value=metal
 return m
cream,blue,green,red,brown,black,gold,white,coal,tan,grey,denim,rose=[mat(n,c,float(n=='Brass')*.65) for n,c in zip('Linen Navy Sage Clay Leather Espresso Brass Pearl Ink Sand Silver Denim Lip'.split(),'fff0cc 283451 3e5849 b94d32 633929 372027 e8ae51 fffafa 211a23 c79c65 eadaca 3c6282 a4483e'.split())]
def obj(name,verts,faces,m):
 mesh=b.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.materials.append(m)
 o=b.data.objects.new(name,mesh);col.objects.link(o);o.parent=root
 for p in mesh.polygons:p.use_smooth=True
 return o
def loft(n,m,r,N=24):
 v=[];f=[]
 for j,(z,x,y,w,d) in enumerate(r):
  for i in range(N):
   a=2*pi*i/N;k=j*N+i;l=j*N+(i+1)%N
   v.append((x+w*sin(a),y-d*cos(a),z))
   if j:f.append((k-N,l-N,l,k))
 f.extend([tuple(reversed(range(N))),tuple(range(len(v)-N,len(v)))])
 return obj(n,v,f,m)
def ball(n,m,x,y,z,w,d,h,angle=0,N=16):
 o=loft(n,m,[(h*sin(a),0,0,w*cos(a),d*cos(a)) for a in [(i/10-.5)*3.09 for i in range(11)]],N)
 o.location=(x,y,z);o.rotation_euler.y=angle
 return o
def line(n,m,pts,r):
 vs=[];fs=[];N=8
 for j,p in enumerate(pts):
  t=(V(pts[min(j+1,len(pts)-1)])-V(pts[max(0,j-1)])).normalized()
  u=t.cross(V((0,1,0)) if abs(t.y)<.95 else V((1,0,0))).normalized()
  for i in range(N):
   a=i*2*pi/N;k=j*N+i;l=j*N+(i+1)%N
   vs.append(V(p)+(u*cos(a)+t.cross(u)*sin(a))*(r if isinstance(r,(int,float)) else r[j]))
   if j:fs.append((k-N,l-N,l,k))
 fs.extend([tuple(reversed(range(N))),tuple(range(len(vs)-N,len(vs)))])
 return obj(n,vs,fs,m)

col=b.data.collections.new('01 Market | Grocer');S.collection.children.link(col)
root=b.data.objects.new('Grocer',None);col.objects.link(root);root.scale=(.01055,)*3
skin=mat('Honey','d99257'); hair=mat('Chestnut','482d21');cap=mat('Petrol','285050');rim=mat('Binding','224739');thread=mat('Thread','948560');russet=mat('Russet','774030');boot=mat('Oiled leather','513327');iris=mat('Amber','78401d')
def smooth(o,l=1):
 a=o.modifiers.new('Tailoring','SUBSURF');a.levels=a.render_levels=l
 return o
def panel(n,m,rows,t=.38):
 N=len(rows[0]);o=obj(n,sum(rows,[]),[(i,i+1,i+N+1,i+N) for i in range(N*(len(rows)-1)) if (i+1)%N],m)
 smooth(o,2);a=o.modifiers.new('Fabric','SOLIDIFY');a.thickness=t;a.offset=0
 return o
def shell(n,m,rows):
 return smooth(loft(n,m,[(z,0,y,w,d) for z,y,w,d in rows],40),2)
def cord(n,m,ps,r):return smooth(line(n,m,ps,r))
shell('Face',skin,[(130,-4,2,3),(131,-3,7,8),(134,-2,11,11),(139,-1,14,13),(144,0,15.3,14.4),(150,0,14.6,14.5),(157,0,15,14),(166,0,12,11),(169,0,3,4)])
shell('Neck',skin,[(119,0,10,10),(132,0,9,9),(139,0,8,8)])
ball('Hair',hair,0,4,154,15.7,13.4,14,N=32)
cord('Smile',black,[(x,-13.87+.036*x*x,136.95+.046*x*x) for x in range(-5,6)],[.08,.21,.28,.29,.29,.3,.29,.29,.28,.21,.08])
ball('Lower lip',skin,0,-13.38,136.1,2.7,.41,.44)
for s in [-1,1]:
 def path(n,m,p,r):return cord(n,m,[(s*x,y,z) for x,y,z in p],r)
 def orb(n,m,x,y,z,w,d,h,a=0):return ball(n,m,s*x,y,z,w,d,h,s*a,24)
 orb('Ear',skin,14.5,0,144,2.9,2.9,4.3,-.18)
 orb('Concha',rose,15.3,-2.2,144.4,1.4,.77,2.45)
 orb('Tragus',skin,14.7,-2.8,143,1,.7,1.45)
 for i in range(8):
  a=.99+i*.295;x=14*sin(a);y=-13*cos(a)+2
  path('Lock',hair,[(x*.9,y,161),(x,y,154),(x*1.08,y,150+sin(i*4)),(x*1.18,y-1,145-3*i/7+2*sin(i*4)),(x*1.39,y-3,147-4*i/7+2*sin(i*4))],[2,4.5,3.3,1.55,.05])
 path('Sideburn',hair,[(13,-5,158),(14,-5,153),(13.8,-6,148),(13,-6,145)],[3,2.6,1.9,.15])
 eye=orb('Sclera',white,5.8,-13.12,149,3.78,1.21,3.01);eye.rotation_euler.z=s*.34
 orb('Limbal ring',black,5.44,-14.32,149,2.37,.58,2.89)
 orb('Iris',iris,5.44,-14.72,148.7,2.04,.39,2.42)
 orb('Pupil',coal,5.44,-15,149.15,1.65,.3,2.27)
 orb('Sun glint',white,5.44-s*.91,-15.26,150.44,.7,.18,.75)
 orb('Bounce',cream,5.44+s*.95,-15.09,147.62,.29,.14,.28)
 path('Lash',black,[(1.9,-14.25,149),(2.5,-14.35,151),(4,-14.26,152.05),(6,-13.76,152.25),(8.6,-12.5,151.8),(10,-11.3,149.5),(9.6,-11.25,148)],[.07,.34,.54,.58,.54,.35,.05])
 path('Brow',hair,[(1.9,-14,154.3),(3,-14.1,155.9),(6,-13.5,157.1),(9,-11.65,156.8),(11.5,-9.4,154.1)],[.4,1.16,1.6,1.33,.14])
 for i in range(3):
  path('Whisker',hair,[(0,-15,141.8),(2,-16,142.35-i*.55),(5,-16,141.3-i*.75),(8,-14,140.2-i*.25),(10,-11.8,141.4+i*.5)],[1.15,2.3,2.35,1.55,.06])
ball('Nose',skin,0,-14.9,144.3,3.35,3.29,2.89,N=32)
shell('Flat cap',cap,[(158,0,15,14),(159,-1,16,15),(160,-3,18,17),(162,-3,19,18),(166,-1,18,17),(171,1,13,12),(174,1,6,6),(174.6,1,1,1)])
ball('Peak',cap,0,-12.7,159.65,15.1,9.3,1.55,N=40)
for i in range(8):
 a=pi*i/4
 cord('Cap piping',cap,[(w*sin(a),y-d*cos(a),z) for z,y,w,d in [(160,-3,18,17),(163,-3,19,18),(166,-1,18,17),(171,1,13,12),(174,1,6,6),(174.6,1,1,1)]],.22)
ball('Button',cap,0,1,174.7,1.6,1.6,.9)
shell('Shirt',cream,[(80,0,24,17),(90,-2,28,20),(99,-3,29,22),(108,-2,27,20),(118,0,24,16),(124,0,23,14),(128,1,19,12),(131,1,10,9),(131,0,8,7)])
shell('Waist',russet,[(74,0,16,12),(79,0,24,16),(90,0,24,16)])
# Cut the bib from a curved sheet, leaving both sides of the shirt visible.
rows=[(48,31,-3,24,1.42),(49,31,-3,24,1.42),(65,30,-3,23,1.44),(84,29,-3,22,1.58),(97,30,-3,23,1.62),(104,30,-3,23,1.52),(108,29,-2,22,1.18),(114,28,-1,20,.79),(121,26,0,17,.71),(122,26,0,17,.71)]
def ap(row,u):
 z,w,y,d,a=row;return (w*sin(u*a),y-d*cos(u*a)+.7*sin(12*u)*max(0,(89-z)/41),z+u*u*.75)
panel('Canvas apron',green,[[ap(r,i/16) for i in range(-16,17)] for r in rows])
for r in (rows[0],rows[-1]):
 cord('Hem',rim,[ap(r,i/16) for i in range(-16,17)],.34)
def pocket(x,z):
 return (x,-27.3+(100-z)*.044+.014*x*x,z)
panel('Patch pocket',green,[[pocket(i,z) for i in range(-13,14,2)] for z in [71,72,86,88]])
cord('Pocket lip',rim,[pocket(i,88) for i in range(-13,14)],.48)
for i in range(-12,13):
 line('Stitch',thread,[(x,y-.32,z) for x,y,z in [pocket(i,72),pocket(i+.55,72)]],.095)
shell('Apron ties',green,[(93,-2,30,23),(94,-2,30.5,23),(99,-2,30.5,23),(100,-2,30,23)])
ball('Knot',green,0,22,96,3,3,3)
for s in [-1,1]:
 def part(n,m,r):return smooth(loft(n,m,[(z,s*x,y,w,d) for z,x,y,w,d in r],24),2)
 cord('Binding',rim,[ap(r,s) for r in rows],.37)
 path('Tie',green,[(0,22,96),(9,24,101),(11,24,96),(6,24,94),(1,23,96),(4,24,89),(6,24,75)],[1.1,2,2,2,1.4,2.1,2])
 panel('Brace',green,[[(s*x,y,z) for x in [10.6,10.8,15,15.2]] for y,z in [(-16,117),(-16,119),(-14,125),(-9,130),(0,131),(9,129),(12,122),(15,110),(19,97)]])
 orb('Brass',gold,13,-16.6,119,1.35,.6,1.35)
 orb('Rivet',brown,13,-17.18,119,.36,.14,.36)
 panel('Collar',cream,[[(s*x,y,z) for x,y,z in rr] for rr in [[(2,-10,130),(8,-7,133),(11,-2,132)],[(1,-13,127),(7,-13,130),(12,-9,128)],[(.3,-16,122),(8,-16,124),(12,-13,125)]]])
 part('Shirt sleeve',cream,[(101,31,0,7,8),(108,30,0,10,10),(109,30,-1,10,10),(111,29,0,8,9),(118,26,0,10,10),(124,23,0,9,9),(128,20,0,6,7),(129,19,0,2,3)])
 part('Sleeve turnup',cream,[(99,33,0,7,7),(99,33,0,8,8),(101,32,0,9,9),(105,30,0,9,9),(106,30,0,8,8),(106,30,0,7,7)])
 part('Forearm',skin,[(71,44,0,4,4),(76,43,0,4,4),(86,39,-.4,5.6,6),(94,35,0,6.7,6.7),(100,32,0,6,6),(108,29,0,6,6)])
 part('Hand',skin,[(62,46,0,2.4,4),(65,46,0,3.4,5.2),(69,45,0,3.9,5.35),(74,44,0,4,4.3),(77,43,0,3.6,3.7)])
 for i in range(4):
  y=(i-1.5)*2.33;z=[55,54,54.8,56.2][i]
  path('Finger',skin,[(46,y,67),(46.9,y,63),(47,y,z+3),(46,y,z+.5),(45.35,y,z)],[1.42,1.38,1.23,1.16,.66])
 path('Thumb',skin,[(44,-2,71),(42,-4,68),(40,-5,65),(40,-5,62),(40.5,-5,61)],[2.3,2.2,1.94,1.65,.72])
 part('Slacks',russet,[(10,14,0,8,8),(13,14,0,10,10),(15,14,1,11,11),(17,14,1,8,9),(19,15,0,11,10),(23,14,0,9,10),(28,14,0,10,11),(39,14,0,11,11),(42,13,-1,10,11),(45,14,0,12,12),(48,13,0,11,11),(67,13,0,13,14),(81,12,0,14,15),(86,12,0,10,10)])
 part('Brogue',boot,[(2,14,-4,9,15),(5,14,-4,9,15),(8,14,-4,9,15),(9,14,-4,8,14),(10,14,-1,8,11),(14,14,0,8,9),(17,14,0,8,9)])
 part('Sole',coal,[(0,14,-4,9,15),(0,14,-4,9.5,15.5),(3,14,-4,9.5,15.5),(3,14,-4,9,15)])
 part('Welt',brown,[(3,14,-4,9.5,15.5),(4,14,-4,9.5,15.5)])
 for z,y in [(9,-16),(10,-12.5),(11,-11)]:
  path('Laces',brown,[(14+i,y+.07*i*i,z) for i in range(-4,5)],.43)
leaf=mat('Leaf','9fb85a');fruit=mat('Citrus','eda23a')
ball('Orange patch',fruit,8,-26.32,82,2.42,.34,2.42)
ball('Leaf',leaf,9,-26.17,84.5,1.45,.34,.62,-.52)
for s in [-1,1]:
 for z in range(73,87):
  x,y,z=pocket(s*12,z)
  line('Pocket stitch',thread,[(x,y-.44,z),(x,y-.44,z+.55)],.099)
 for i in range(38):
  a=(i-19)*.069
  line('Apron topstitch',thread,[(31*sin(k),-3.37-24*cos(k)+.7*sin(12*k/1.42),49.8+.75*(k/1.42)**2) for k in (a,a+.036)],.105)
 for z,x,y in [(118.8,13,-17),(119,13,-17.2)]:
  orb('Pin',gold,x,y,z,1,.23,1)
 for x in (11.2,14.7):
  path('Brace topstitch',thread,[(x,-16.23,118),(x,-16.26,119),(x,-14.26,125),(x,-9.26,130),(x,0,131.26),(x,9.26,129),(x,12.26,122),(x,15.26,110),(x,19.26,97)],.105)
 path('Temple wave',hair,[(13,-6,156),(16,-5,150),(18,-3,147),(20,-2,149)],[2,2.3,1.3,.07])
 path('Collar edge',tan,[(.4,-16.2,122),(7,-16.25,124),(12,-13.15,125)],.16)
 path('Cuff seam',tan,[(33+8.1*sin(a),-8.2*cos(a),100.25+sin(a)) for a in [i*pi/14 for i in range(-14,15)]],.15)
 for z,x,w in [(24,14,9.85),(39,14,10.7),(47,13,11.2),(19,15,10.3)]:
  path('Crease',russet,[(x+w*sin(a),-w*cos(a)-.38,z+sin(a)*2.1*sin(z)) for a in [i*.22 for i in range(-6,7)]],[.05,.35,.6,.8,1,1.13,1.15,1.1,.96,.78,.56,.28,.05])
 for z,y in [(7,-18.9),(8,-18.2)]:
  path('Toe seam',brown,[(14+8.7*sin(a),-4+(y+4)*cos(a),z) for a in [i*.17 for i in range(-8,9)]],.17)
for m in [green,cream,russet,cap,boot]:
 nodes=m.node_tree.nodes;links=m.node_tree.links
 p=nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.74
 tex=nodes.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=145
 bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.0007
 links.new(tex.outputs[0],bump.inputs['Height']);links.new(bump.outputs[0],p.inputs['Normal'])
exec(open(os.path.join(folder,'fit3.py')).read())
B.object.select_all(action='SELECT')
B.export_scene.fbx(filepath=os.path.join(folder,'Grocer03.fbx'),use_selection=True)
S.world=b.data.worlds.new('Studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.61,.65,.7,1)
B.object.camera_add(location=(0,-7,1.12));cam=b.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=3.98
cam.rotation_euler=(V((0,0,.96))-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power in [((-3,-4,5),430),((2,1,4),380)]:
 B.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=3;o.rotation_euler=(V((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES';S.cycles.samples=8;S.cycles.use_denoising=True
def render(n,w,h):
 S.render.resolution_x=w;S.render.resolution_y=h;S.render.resolution_percentage=100;S.render.filepath=os.path.join(folder,n+'.png');B.render.render(write_still=True)
S.render.film_transparent=False
nt=S.world.node_tree
mix=nt.nodes.new('ShaderNodeMixRGB');mix.inputs[1].default_value=(.61,.65,.7,1);mix.inputs[2].default_value=(16,16,16,1)
nt.links.new(nt.nodes.new('ShaderNodeLightPath').outputs[0],mix.inputs[0]);nt.links.new(mix.outputs[0],nt.nodes['Background'].inputs[0])
B.wm.save_as_mainfile(filepath=os.path.join(folder,'Grocer03.blend'))
for i,a in enumerate([0,-pi/2,pi,pi/2]):
 inst=b.data.objects.new('View',None);S.collection.objects.link(inst);inst.instance_type='COLLECTION';inst.instance_collection=col;inst.location.x=(i-1.5)*0.995+.135;inst.rotation_euler.z=a
S.collection.children.unlink(col)
render('Sheet03',1774,887)




