import numpy as np,struct
d=np.load('ResourceEdit/PlayerModel/Work/facePts.npz');p=d['p'];c=d['c']
s=np.argsort(-p[:,1]);x,y,z=p[s].T
w,h=600,900
a=np.zeros((h,w,3),'B')
ix=(300+2500*x).astype(int);iz=((z-1.54)*2500).astype(int)
for l in range(-2,3):
 for k in range(-2,3):a[(iz+l)%h,(ix+k)%w]=c[s,2::-1]*255
a[::50,:,2]=160;a[:,::50,2]=160
open('ResourceEdit/PlayerModel/Work/Previews/f.bmp','wb').write(struct.pack('<2sIHHIIIIHHIIIIII',b'BM',54+a.size,0,0,54,40,w,h,1,24,0,a.size,0,0,0,0)+a.tobytes())
