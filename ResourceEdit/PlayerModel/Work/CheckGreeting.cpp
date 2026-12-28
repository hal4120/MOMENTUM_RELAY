#include <initializer_list>
#include <DxLib.h>
#include <cstdio>
#include <cmath>
int main(){
 SetOutApplicationLogValidFlag(FALSE);ChangeWindowMode(TRUE);SetWindowVisibleFlag(FALSE);
 if(DxLib_Init()<0)return 1;
 int h=MV1LoadModel("Project/Data/Model/Player/PlayerR15Rig.mv1");
 int m=MV1LoadModel("Project/Data/Model/Player/Animation/GrocerGreeting.mv1");
 int a=MV1AttachAnim(h,0,m);
 printf("track %d length %.2f\n",a,MV1GetAttachAnimTotalTime(h,a));
 if(a<0)return 2;
 int head=MV1SearchFrame(h,"Head");
 MV1SetAttachAnimTime(h,a,1);
 for(int i : {580,600,628,656,680,710}){
  MV1SetAttachAnimTime(h,a,float(i));
  auto mat=MV1GetFrameLocalWorldMatrix(h,head);
  auto base=MV1GetFrameBaseLocalMatrix(h,head);
  for(int j=MV1GetFrameParent(h,head);j>=0;j=MV1GetFrameParent(h,j))
    base=MMult(base,MV1GetFrameBaseLocalMatrix(h,j));
  auto delta=MMult(MInverse(base),mat);
  auto dir=VTransformSR(VGet(0,0,-1),delta);
  printf("t %.2f head dir %.3f %.3f %.3f\n",i/60.f,dir.x,dir.y,dir.z);
 }
 auto pos=[&](const char* name){return MV1GetFramePosition(h,MV1SearchFrame(h,name));};
 MV1SetAttachAnimTime(h,a,1);
 auto l=pos("LeftFoot"),r=pos("RightFoot"),w=pos("LeftHand");
 float drift=0,maxStep=0;
 auto prev=w;
 for(int i=1;i<=877;++i){
  MV1SetAttachAnimTime(h,a,float(i));
  auto p=pos("LeftHand");
  drift=fmaxf(drift,fmaxf(VSize(VSub(l,pos("LeftFoot"))),VSize(VSub(r,pos("RightFoot")))));
  maxStep=fmaxf(maxStep,VSize(VSub(p,prev)));prev=p;
  if(i==1||i==91||i==481||i==601||i==877)printf("%d hand %.3f %.3f %.3f\n",i,p.x,p.y,p.z);
 }
 printf("foot drift %.5f max step %.5f wrist return error %.5f\n",drift,maxStep,VSize(VSub(w,prev)));
 DxLib_End();
}

