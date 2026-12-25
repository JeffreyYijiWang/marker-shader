// Syntax and SM5 instruction check. UE supplies the actual scene textures.
Texture2D<float4> Image;
SamplerState Samp;
float Mode,StencilID,Bits,SkipSky,Strength,Nib,Bands,Paper,Watercolor,Debug;
struct Screen {float4 ViewSizeAndInvSize;};
Screen View;
float2 GetViewportUV(float4 p){return p.xy*View.ViewSizeAndInvSize.zw;}
float2 ViewportUVToSceneTextureUV(float2 uv,int id){return uv;}
float4 SceneTextureLookup(float2 uv,int id,bool filtered){return Image.SampleLevel(Samp,uv,0);}
float3 main(float4 Parameters:SV_Position,float4 Original:TEXCOORD0,float Zin:TEXCOORD1,float CustomZ:TEXCOORD2,float Stencil:TEXCOORD3):SV_Target
{
#include "../Shaders/Marker.ush"
}
