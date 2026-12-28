from mathutils import Matrix
for o in list(col.objects):
 if o==root:continue
 n=o.name.split('.')[0]
 if n in ('Orange patch','Leaf','Collar','Collar edge','Tie','Knot','Cuff seam','Crease','Pocket stitch','Stitch','Patch pocket','Pocket lip','Apron topstitch','Brace topstitch','Pin','Laces'):
  b.data.objects.remove(o,do_unlink=True);continue
 o.data.transform(o.matrix_basis);o.matrix_basis=Matrix.Identity(4)
 for v in o.data.vertices:
  x,y,z=v.co;s=1 if x>0 else -1
  if n in ('Flat cap','Peak','Cap piping','Button'):
   x*=.78;z=163+(z-159)*.8-y*.208;y*=.83
   if n=='Peak':z+=1.3-.025*x*x
  elif n in ('Neck',):z=125+(z-119)*1.42;x*=.88
  elif n in ('Face','Hair','Ear','Concha','Tragus','Lock','Sideburn','Sclera','Limbal ring','Iris','Pupil','Sun glint','Bounce','Lash','Brow','Whisker','Smile','Lower lip','Nose','Temple wave'):
   if n in ('Hair','Lock'):z-=max(0,y)*.64; y*=.87; x*=.93
   if n in ('Ear','Concha','Tragus'):y-=3;x*=1.06
   if n=='Whisker':z=141+(z-141)*1.29-.5; x*=1.09
   if n=='Smile':z+=.6
   if n=='Nose':z+=.85
   x*=.78;y*=.87;z=157.4+(z-149)*.762
  elif n in ('Shirt','Shirt sleeve','Sleeve turnup','Forearm','Hand','Finger','Thumb','Brace','Brass','Rivet','Canvas apron','Binding','Hem','Apron ties'):
   if n in ('Forearm','Hand','Finger','Thumb'):
    x+=s*(-1.5+1.8*exp(-((z-86)/7)**2));z=110+(z-101)*.86
    if n=='Forearm': x+=s*1.6*exp(-((z-99)/7)**2)
   else:
    if n=='Sleeve turnup':z+=.58*(abs(x)-32)
    if n=='Shirt sleeve':z+=.52*(abs(x)-31)*max(0,min(1,(116-z)/10))
    if n in ('Canvas apron','Binding','Hem','Apron ties','Shirt'):
     x*=1-.29*exp(-((z-96)/22)**2)
     y*=.91
    if n in ('Canvas apron','Binding','Hem'):
     y-=.85
     x*=1+.065*exp(-((z-75)/11)**2)
     y+=1.6*exp(-((z-94)/1.7)**2)*abs(x/22)
    if n=='Brace':y*=.97
    if n in ('Canvas apron','Binding','Hem'):z-=11*max(0,(85-z)/37)
    z+=8
  elif n in ('Slacks','Brogue','Sole','Welt','Toe seam'):
   x+=s*2.4
   if n=='Slacks': x*=1-.21*max(0,min(1,(z-58)/19));z+=max(0,z-66)*.55
   if n=='Slacks':z+=1.65*sin(.27*x+z*.32)*exp(-((z-18)/7)**2)
  elif n=='Waist':x*=.89;z+=7;y*=1.05
  v.co=(x,y,z)
def pocket(x,z):return (x,-25.15+.0104*x*x+.016*(z-80),z+.003*x*x)
panel('Large pocket',green,[[pocket(w*i/12,z) for i in range(-12,13)] for z,w in [(69,13),(69,16),(71,18),(74,18.4),(89,18),(92,18),(92,18)]])
for z in [87.7,92]:
 cord('Fold',rim,[pocket(x,z) for x in range(-18,19)],.26)
def stitch(points):
 for a,c in zip(points,points[1:]):
  line('Seam',thread,[a,V(a).lerp(V(c),.62)],.073)
for z in (69.8,87.4):
 stitch([(x,y-.31,z) for x,y,z in [pocket(i,z) for i in range(-15,16)]])
panel('Rear apron',green,[[(w*i/12,19.8-.012*(w*i/12)**2,z+.002*(w*i/12)**2) for i in range(-12,13)] for z,w in [(47,23),(47,25),(49,26),(65,25),(98,20),(103,20)]])
ball('Knot',green,0,22,101,2.6,3.6,3.4)
panel('Open neckline',skin,[[(i*w/4,y+.019*(i*w/4)**2,z) for i in range(-4,5)] for z,w,y in [(133,.1,-14.8),(140,7,-12.9),(145,8,-10)]])
ball('Shirt button',tan,.5,-15,131.6,.81,.47,.81)
for s in (-1,1):
 stitch([(x,y-.36,z) for x,y,z in [pocket(17*s,i) for i in range(72,92)]])
 panel('Collar',cream,[[(s*x,y,z) for x,y,z in rr] for rr in [[(6,-10,143),(9,-6,145),(11,0,144)],[(5,-13,140),(9,-12,143),(11,-8,141)],[(6,-14,141),(10,-14,139),(12,-13,136)],[(6,-14,141),(11,-14,137),(12,-13,136)]]])
 path('Placket',cream,[(0,-15,133),(4,-15,136),(7,-14,140)],.55)
 panel('Bow',green,[[(s*x,y,z+t) for t in (-3,-2.8,0,2.8,3)] for x,y,z in [(1,22,101),(5,25,100),(11,26,95),(11,22,94),(6,22,98),(2,22,101)]])
 panel('Ribbon',green,[[(s*(x+t),y+.1*t*t,z) for t in (-2.7,-2.6,0,2.6,2.7)] for x,y,z in [(2,23,101),(3,23,92),(5,23,72),(5,23,70)]])
 orb('Washer',rim,13,-16.4,127,2.1,.55,2.1)
 orb('Stud',gold,13,-17,127,1.42,.71,1.42)
 for z,y in [(8,-18),(9,-16.7),(10,-14.4)]:
  path('Lace',black,[(16.4+i,y+.08*i*i,z) for i in range(-5,6)],.46)

panel('Collar stand',cream,[[ (w*sin(a),d*cos(a),z-2*(a/2.25)**2) for a in [i*2.25/18 for i in range(-18,19)]] for w,d,z in [(12,12,137),(12,12,138),(10,11,142),(10,11,144)]],.84)
shell('Waist lining',russet,[(77,0,20,14),(85,0,21,15),(95,0,19,15)])
for s in (-1,1):
 panel('Lapel',cream,[[(s*x,y,z) for x,y,z in rr] for rr in [[(7,-10,143),(10,-6,144),(11,0,144)],[(7,-10,141),(11,-9,141),(12,-1,141)],[(9,-13,137),(12,-10,137),(12,0,137)]]])
 path('Back strap',green,[(13,17,105),(14,18,102),(15,19,100)],1.6)
 for i in range(3):
  path('Fringe',hair,[(9,6+i*2,157),(9,7+i*2,152),(10-i,8+i*2,149-i),(12-i,8+i*2,150-i)],[2.5,2.9,1.8,.12])
ball('Nape',hair,0,5.5,157,11.65,10.6,10.8,N=36)
for s in (-1,1):
 for i in range(4):
  x=i*2.65
  path('Upper waves',hair,[(x,11,161),(x,15-i*.6,156),(x+1,15-i*.6,152),(x+2,15-i*.6,153)],[2,3.4,2.6,.3])
