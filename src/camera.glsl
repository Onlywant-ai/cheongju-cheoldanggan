// Screen-space contact shading using linearized z, with a constrained bloom radius.
varying vec2 st;
varying vec3 ray;
#ifdef CLOUD_REFLECTION
 uniform sampler2D mirror;
#endif
uniform sampler2D plate,zmap,nearGlow,wideGlow;
uniform vec2 pitch;
uniform float lens,nearD,farD,film,ao;
float depthAt(vec2 uv){
 float v=texture2D(zmap,uv).r;
 return nearD*farD/(farD-(farD-nearD)*v);
}
float hash(vec2 f){return fract(52.982*(fract(dot(f,vec2(.06711,.005837)))));}
vec2 turn(vec2 d){return mat2(.62349,.78183,-.78183,.62349)*d;}
float obscurance(float z){
 // Paired opposed taps reject planar slopes.
 float samples=0.;
 float r=clamp(.237*lens/z,1.25,52.);
 float angle=hash(floor(st/pitch))*1.9;
 vec2 d=vec2(cos(angle),sin(angle));
 for(int j=0;j<7;j++){
  float scale=.146+.136*float(j);
  vec2 v=d*r*scale*pitch;
  vec2 t=z-vec2(depthAt(st+v),depthAt(st-v));
  vec2 w=smoothstep(.015,.46,abs(t));
  vec2 m=clamp(t/(.287*scale+.006),-.96,.96)*(1.-w);
  samples+=clamp(m.x+m.y-.026,0.,.93);
  d=turn(d);
 }
 return 1.-min(.39,samples*.108);
}
void main(){
 vec4 layer=texture2D(plate,st);
 vec3 c=layer.rgb;
 // Transparent sky pixels remain clear in the cached geometry target.
 if(layer.a<.9999)c+=(1.-layer.a)*skyColor(normalize(ray));
 #ifdef CLOUD_REFLECTION
  vec3 bounce=texture2D(mirror,st).rgb;
  if(bounce.z>.002){
   vec2 v=bounce.xy/bounce.z;float d=dot(v,v);
   vec3 dir=vec3(2.*v.x,1.-d,2.*v.y)/(1.+d);
   c+=min(skyColor(dir),vec3(8.))*bounce.z;
  }
 #endif
 float z=depthAt(st);
 if(z<64.&&ao>0.)c*=mix(1.,obscurance(z),ao);
 if(film>.1){
  vec3 glow=vec3(0.);vec2 d=vec2(1.,0.);
  for(int j=0;j<7;j++){
   vec2 p=d*pitch*vec2(4.75);
   vec3 v=texture2D(plate,st+p).rgb;
   glow+=max(min(v,vec3(6.))-vec3(1.485),vec3(0.));
   d=turn(d);
  }
  c+=glow*mix(.016,.006,light.w);
  if(light.w>.001){
   c+=light.w*(.135*texture2D(nearGlow,st).rgb+.227*texture2D(wideGlow,st).rgb);
  }
  c*=1.037-.21*dot(st-.5,st-.5);
 }
 gl_FragColor=vec4(max(c,vec3(0.)),1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 gl_FragColor.rgb=clamp((gl_FragColor.rgb-.44)*1.135+.44,0.,1.);
 gl_FragColor.rgb+=(hash(st/pitch)-.5)*.002;
}
