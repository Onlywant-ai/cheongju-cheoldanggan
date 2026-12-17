// Directions use Three's Y-up world. Keep the original HDR panorama for detail,
// independently place a solar disc and a dimmer moon on the moving arc.
uniform vec3 sun;
uniform vec4 light; // daylight, twilight, deep night, practical lights
uniform sampler2D sky;
uniform int mode;
uniform vec3 flow;
vec3 cloudField(vec3 d){
 vec3 q=vec3(d.x,-d.z,d.y);
 float rot=radians(-3.);
 q.xy=mat2(cos(rot),sin(rot),-sin(rot),cos(rot))*q.xy;
 q.z=q.z*1.517+.123;
 q=normalize(q);
 vec2 uv=vec2(.5-atan(q.y,q.x)/6.2831853,.5+asin(clamp(q.z,-1.,1.))/3.141593);
 vec3 sampleHDR=texture2D(sky,uv).rgb;
 // Remove the solar core from the photograph before advection. Fill it
 // with values from nearby cloud, so it can never trail the real sun.
 float hot=distance(d,vec3(.72292757,.53729961,.43437871));
 if(hot<.29){
  vec3 adjacent=texture2D(sky,uv+vec2(-.074,.011)).rgb;
  sampleHDR=mix(adjacent,min(sampleHDR,vec3(1.61,1.85,2.16)),smoothstep(.09,.29,hot));
 }
 return min(sampleHDR,vec3(2.37,2.62,2.94))*vec3(.901,1.013,1.11);
}
vec3 driftingCloud(vec3 d){
 // Backtrace the intersection with a horizontal cloud layer. Movement tends
 // to zero at the horizon. Both overlapping fields travel the same way.
 float movable=smoothstep(.045,.32,d.y);
 vec3 stepDir=vec3(.0172,0.,.0038)*(movable*max(0.,d.y));
 vec3 a=cloudField(normalize(d+stepDir*flow.x));
 if(flow.z<=0.)return a;
 vec3 b=cloudField(normalize(d+stepDir*flow.y));
 return mix(a,b,flow.z);
}
float starHash(vec3 p){
 p=fract(p*vec3(.1031,.11369,.13787));
 p+=dot(p,p.yzx+19.19);
 return fract((p.x+p.z)*p.y);
}
float stars(vec3 d){
 vec3 p=d*108.,id=floor(p);
 float mag=starHash(id);
 vec3 star=fract(vec3(mag,starHash(id+16.),starHash(id-19.))*78.)*.74+.13;
 float r=length(fract(p)-star);
 return smoothstep(.915,1.,mag)*(1.-smoothstep(.012,.16,r));
}
vec3 eveningSky(vec3 d,vec3 field){
 float y=max(0.,d.y),a=1.-y;
 float glow=pow(max(0.,dot(d,sun)),4.);
 float cover=smoothstep(.34,.93,field.r/max(field.b,.05))*.53+smoothstep(.12,.91,field.r)*.47;
 float top=smoothstep(.0,.86,y);
 vec3 mid=mix(vec3(.056,.088,.212),vec3(.008,.022,.082),top);
 vec3 rose=mix(vec3(1.146,.34,.138),vec3(.19,.098,.262),top);
 vec3 cloud=mix(vec3(.16,.097,.177),vec3(1.8,.424,.115),glow*.86+.14*a);
 vec3 setting=mix(mid,rose,pow(a,2.6)*(.68+.32*glow))+
  vec3(1.46,.56,.093)*glow*pow(a,3.6);
 setting=mix(setting,cloud*(.42+.67*field.g),cover*.81);
 vec3 midnight=mix(vec3(.042,.064,.122),vec3(.0025,.007,.025),smoothstep(.02,.78,y));
 midnight+=vec3(.081,.034,.013)*pow(a,6.);
 midnight+=vec3(.032,.044,.078)*cover*min(1.6,.38+field.g);
 return mix(midnight,setting,light.y);
}
vec3 skyColor(vec3 d){
 if(mode==6)return vec3(.17,.224,.28);
 if(mode==5)return vec3(.55);
 vec3 field=driftingCloud(d);
 vec3 daylight=field*mix(vec3(1.,.965,.951),vec3(.92,1.,1.045),smoothstep(.54,.76,sun.y));
 vec3 result=mix(eveningSky(d,field),daylight,light.x);
 float sunGap=length(d-sun),moonGap=length(d+sun);
 float warm=1.-smoothstep(.028,.5,sun.y);
 vec3 solar=mix(vec3(1.,.759,.488),vec3(1.,.303,.071),warm);
 float dayDisc=1.-smoothstep(.009,.0125+.008*warm,sunGap);
 float solarGlow=(.013+.012*warm)/(sunGap*sunGap+.0035);
 result+=solar*smoothstep(-.039,.038,sun.y)*(solarGlow+dayDisc*56.);
 if(light.z>.0&&d.y>.0){
  float cloud=smoothstep(.15,.82,field.r);
  float starsHere=stars(d)*smoothstep(.1,.56,d.y)*(1.-cloud);
  float disc=1.-smoothstep(.017,.0195,moonGap);
  float halo=.00126/(moonGap*moonGap+.0018)+.079*exp(-6.*moonGap);
  vec3 luna=vec3(.59,.758,1.)*halo+vec3(2.74,2.94,3.18)*disc;
  result+=(vec3(.46,.55,.76)*starsHere+luna*(1.-.70*cloud))*light.z;
 }
 vec3 mist=mix(vec3(.104,.09,.134),vec3(.827,.789,.731),light.x);
 mist+=light.y*vec3(.45,.16,.054);
 return mix(mist,result,smoothstep(-.06,.106,d.y));
}
