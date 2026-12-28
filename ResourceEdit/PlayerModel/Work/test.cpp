#include <DxLib.h>
#include <cstdio>
#include <initializer_list>
int main(int argc,char**argv){
ChangeWindowMode(TRUE);SetWindowVisibleFlag(FALSE);SetAlwaysRunFlag(TRUE);SetOutApplicationLogValidFlag(FALSE);
if(DxLib_Init()<0)return 1;
int m=MV1LoadModel("PlayerModel.mv1");if(m<0)return 2;
printf("model %d tex %d\n",MV1GetFrameNum(m),MV1GetTextureNum(m));
for(int i=0;i<MV1GetTextureNum(m);i++)printf("%s %d\n",MV1GetTextureName(m,i),MV1GetTextureGraphHandle(m,i));
for(int j=1;j<argc;j++){
int a=MV1LoadModel(argv[j]);if(a<0)return 3;
int t=MV1AttachAnim(m,0,a);if(t<0)return 4;
float len=MV1GetAttachAnimTotalTime(m,t);printf("%s %g ",argv[j],len);
for(int f=0;f<=len;f++){MV1SetAttachAnimTime(m,t,(float)f);
for(int id=0;id<MV1GetFrameNum(m);id++){auto name=MV1GetFrameName(m,id);if(id<0)return 5;auto v=MV1GetFramePosition(m,id);if(!(v.x<10 && v.x>-10 && v.y<10 && v.y>-10 && v.z<10 && v.z>-10)){printf("BAD %s %d %g %g %g ",name,f,v.x,v.y,v.z);break;}if(f==0 && id==MV1SearchFrame(m,"LeftHand"))printf("%.3f ",v.x);}}
puts("");MV1DetachAnim(m,t);MV1DeleteModel(a);}
DxLib_End();return 0;}



