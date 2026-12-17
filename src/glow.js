import * as T from 'three'

// A soft, low-resolution halo for the lamps after dusk. The two Gaussian
// radii share a single prefiltered source. Disabling light skips all passes.
export function bloom(renderer,input,hdr){
 const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,0,1)
 const create=()=>new T.WebGLRenderTarget(2,2,{type:hdr?T.HalfFloatType:T.UnsignedByteType,depthBuffer:false,stencilBuffer:false})
 const seed=create(),swap=create(),soft=create(),wide=create()
 const uniforms={src:{value:null},stepPx:{value:new T.Vector2()},prefilter:{value:0}}
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
  depthTest:false,depthWrite:false,uniforms,
  vertexShader:`varying vec2 st;void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);}`,
  fragmentShader:`
  uniform sampler2D src;
  uniform vec2 stepPx;
  uniform float prefilter;
  varying vec2 st;
  vec3 tap(vec2 p){
   vec3 c=texture2D(src,p).rgb;
   float l=max(c.r,max(c.g,c.b));
   return c*(max(0.,min(l,8.)-.53)/max(.001,l));
  }
  void main(){
   vec2 s=stepPx;
   vec3 glow;
   if(prefilter>.5){
    glow=.25*(tap(st+s)+tap(st-s)+tap(st+vec2(s.x,-s.y))+tap(st+vec2(-s.x,s.y)));
   }else{
    glow=texture2D(src,st).rgb*.227027;
    glow+=(texture2D(src,st+s*1.384615).rgb+texture2D(src,st-s*1.384615).rgb)*.316216;
    glow+=(texture2D(src,st+s*3.23077).rgb+texture2D(src,st-s*3.23077).rgb)*.07027;
   }
   gl_FragColor=vec4(glow,1.);
  }`
 }))
 scene.add(quad)
 function paint(a,b,x,y,bright=0){
  uniforms.src.value=a.texture;uniforms.stepPx.value.set(x/a.width,y/a.height);uniforms.prefilter.value=bright
  renderer.setRenderTarget(b);renderer.render(scene,cam)
 }
 function refresh(){
  const w=Math.max(2,Math.ceil(input.width/4)),h=Math.max(2,Math.ceil(input.height/4))
  for(const b of [seed,swap,soft,wide])b.setSize(w,h)
  paint(input,seed,1,1,1)
  paint(seed,swap,1.15,0);paint(swap,soft,0,1.15)
  paint(soft,swap,3.3,0);paint(swap,wide,0,3.3)
 }
 return {soft:soft.texture,wide:wide.texture,refresh}
}
