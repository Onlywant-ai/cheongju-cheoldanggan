// The plaza uses a single twenty-four-tile local shadow atlas. Lighting and
// occlusion happen in world space, before the existing AgX camera transform.
uniform highp sampler2DShadow lampMap;
uniform vec4 lampPos[24],lampAxis[24],lampRGB[24];
uniform mat4 lampMatrix[24];
uniform float lampPx;
uniform int lamp,wall;
float lampVisibility(int i,vec3 at){
 vec4 clip=lampMatrix[i]*vec4(at,1.);
 vec3 q=clip.xyz/clip.w*.5+.5;
 if(q.z>=1.||q.z<=0.)return 0.;
 vec2 tile=vec2(float(i%6),float(i/6));
 q.xy=clamp(q.xy,vec2(2.*lampPx),vec2(1.-2.*lampPx));
 q.z-=.00035;
 vec2 stepPx=lampPx/vec2(6.,4.);
 q.xy=(q.xy+tile)/vec2(6.,4.);
 float d=texture(lampMap,vec3(q.xy+stepPx*vec2(.39,.76),q.z));
 d+=texture(lampMap,vec3(q.xy+stepPx*vec2(-.79,.37),q.z));
 d+=texture(lampMap,vec3(q.xy+stepPx*vec2(.74,-.62),q.z));
 d+=texture(lampMap,vec3(q.xy+stepPx*vec2(-.48,-.68),q.z));
 return d*.25;
}
float cellHash(vec2 v){return fract(52.982*fract(dot(floor(v),vec2(.06711,.005837))));}
vec3 afterDark(vec3 col,vec3 n,vec3 V,vec3 R,vec3 f0,float rough,float wet,float nv){
 vec3 lit=vec3(0.);
 if(lamp==1){
  int head=P.x<0.?(P.x< -2.586?4:5):(P.x>2.11?6:7);
  if(P.z>0.)head=P.x>0.?(P.x>2.586?20:21):(P.x< -2.11?22:23);
  vec3 axis=lampAxis[head].xyz;
  float front=step(-.0007,dot(P-lampPos[head].xyz,axis))*smoothstep(.42,.93,dot(n,axis));
  lit+=vec3(7.8,4.16,1.76)*front;
 }
 if(lamp==5)lit+=vec3(4.8,2.33,.68)*smoothstep(.68,.94,n.y);
 if(lamp==2)lit+=vec3(1.13,.89,.65);
 if(inside>.5){
  // Interiors are sheltered. A pool of light falls off from the ceiling.
  vec3 hue=P.z>4.&&P.x>1.?vec3(.89,.929,1.):vec3(1.,.584,.283);
  float ceiling=.66+.25*cos(1.38*P.x+.18*P.z)*cos(P.z*1.89);
  lit+=col*hue*ceiling*(.66+.35*n.y+.23*smoothstep(.1,2.2,P.y));
  return lit;
 }
 // Window sections have their own lights and blind lines. Never illuminate
 // an entire facade just because part of the wall is a window.
 if(wall==1){
  float cell=floor(st.x*8.);
  float floorId=floor((P.y-.18)/3.47);
  float on=cellHash(vec2(floor((P.x+.09*P.z+12.)/2.7),floorId*2.+2.));
  float blinds=.89+.11*smoothstep(.1,.18,fract(P.y*6.6));
  float band=smoothstep(.07,.18,st.y)*(1.-smoothstep(.94,.98,st.y));
  float litRoom=.085+.86*smoothstep(.49,.74,on);
  vec3 hue=mix(vec3(1.,.57,.224),vec3(.71,.824,1.),step(.86,on));
  float show=step(.1,cell)*step(cell,6.5)*step(.5,floorId);
  lit+=hue*litRoom*blinds*show*band*(.087+.76*col.r)*(.47+.61*st.y);
 }
 if(wall==2)lit+=col*vec3(1.13,.874,.683)*smoothstep(.015,.16,col.r-col.b);
 if(wall==3){
  float warm=cellHash(vec2(floor((P.x+P.z)*.31),floor(P.y*.27)));
  lit+=col*(.064+.227*smoothstep(.6,.81,warm))*vec3(1.,.72,.44);
 }
 if(lamp==3)lit+=vec3(.225,.131,.076)*smoothstep(.62,.82,cellHash(vec2((P.x+P.z)*.51,P.y*.31)));
 if(block>.5&&power>.1)lit+=col*vec3(.91,.665,.414);
 if(style==7)lit+=vec3(.122,.072,.039)*(.55+.45*nv);
 // Extended shop-front light, including broad, wet pavement reflections.
 float south=abs(P.z+.141*P.x-10.35);
 float north=abs(P.z+.095*P.x+21.33);
 float stores=min(north,south);
 if(stores<11.&&P.y<8.&&abs(P.x)<26.){
  float dx=P.x+.12*P.z;
  float pane=.71+.25*cos(dx*1.02)+.09*sin(dx*2.8);
  vec3 tint=south<north&&P.x>1.?vec3(.74,.816,1.):vec3(1.,.519,.184);
  float height=max(0.,P.y-2.8);
  float spill=pane*pow(1.-smoothstep(.0,11.,stores),2.)/(1.+height*height*.18);
  lit+=col*mix(.119,.322,abs(n.y))*spill*tint;
  if(north<4.&&abs(P.x)<7.){
   vec3 bulb=P-vec3(P.x< -1.61?-3.71:.531,1.793,P.x< -1.61?-20.81:-21.22);
   float halo=1./(1.+8.6*dot(bulb,bulb));
   lit+=col*vec3(1.27,.497,.115)*halo;
  }
  if(style==1&&wet>.02){
   float front=(south<north?R.z:-R.z);
   lit+=tint*(.37*wet*wet*spill*max(0.,front));
  }
 }
 if(abs(P.x)>37.||abs(P.z)>35.||P.y>18.)return lit;
 // Soft bounce from illuminated stone, and cooler spill into the seating
 // area. These stay low enough to retain the contact shadows under the rail.
 float r=length(P.xz);
 float rim=1.-smoothstep(1.,7.5,r);
 lit+=col*vec3(.092,.066,.045)*rim*(1.-smoothstep(.18,3.15,P.y));
 lit+=col*vec3(.041,.056,.077)*(1.-smoothstep(1.4,3.4,P.y));
 if(style==5)lit+=vec3(.052,.032,.019)*rim*(.51+.49*n.y);
 if(abs(P.x+6.7)<2.4&&abs(P.z)<2.){
  float pool=1.-smoothstep(.15,2.18,length(P.xz-vec2(-6.65,.39)));
  lit+=col*vec3(.46,.31,.176)*pool*(.75+.25*n.y);
 }
 // Diffuse, a wide dielectric lobe and the local reflected highlight.
 for(int i=0;i<24;i++){
  vec3 toLamp=lampPos[i].xyz-P;
  float r2=max(.003,dot(toLamp,toLamp));
  float edge=1.-r2*lampPos[i].w;
  if(edge<=0.)continue;
  vec3 L=toLamp*inversesqrt(r2);
  float cone=dot(lampAxis[i].xyz,-L);
  if(cone<lampAxis[i].w)continue;
  float beam=smoothstep(lampAxis[i].w,lampRGB[i].w,cone);
  float att=beam*edge*edge/(r2+.68);
  float nl=dot(n,L);
  if(nl<=.0&&style!=6&&!(style>=10&&style<=12))continue;
  float visibility=mode==1?1.:lampVisibility(i,P+n*.015+L*.019);
  float wrap=(style==6||style>=10&&style<=12)?.34*max(0.,-nl):0.;
  float diffuse=max(.0,nl)+wrap;
  vec3 radiance=lampRGB[i].rgb*att;
  float peak=clamp(dot(R,L),.0,1.);
  float gloss=pow(peak,2.+27./(.09+rough*rough*8.));
  vec3 spec=gloss*(f0+.039)*(.22+.96*(1.-rough));
  if(style==1&&wet>.03){
   float aligned=max(0.,dot(normalize(R.xz+vec2(.0001)),normalize(L.xz+vec2(.0001))));
   float streak=pow(aligned,95.)*exp(-5.8*abs(R.y-L.y));
   spec+=vec3(streak*(.072+.54*wet)*wet);
  }
  // Treat the floodlight glass discs as emitters, never as phantom fill lights.
  // No energy reaches a back face or the far side of a stone pier.
  lit+=radiance*(col*diffuse+spec*max(.0,nl))*visibility;
 }
 return lit;
}
