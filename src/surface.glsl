// Cheongju plaza. Colour is linear up to the final camera pass.
varying vec3 P,N,tone;
#ifdef CLOUD_REFLECTION
 layout(location=1) out vec4 cloudBounce;
#endif
varying vec2 st,rm;
uniform sampler2D paint, relief, roughTex, engraving, noiseTex;
uniform highp sampler3D bounce;
uniform highp sampler2DShadow sMap;
uniform mat4 lightMatrix;
uniform vec3 countP,origin,key,keyDir,probes,albedo,atmosphere;
uniform float spacing, shadowPx, normalScale, power, roughPresent, hasPaint;
uniform int style;
uniform float inside,block;
uniform samplerCube reflection,evening;
uniform float hasEnv;
#include <plaza_lamps>
float sat(float x){return clamp(x,0.,1.);}
vec3 atProbe(vec3 q, float layer){
 q.x=(q.x+layer)/6.;
 vec3 a=texture(bounce,vec3(q.xy,(probes.x+q.z)*.25)).rgb;
 vec3 b=texture(bounce,vec3(q.xy,(probes.y+q.z)*.25)).rgb;
 return mix(a*a,b*b,probes.z)*3.;
}
vec3 indirect(vec3 n){
 vec3 samplePoint=P+n*.205;
 vec3 p=(samplePoint-origin)/spacing;
 vec3 q=(clamp(p,vec3(0.),countP-1.)+.5)/countP;
 vec3 weight=n*n;
 vec3 l=weight.x*atProbe(q,n.x<0.?1.:0.)+weight.y*atProbe(q,n.y<0.?3.:2.)+weight.z*atProbe(q,n.z<0.?5.:4.);
 vec3 outside=abs(p/countP*2.-1.);
 float fade=smoothstep(.78,1.,max(outside.x,max(outside.y,outside.z)));
 vec3 street=mix(vec3(.143,.111,.089),vec3(.334,.438,.591),sat(.5+.5*n.y));
 return mix(l,street,fade);
}
float shade(vec3 n){
 vec3 v=(lightMatrix*vec4(P+n*.010+keyDir*.003,1.)).xyz*.5+.5;
 float rim=1.-smoothstep(.445,.50,max(abs(v.x-.5),abs(v.y-.5)));
 if(rim<=0.||v.z<=0.||v.z>=1.)return 1.;
 vec2 s=shadowPx*vec2(1.05,1.05);
 v.z-=.000026;
 float a=texture(sMap,vec3(v.xy+s*vec2(-.49,-.72),v.z));
 a+=texture(sMap,vec3(v.xy+s*vec2(.64,-.58),v.z));
 a+=texture(sMap,vec3(v.xy+s*vec2(-.71,.62),v.z));
 a+=texture(sMap,vec3(v.xy+s*vec2(.58,.75),v.z));
 a+=texture(sMap,vec3(v.xy+s*vec2(1.67,.14),v.z));
 a+=texture(sMap,vec3(v.xy+s*vec2(-1.67,-.14),v.z));
 a+=texture(sMap,vec3(v.xy+s*vec2(.14,-1.67),v.z));
 a+=texture(sMap,vec3(v.xy+s*vec2(-.14,1.67),v.z));
 return mix(1.,a*.125,rim);
}
vec3 detailNormal(vec3 n,vec3 mapN){
 vec3 qx=dFdx(P),qy=dFdy(P);
 vec2 a=dFdx(st),b=dFdy(st);
 vec3 px=cross(qy,n),py=cross(n,qx);
 vec3 tx=px*a.x+py*b.x,ty=px*a.y+py*b.y;
 float inv=inversesqrt(max(max(dot(tx,tx),dot(ty,ty)),1.e-14));
 return normalize(n*mapN.z+(tx*mapN.x+ty*mapN.y)*inv);
}
float fres(float d){float t=1.-sat(d);return t*t*t*t*t;}
vec3 schlick(vec3 f0,float d){return f0+(1.-f0)*fres(d);}
vec3 moisture(vec3 p){
 vec2 uv=p.xz*.042;
 vec3 a=texture2D(noiseTex,uv).rgb;
 vec3 b=texture2D(noiseTex,uv*5.72+.13).rgb;
 return vec3(a.r*.75+.25*b.r,a.g*.65+.35*b.r,b.b);
}
void main(){
 vec3 V=normalize(cameraPosition-P);
 vec3 face=normalize(N);
 if(dot(face,V)<0.)face=-face;
 vec4 pixel=texture2D(paint,st);
 vec3 col=tone*pixel.rgb;
 vec2 prop=rm;
 float rough=mix(prop.x,texture2D(roughTex,st).r,roughPresent);
 float metal=prop.y;
 float wet=0.,typeLight=0.;
 vec3 nm=texture2D(relief,st).xyz*2.-1.;
 nm.xy*=normalScale;
 vec3 n=detailNormal(face,nm);
 bool clay=mode==6;
 bool material=mode!=3&&!clay;
 if(material){
  if(style==1){
   vec3 p=moisture(P);
   wet=smoothstep(.481,.657,p.x);
   col*=vec3(.855,.873,.912)*mix(.884,.274,smoothstep(.312,.673,p.x));
   col*=.96+.075*p.y;
   rough=mix(max(rough,.46),.114,wet);
   n=normalize(mix(n,face,wet*.89));
  }else if(style==2||style==3){
   float mott=texture2D(noiseTex,vec2(st.x*2.63,st.y*.42)+vec2(P.y*.007,.005)).g;
   float f=smoothstep(.255,.735,mott);
   rough=mix(.424,.66,f);
   metal=mix(.613,.248,f);
   col*=mix(vec3(.28,.332,.376),vec3(.795,.87,.856),f);
   if(style==3){
    float letters=texture2D(engraving,st).r;typeLight=letters;
    col=mix(col,vec3(.445,.266,.123),letters*.94);
    vec2 slope=vec2(dFdx(letters),dFdy(letters));
    n=normalize(n-.38*(normalize(dFdx(P))*slope.x+normalize(dFdy(P))*slope.y));
   }
  }else if(style==4){
   vec3 t=texture2D(noiseTex,P.xz*.168+P.y*vec2(.154,-.067)).rgb;
   col*=(.667+.466*t.g)*(.53+.47*smoothstep(-.25,.55,P.y));
  }else if(style>=10&&style<=12){
   // Each folded leaf runs 0..1 from the twig to its tip. The centre vein
   // is antialiased and fades out naturally when smaller than a pixel.
   float x=abs(st.x-.5)*2.;
   float y=st.y;
   float aa=max(fwidth(x),.012);
   float midrib=1.-smoothstep(.009,.038+aa*.55,x);
   midrib*=1.-smoothstep(.064,.61,aa);
   float edge=smoothstep(.65,1.,x);
   col*=mix(.67,1.12,smoothstep(.0,.82,y));
   if(style==10){
    col*=1.+.37*midrib*(1.-.73*y)+.074*edge;
   }else if(style==11){
    col*=.87+.31*y;
   }else{
    col*=1.0+.28*edge+.11*midrib;
    col=mix(col,vec3(.42,.318,.12),.29*smoothstep(.71,1.,y));
   }
  }else if(style==13){
   vec3 soil=texture2D(noiseTex,P.xz*1.26).rgb;
   col*=.51+.56*soil.r+.44*soil.b;
   rough=.91;
  }else if(style==5){
   vec3 a=texture2D(noiseTex,P.xz*.633+P.y*.54).rgb;
   col=mix(col,vec3(.054,.092,.078),smoothstep(.46,.83,a.g)*.67);
   rough=.275+.314*a.g;
  }
 }else{
  n=face;metal=0.;rough=.8;
  if(!clay){
   vec3 mean=textureLod(paint,vec2(.5),12.).rgb;
   col=tone*mean;
   if(style==1)col*=.76;
  }else col=vec3(.59,.561,.525);
 }
 vec3 L=keyDir;vec3 H=normalize(L+V);
 float nv=max(.007,dot(n,V)), nl=sat(dot(n,L)),nh=sat(dot(n,H)),lh=sat(dot(L,H));
 float shadow=mode==1?1.:shade(face);
 vec3 ambient=mode==2?vec3(.114,.112,.109):indirect(face);
 vec3 sunlight=key;
 if(mode==5){sunlight=vec3(4.4);ambient=mix(ambient,vec3(.401),.52);}
 if(clay){sunlight=vec3(3.94,3.66,3.42);ambient=mix(vec3(.111,.132,.151),vec3(.225,.283,.33),.5+.5*face.y);}
 if(!clay){
  if(inside>.5){ambient*=.33;sunlight*=.46;}
  if(block>.5)ambient*=.72;
  if(style==2||style==3){ambient+=vec3(.112,.105,.103);col*=1.12;}
  if(style==6)col*=vec3(1.025,.788,.63);
 }
 bool realLight=mode!=5&&!clay;
 if(realLight)ambient*=albedo;
 vec3 diffuse=col*(1.-metal);
 vec3 f0=mix(vec3(.042),col,metal);
 float alpha=max(.012,rough*rough),a2=alpha*alpha;
 float h=(nh*nh)*(a2-1.)+1.;
 float D=a2/max(.000001,3.141593*h*h);
 float g=.5/max(.001,nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2));
 vec3 glossy=min(vec3(5.),(D*g)*schlick(f0,lh));
 vec3 shaded=diffuse*ambient+sunlight*(nl*shadow)*(diffuse*.31831+glossy);
 if(style==6&&!clay){
  float sunRim=pow(max(0.,dot(-V,L)),2.);
  float through=max(0.,-dot(n,L))+.11*sunRim;
  shaded=col*(ambient*.83+sunlight*shadow*(.245*nl+through*.188));
 }
 if(style>=10&&style<=12&&!clay){
  float back=max(0.,-dot(n,L));
  float transmit=style==11?.067:.132;
  float skyWrap=.78+.22*abs(n.y);
  // Small glossy highlights on the cuticle, warm light through the back.
  vec3 lit=col*(ambient*skyWrap+sunlight*shadow*(.267*nl+transmit*back));
  shaded=lit+min(glossy,vec3(.048))*nl*sunlight*shadow*.27;
 }
 vec3 R=reflect(-V,n);
 vec3 env=vec3(0.);
 vec3 skyDir=R;
 float openSky=0.,sharp=0.;
 if(hasEnv>.5){
  vec3 nearest=mix(vec3(-17.,-.23,-21.),vec3(18.,13.,10.),step(0.,R));
  vec3 travel=(nearest-P)/(R+vec3(.00001));
  float dist=min(travel.x,min(travel.y,travel.z));
  vec3 sampleDir=R;
  if(dist>.0&&dist<66.)sampleDir=normalize(P+R*dist-vec3(.76,1.86,2.48));
  float mip=mix(.24,7.55,rough);
  vec4 reflected=textureLod(reflection,sampleDir,mip);
  if(realLight){
   vec4 late=textureLod(evening,sampleDir,mip);
   reflected.rgb=reflected.rgb*albedo*(1.-light.w)+late.rgb*light.w;
  }
  skyDir=sampleDir;openSky=clamp(1.-reflected.a,.0,1.);
  env=reflected.rgb;
  vec3 softSky=vec3(.35,.47,.66)*(realLight?albedo:vec3(1.));
  #ifdef CLOUD_REFLECTION
   sharp=realLight?smoothstep(.04,.22,skyDir.y)*(1.-smoothstep(.18,.54,rough)):0.;
   env+=softSky*openSky*(1.-sharp);
  #else
   env+=softSky*openSky;
  #endif
 }else env=skyColor(R)*.77;
 float faceF=fres(nv);
 vec3 envSpec=env*(f0+(max(vec3(1.-rough),f0)-f0)*faceF)*(.95-.62*rough);
 shaded+=envSpec*(1.-inside*.7)*((style>=10&&style<=13)?.36:1.);
 shaded+=typeLight*vec3(.057,.028,.009);
 float emissive=lamp==4?mix(.092,3.4,light.w):1.;
 shaded+=col*min(power,6.)*(clay?0.:emissive);
 float opacity=1.;
 if(style==7){
  shaded=mix(shaded*.425,env*.62,.58);
  opacity=clay?.085:.31+faceF*.526;
 }
 if(style==8&&!clay)shaded+=env*(.07+.29*faceF);
 if(style==9&&!clay)shaded+=col*.079;
 if(realLight&&light.w>.0001){
  float fadeIn=lamp==4?1.:smoothstep(.02,.92,light.w);
  shaded+=light.w*fadeIn*afterDark(col,n,V,R,f0,rough,wet,nv);
 }
 if(realLight){
  float z=length(P-cameraPosition);
  float a=pow(max(0.,dot(-V,L)),5.);
  vec3 air=mix(atmosphere,atmosphere*(1.+vec3(1.86,.916,.07)*light.x)+light.y*vec3(.74,.174,.024),a);
  float t=1.-exp(-max(z-2.,0.)*(.00148+a*.00317));
  shaded=mix(shaded,air,min(t,.89));
 }
 #ifdef CLOUD_REFLECTION
  // Retain the original cube's buildings. Only the part of the ray that
  // reached sky receives an animated radiance change in the final pass.
  float fresnel=dot(f0+(max(vec3(1.-rough),f0)-f0)*faceF,vec3(.33333));
  float spec=fresnel*(.95-.62*rough)*(1.-inside*.7);
  if(style==7)spec=.58*.62+spec*.1785;
  if(style==8)spec+=.07+.29*faceF;
  float weight=openSky*spec*sharp;
  if(mode==5||clay||weight<.005)weight=0.;
  // Weighted stereographic coordinates resolve correctly at MSAA edges
  // and across semi-transparent panes. Alpha drives the same glass blend.
  cloudBounce=vec4(skyDir.xz/(1.+max(.0,skyDir.y))*weight,weight,opacity);
 #endif
 gl_FragColor=vec4(max(shaded,vec3(0.)),opacity);
}
