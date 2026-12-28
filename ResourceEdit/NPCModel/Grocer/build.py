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
cream,blue,green,red,brown,black,gold,white,coal,tan,grey,denim,rose=[mat(n,c,float(n=='Brass')*.65) for n,c in zip('Linen Navy Sage Clay Leather Espresso Brass Pearl Ink Sand Silver Denim Lip'.split(),'fff0cc 283451 397360 b94d32 633929 372027 e8ae51 fffafa 211a23 c79c65 eadaca 3c6282 a4483e'.split())]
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
for idx,name in enumerate(['Grocer','Courier','Boatman']):
 G,C,F=[idx==i for i in range(3)]
 col=b.data.collections.new(name);S.collection.children.link(col)
 root=b.data.objects.new(name,None);col.objects.link(root);root.scale=(.01,)*3
 skin=mat(name+' Skin',['e79f66','ac6140','da9460'][idx])
 hair=[black,coal,grey][idx];shirt=[cream,red,denim][idx];pants=[brown,blue,tan][idx]
 W=[25,17,19][idx];D=[20,12,13][idx];L=[12,10,11][idx]
 def body(n,m,rows):return loft(n,m,[(z,0,y,w,d) for z,y,w,d in rows],36)
 body('Trousers',pants,[(76,0,20,16),(90,0,23,18)] if G else [(76,0,W-4,D-4),(79,0,W+1,D-1),(83,0,W+2,D),(88,0,W+1,D),(94,0,W-2,D-2)])
 body('Neck',skin,[(119,0,8,8),(140,0,7,7)])
 body('Shirt',shirt,[(90,-1,W,D),(94,-1,W+1,D+1),(101,-2,W+1,D+1),(112,0,W, D),(120,0,21,14),(126,0,20,11),(130,0,10,8),(130.5,0,8,7)])
 if not G:
  body('Belt',brown,[(87,0,W+1,D+1),(92,0,W+1,D+1)])
  ball('Buckle',gold,0,-D-1,89,3,.8,2.5)
  for z in range(96,122,6):ball('Button',gold,0,-({96:D+3,102:D+3,108:14.4 if C else 15.4,114:13.4,120:14}[z]),z,.72,.72,.72)
 if G:
  body('Apron',green,[(61,-2,30,22),(63,-2,30,22),(86,-2,27,21),(99,-2,27,22),(107,-2,26,21),(115,-1,24,19),(120,0,22,16)])
  def pocket(x,z):
   t=(z-63)/23
   return (x,-2.55-(22-t)*sqrt(1-(x/(30-3*t))**2),z)
  line('Pocket seam',tan,[pocket(-12,z) for z in range(87,71,-1)]+[pocket(i,71) for i in range(-11,12)]+[pocket(12,z) for z in range(72,88)],.23)
  line('Pocket rim',green,[pocket(i,87) for i in range(-12,13)],.65)
  ball('Knot',green,0,21,94,3,3,3)
 if C:ball('Satchel',brown,16,-8,86,6,5,7);ball('Snap',gold,16,-13,87,1,1,1)
 for s in (-1,1):
  def side(n,m,rows):return loft(n,m,[(z,s*x,y,w,d) for z,x,y,w,d in rows],18)
  R=11 if G else 9
  side('Leg',pants,[(13,L,0,7,7),(18,L,0,7,8),(21,L+1,0,8,9),(25,L,0,7,8),(35,L,0,R-1,R),(43,L,-1,R-2,R-1),(46,L,-1,R,R),(49,L,0,R-1,R),(65,L,0,R+1,R+2),(79,L,0,R+2,R+3),(85,L,0,R-1,R-1)])
  side('Trouser cuff',tan if C else pants,[(14,L,0,8,8),(15,L,0,8.5,9),(20,L,0,8.5,9),(21,L,0,8,8)])
  side('Boot',brown if C else black,[(2,L,-4,8,14),(5,L,-4,8,14),(8,L,-4,7.7,13.7),(10,L,-2,7,11),(13,L,0,6.8,8),(17,L,0,7,8)])
  side('Sole',coal,[(0,L,-4,8,14),(1,L,-4,8.4,14.5),(3,L,-4,8.4,14.5)])
  for z in (10,12,14):
   line('Lace',tan,[(s*L+i,-(13 if z==10 else 8.6)+.09*i*i,z) for i in range(-4,5)],.4)
  side('Arm',skin,[(77,39,0,3.4,3.7),(83,37,0,4,4),(95,32,0,5.5,5.6),(102,30,0,5,5),(113,26,0,6,6)])
  side('Sleeve',cream if F else shirt,[(104,29,0,7,7),(113,26,0,8,8),(120,22,0,8,9),(125,20,0,6,7),(127,19,0,2,3)])
  side('Rolled hem',cream,[(101,30,0,7,7),(102,30,0,7.8,7.8),(106,28,0,7.8,7.8),(107,28,0,7,7)])
  if C:side('Wristband',brown,[(79,38,0,4.4,4.4),(83,37,0,4.6,4.6)])
  ball('Palm',skin,s*40,0,74,3.4,4.3,6,-s*.23)
  for i in range(4):
   y=(i-1.5)*1.85
   line('Finger',skin,[(41*s,y,72),(41.7*s,y,68),(41*s,y,65+abs(i-1)),(40.6*s,y,64.6+abs(i-1))],[1.16,1,.89,.46])
  ball('Thumb',skin,38*s,-3.5,72,1.55,1.7,4,s*.4)
  if G:
   line('Strap',green,[(s*13,-14,118),(s*14,-10.5,125),(s*14,-7,128),(s*14,0,129),(s*14,7,128),(s*14,10.5,125),(s*13,14,116)],2.1)
   ball('Rivet',gold,s*13,-16.2,118,1.35,.85,1.35)
   ball('Bow',green,s*4,21,94,4,2,2,s*.42)
  else:
   obj('Collar',[(s*x,y,z) for x,y,z in [(0,-11,128),(7,-7,132),(12,-10,126),(8,-14,119),(1,-14.6,124)]],[(0,1,2,3,4) if s<0 else (4,3,2,1,0)],cream)
   line('Placket',brown if C else blue,[(s*1.6,-D-3,93),(s*1.6,-D-3,101),(s*1.6,-D-.25,112),(s*1.6,-14.2,120),(s*1.6,-13,124)],.22)
 body('Face',skin,[(131,-4,3,4),(133,-3,7,8),(137,-2,11,11),(143,-1,14,13),(150,0,15,14.6),(157,0,15,14),(164,0,13,12),(169,0,7,7),(170,0,2,2)])
 ball('Hair',hair,0,4,156,15.6,13.6,15,N=28)
 if F:ball('Beard',grey,0,-5,137,11.7,9,8)
 ball('Nose',skin,0,-14,144,1.7 if C else 3,2 if C else 3.7,2.4)
 line('Smile',black,[(i,-14.2 if F else -13.3+.045*i*i,139+.065*i*i) for i in range(-4,5)],.34)
 for s in (-1,1):
  ball('Ear',skin,14.4*s,0,145,2.6,2.7,4)
  ball('Inner ear',rose,15*s,-2,145,1.3,.65,2)
  ball('Eye',white,s*5.9,-12.85,149,3.8,1.4,3.55)
  ball('Iris',brown,s*5.99,-14,149,2.35,.68,2.98)
  ball('Pupil',coal,s*5.99,-14.55,149,1.5,.42,2.22)
  ball('Catchlight',white,s*5.99-.76,-14.97,150.25,.72,.28,.74)
  line('Lid',coal,[(s*x,y,z) for x,y,z in [(2.2,-13.9,149),(3.4,-14,151.5),(5.6,-13.8,152.6),(8,-13,152),(10,-12,150)]],[.15,.46,.6,.65,.22])
  line('Brow',hair,[(s*x,y,z) for x,y,z in [(2,-14.1,155),(5,-13.9,156),(8,-12.6,156),(11,-10,154)]],[.45,1.1,1,.25])
  ball('Temple',hair,s*13,-4,156,3,5,7,s*-.3)
  if not C:ball('Moustache',hair,s*4.1,-15.3,141.6,5.2,2.1,2.4,s*.25)
  else:ball('Stud',gold,s*15,-2,142,1,1,1)
 if C:
  ball('Curls',hair,0,1,164,16,15,9)
  for i in range(18):
   a=i*2*pi/18;ball('Curl',hair,13*sin(a),1-12*cos(a),162+2*sin(3*a),4,4,5)
  body('Headband',red,[(161,1,17,16),(165,1,17.4,16.5),(167,1,17,16)])
  for i in range(13):
   a=i*2*pi/13;ball('Puff',hair,9*sin(a),10+7*cos(a),174+3*sin(4*a),7,7,7)
 else:
  cap=green if G else blue
  body('Cap',cap,[(158,0,16,15),(161,-1,17,16),(165,-1,18,17),(170,0,15,14),(173,1,10,10),(175,1,2,2)])
  if G:ball('Visor',cap,0,-12,160,14,9,1.65);ball('Cap button',cap,0,1,175,1.6,1.6,1)
  else:body('Knit brim',blue,[(157,0,16,15),(158,0,17,16),(163,0,17,16),(164,0,16,15)])
 B.object.select_all(action='DESELECT')
 for o in col.objects:o.select_set(True)
 B.export_scene.fbx(filepath=os.path.join(folder,name+'.fbx'),use_selection=True,add_leaf_bones=False)
 root.location.x=(idx-1)*1.12;root.rotation_euler.z=(1-idx)*.26
S.world=b.data.worlds.new('Studio');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.72,1)
B.object.camera_add(location=(0,-7,1.12));cam=b.context.object;S.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=3.52
cam.rotation_euler=(V((0,0,.91))-cam.location).to_track_quat('-Z','Y').to_euler()
for pos,power in [((-3,-4,5),440),((2,1,4),350)]:
 B.object.light_add(type='AREA',location=pos);o=b.context.object;o.data.energy=power;o.data.shape='DISK';o.data.size=3;o.rotation_euler=(V((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES';S.cycles.samples=10;S.cycles.use_denoising=True
S.render.resolution_x=1100;S.render.resolution_y=640;S.render.resolution_percentage=100
S.render.filepath=os.path.join(folder,'Preview.png');S.render.image_settings.file_format='PNG'
S.render.use_persistent_data=False;S.render.film_transparent=False
S.render.use_file_extension=True
B.wm.save_as_mainfile(filepath=os.path.join(folder,'Residents.blend'))
B.render.render(write_still=True)




