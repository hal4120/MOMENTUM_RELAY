#include <DxLib.h>
#include <cstdio>
int main(){
SetOutApplicationLogValidFlag(FALSE);ChangeWindowMode(TRUE);SetWindowVisibleFlag(FALSE);
if(DxLib_Init()<0)return 1;
int h=MV1LoadModel("Project/Data/Model/Residents/Grocer.mv1");
int a=MV1AttachAnim(h,0);
printf("h %d anim %d length %f\n",h,a,MV1GetAttachAnimTotalTime(h,a));
for(int i=0;i<MV1GetTriangleListNum(h);i++)printf("%d ",MV1GetTriangleListVertexType(h,i));
printf("1/4/8 %d %d %d\n",DX_MV1_VERTEX_TYPE_1FRAME,DX_MV1_VERTEX_TYPE_4FRAME,DX_MV1_VERTEX_TYPE_8FRAME);
for(int i=0;i<MV1GetFrameNum(h);i++){auto p=MV1GetFramePosition(h,i);printf("%s %.3f %.3f %.3f\n",MV1GetFrameName(h,i),p.x,p.y,p.z);}
for(int i=0;i<MV1GetTextureNum(h);i++)printf("tex %s %d\n",MV1GetTextureName(h,i),MV1GetTextureGraphHandle(h,i));
int m=MV1LoadModel("Project/Data/Model/Residents/GrocerWave.mv1");
int w=MV1AttachAnim(h,0,m);
printf("wave %d length %.2f\n",w,MV1GetAttachAnimTotalTime(h,w));
MV1SetAttachAnimBlendRate(h,a,0);
for(int i=1;i<=91;i+=3){
 MV1SetAttachAnimTime(h,w,float(i));
 auto p=MV1GetFramePosition(h,MV1SearchFrame(h,"Hand.R"));
 auto f=MV1GetFramePosition(h,MV1SearchFrame(h,"Foot.R"));
 printf("%d %.3f %.3f %.3f foot %.3f\n",i,p.x,p.y,p.z,f.y);
}
DxLib_End();}


