import numpy as np
d=np.load('ResourceEdit/PlayerModel/Work/Head09Source.npz');x,y,z=d['v'].T;mask=(x>76)&(x<92)&(z>1644)&(z<1664)&(y<-135); print(mask.sum());print(np.round(np.column_stack([x,y,z,d['vc']])[mask][::max(1,mask.sum()//12)],2))
