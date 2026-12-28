#pragma once
#include "../Manager/Font/FontManager.h"
#include <cmath>
#include <cstring>

namespace WorkshopHud {
constexpr unsigned ink=0x102f36, deep=0x09232b, teal=0x12635f, mint=0x77edd4,
    paper=0xfff3d4, gold=0xffcf68, brass=0xb97534, muted=0xb6d5cb;
struct Paint {
    int mode, alpha;
    Paint(){ GetDrawBlendMode(&mode,&alpha); SetDrawBlendMode(DX_BLENDMODE_NOBLEND,255); }
    ~Paint(){ SetDrawBlendMode(mode,alpha); }
};
inline void rect(int x,int y,int w,int h,int r,unsigned color){
    DrawRoundRectAA(float(x),float(y),float(x+w),float(y+h),float(r),float(r),8,color,TRUE);
}
inline void face(int x,int y,int w,int h,int r=16){
    SetDrawBlendMode(DX_BLENDMODE_ALPHA,100);
    rect(x+2,y+5,w,h,r,deep);
    SetDrawBlendMode(DX_BLENDMODE_NOBLEND,255);
    rect(x,y,w,h,r,deep);
    rect(x+2,y+2,w-4,h-4,r-2,gold);
    rect(x+4,y+4,w-8,h-8,r-4,ink);
}
inline void disc(int x,int y,int r,unsigned c){
    DrawCircleAA(float(x),float(y),float(r),48,c,TRUE);
}
inline void gear(int x,int y,unsigned c,unsigned bg){
    for(int i=0;i<8;++i){
        float a=i*.78539816f,u=std::cos(a),v=std::sin(a);
        DrawLineAA(x+11*u,y+11*v,x+18*u,y+18*v,c,7);
    }
    disc(x,y,14,c); disc(x,y,7,bg); disc(x,y,3,c);
}
inline int font(FontKinds kind){ return Font::GetIns().GetFont(kind); }
inline int width(const char* s,FontKinds kind){
    return GetDrawStringWidthToHandle(s,int(std::strlen(s)),font(kind));
}
inline void label(int x,int y,const char* s,unsigned c,FontKinds kind=FontKinds::HudBody){
    DrawStringToHandle(x,y,s,c,font(kind));
}
inline void center(int x,int y,const char* s,unsigned c,FontKinds kind=FontKinds::HudBody){
    label(x-width(s,kind)/2,y,s,c,kind);
}
}
