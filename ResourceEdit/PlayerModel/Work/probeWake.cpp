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
for(int f:{1,110,165,174,184,230,400,550}){MV1SetAttachAnimTime(m,t,(float)f);printf("\n%d ",f);for(auto name:{"LeftHand","RightHandIndex3","Hips"}){auto v=MV1GetFramePosition(m,MV1SearchFrame(m,name));printf("%s %.3f %.3f %.3f ",name,v.x,v.y,v.z);}}}
int k=MV1LoadModel("../../Project/Data/Model/Koma/KomaModel.mv1");
for(auto name:{"Flywheel","Eye.L","Eye.R","Arm.L"}){int id=MV1SearchFrame(k,name);auto v=MV1GetFramePosition(k,id);printf("\n%s %d %.2f %.2f %.2f",name,id,v.x,v.y,v.z);}DxLib_End();}
