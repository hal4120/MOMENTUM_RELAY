// ‹“_‚©‚ç‚Ì‹——£‚É‰‚¶‚ÄŠX‚Æ…–Ê‚É‹¤’Ê‚Ì–¶‚ğ‚©‚¯‚éB
#ifndef DAYLIGHT_FOG_HLSLI
#define DAYLIGHT_FOG_HLSLI
#include "Daylight.hlsli"

float3 ApplyDaylightFog(float3 lit, float3 viewPos)
{
    float fog = smoothstep(atmosphere.x,atmosphere.y,length(viewPos));
    return lerp(lit,float3(.76,.84,.90),fog * atmosphere.z);
}

#endif
