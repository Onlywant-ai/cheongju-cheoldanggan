import * as T from 'three'
import {read,lighting,sun} from './read.js'
import {breeze} from './autumn.js'
import material from './surface.glsl'
import frame from './camera.glsl'
import skyFn from './sky.glsl'
import windFn from './wind.glsl'
import lamps from './lamps.glsl'
import {lampsAtNight} from './lamps.js'
import {dayUniforms} from './day.js'
import {bloom} from './glow.js'

const uniforms=object=>Object.fromEntries(Object.entries(object).map(([k,value])=>[k,{value}]))
const kinds=['flat','wet','iron','type','stone','bronze','leaf','clear','window','guide','broadleaf','frond','blade','mulch']
const leafFrame=`
attribute vec3 leafBase,leafAxis,leafWing;
vec3 leafPoint(vec3 p){
 vec3 ridge=normalize(cross(leafWing,leafAxis))*length(leafAxis);
 return leafBase+leafAxis*p.x+leafWing*p.y+ridge*p.z;
}
`
const vertex=windFn+'\n#ifdef TREE_LEAF\n'+leafFrame+'\n#endif\n'+`
attribute vec3 tint;
attribute vec2 finish;
varying vec3 P,N,tone;
varying vec2 st,rm;
void main(){
 #ifdef TREE_LEAF
 P=rustle(leafPoint(position),uv);
 N=normalize(leafAxis)*normal.x+normalize(leafWing)*normal.y+normalize(cross(leafWing,leafAxis))*normal.z;
 #else
 P=rustle(position,uv);N=normal;
 #endif
 tone=tint*tint;rm=finish;st=uv;
 gl_Position=projectionMatrix*modelViewMatrix*vec4(P,1.);
}`
function solid(a){
 const tex=new T.DataTexture(Uint8Array.from(a),1,1)
 tex.needsUpdate=true;return tex
}
function variations(){
 let seed=54325,N=512
 const rng=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 const grid=[6,13,29,67,142,273].map(n=>{
  const a=Float32Array.from({length:n*n},rng)
  const at=(x,y)=>a[(y%n)*n+(x%n)],s=t=>t*t*(3-2*t),lerp=(q,b,t)=>q+t*(b-q)
  return (u,v)=>{
   const x=Math.floor(n*u),y=Math.floor(n*v),fx=s(u*n-x),fy=s(v*n-y)
   return lerp(lerp(at(x,y),at(x+1,y),fx),lerp(at(x,y+1),at(x+1,y+1),fx),fy)
  }
 })
 const out=new Uint8Array(N*N*4)
 for(let y=0,i=0;y<N;y++)for(let x=0;x<N;x++,i+=4){
  const u=x/N,v=y/N
  const a=grid[0](u,v),b=grid[1](u,v),c=grid[2](u,v),d=grid[3](u,v),e=grid[4](u,v),f=grid[5](u,v)
  out[i]=255*(.33*a+.28*b+.16*c+.124*d+.076*e+.03*f)
  out[i+1]=255*(.12*a+.23*c+.21*e+.18*d+.11*f+.15*rng());out[i+2]=255*rng();out[i+3]=255
 }
 const tex=new T.DataTexture(out,N,N)
 tex.magFilter=T.LinearFilter;tex.minFilter=T.LinearMipMapLinearFilter;tex.generateMipmaps=true
 tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.needsUpdate=true
 return tex
}
function target(w,h,samples,linear=true,reflect=false){
 const rt=new T.WebGLRenderTarget(w,h,{count:reflect?2:1,type:linear?T.HalfFloatType:T.UnsignedByteType,samples,depthBuffer:true})
 rt.depthTexture=new T.DepthTexture(w,h,T.UnsignedIntType)
 return rt
}
// Match wind and occlusion in the shadow pass. A second scene shares all
// buffers. It only draws opaque casters, with no texture or lighting work.
function createShadow(renderer,casters,direction,size){
 const cam=new T.OrthographicCamera(-21,21,21,-21,.5,215)
 const dest=new T.Vector3(0,3.6,-1.6)
 const vp=new T.Matrix4()
 const texture=new T.DepthTexture(size,size,T.UnsignedIntType)
 texture.compareFunction=T.LessEqualCompare;texture.magFilter=texture.minFilter=T.LinearFilter
 const rt=new T.WebGLRenderTarget(size,size,{depthTexture:texture,depthBuffer:true,format:T.RedFormat})
 function bake(){
  cam.position.copy(direction).multiplyScalar(105).add(dest);cam.lookAt(dest);cam.updateMatrixWorld()
  vp.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse)
  renderer.setRenderTarget(rt);renderer.render(casters,cam);renderer.setRenderTarget(null)
 }
 return {map:texture,vp,bake}
}
export async function engine(canvas,progress){
 const low=matchMedia('(pointer:coarse)').matches||innerWidth<680
 const gl=new T.WebGLRenderer({canvas,alpha:false,antialias:false,powerPreference:'high-performance',preserveDrawingBuffer:false})
 const hdr=gl.extensions.has('EXT_color_buffer_float')
 gl.toneMapping=T.AgXToneMapping;gl.toneMappingExposure=1.06
 gl.autoClear=true;gl.setClearColor(0,0)
 const reflect=hdr&&!low&&gl.getContext().getParameter(gl.getContext().MAX_DRAW_BUFFERS)>=2
 const scene=new T.Scene(),casters=new T.Scene(),cam=new T.PerspectiveCamera(53,1,.06,430)
 const {objects,tex,grid,sky}=await read(gl,low,progress)
 const flow=new T.Vector3(0,-96,0)
 const day=dayUniforms(sun)
 const clock=uniforms(day.values)
 const size=Math.min(gl.capabilities.maxTextureSize,low?2048:4096)
 const light=createShadow(gl,casters,day.values.keyDir,size)
 const common={...clock,...uniforms({mode:0,flow,sky,windTime:-1,bounce:grid,countP:new T.Vector3(...lighting.grid),spacing:lighting.cell,
  origin:new T.Vector3(...lighting.origin),noiseTex:variations(),lightMatrix:light.vp,shadowPx:1/size,sMap:light.map,
  hasEnv:0,reflection:null,evening:null,engraving:tex.get('epigraph.png')})}
 const white=solid([255,255,255,255]),normal=solid([128,128,255,255])
 const detail=[],meshes=[]
 const depthMaterials=new Map()
 const shader=skyFn+material.replace('#include <plaza_lamps>',lamps)
 for(const [m,geo] of objects){
  const clear=m.style==='clear'
  const wall=({ 'panels_d.jpg':1,'windows_d.jpg':2,'arcadeW_d.jpg':3,'arcadeS_d.jpg':3 })[m.maps.d]||0
  const flex=new T.Vector2(...m.flex)
  if(flex.x>0)geo.boundingSphere.radius+=.3
  const defines=reflect?{CLOUD_REFLECTION:1}:{}
  if(m.leaves)defines.TREE_LEAF=1
  const mat=new T.ShaderMaterial({defines,uniforms:{...common,...uniforms({
   paint:tex.get(m.maps.d)||white,relief:tex.get(m.maps.n)||normal,roughTex:tex.get(m.maps.r)||white,flex,wall,lamp:m.lamp,
   normalScale:m.maps.n?m.strength:0,roughPresent:+!!m.maps.r,hasPaint:+!!m.maps.d,style:kinds.indexOf(m.style),power:m.power,
   inside:+(m.layer==='inside'),block:+(['block','city'].includes(m.layer))
  })},vertexShader:vertex,fragmentShader:shader,side:T.DoubleSide,transparent:clear,depthWrite:!clear,forceSinglePass:true})
  const ob=new T.Mesh(geo,mat);ob.name=m.layer+' · '+m.style;ob.userData=m;scene.add(ob);meshes.push(ob)
  if(m.layer==='detail')detail.push(ob)
  if(!clear){
   const ident=m.flex.join(',')+(m.leaves?'L':'')
   if(!depthMaterials.has(ident)){
    const pos=m.leaves?'rustle(leafPoint(position),uv)':flex.x>0?'rustle(position,uv)':'position'
    depthMaterials.set(ident,new T.ShaderMaterial({side:T.DoubleSide,colorWrite:false,
     uniforms:{windTime:common.windTime,flex:{value:flex}},
     vertexShader:windFn+(m.leaves?leafFrame:'')+'void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4('+pos+',1.);}',
     fragmentShader:'void main(){gl_FragColor=vec4(0.);}'
    }))
   }
   const shadow=new T.Mesh(geo,depthMaterials.get(ident));casters.add(shadow)
   if(m.layer==='detail')detail.push(shadow)
  }
 }
 await progress(.84)
 const fixtures=uniforms(lampsAtNight(gl,casters,low))
 for(const ob of meshes)Object.assign(ob.material.uniforms,fixtures)
 // Leave clear sky at zero in both captures. The camera pass adds the
 // current sun, moon and drifting sky to the unoccluded reflection rays.
 function captureAt(hour){
  day.set(hour);light.bake()
  const maps=new T.WebGLCubeRenderTarget(low?192:384,{type:hdr?T.HalfFloatType:T.UnsignedByteType,minFilter:T.LinearMipMapLinearFilter,generateMipmaps:true})
  const capture=new T.CubeCamera(.08,380,maps)
  capture.position.set(.76,1.86,2.48);capture.update(gl,scene)
  return maps.texture
 }
 const night=captureAt(22),morning=captureAt(9)
 common.reflection.value=morning;common.evening.value=night;common.hasEnv.value=1
 await progress(.94)
 const samples=gl.capabilities.maxSamples>=4&&!low&&hdr?4:0
 const plate=target(2,2,samples,hdr,reflect)
 const halo=bloom(gl,plate,hdr)
 const screen=new T.Scene(),flat=new T.OrthographicCamera(-1,1,1,-1,0,1)
 const viewRay=new T.Matrix4()
 const pass={...clock,...uniforms({mode:0,sky,flow,viewRay,nearGlow:halo.soft,wideGlow:halo.wide,mirror:plate.textures[1]||white,plate:plate.texture,zmap:plate.depthTexture,
  pitch:new T.Vector2(),nearD:cam.near,farD:cam.far,lens:1,film:1,ao:.91})}
 const quad=new T.Mesh(new T.PlaneGeometry(2,2),new T.ShaderMaterial({
  defines:reflect?{CLOUD_REFLECTION:1}:{},uniforms:pass,
  vertexShader:`uniform mat4 viewRay;varying vec2 st;varying vec3 ray;
   void main(){st=uv;gl_Position=vec4(position.xy,0.,1.);ray=(viewRay*vec4(position.xy,1.,1.)).xyz;}`,
  fragmentShader:skyFn+frame,depthTest:false,depthWrite:false
 }))
 screen.add(quad)
 const wind=breeze(scene,reflect)
 let w=0,h=0,ratio=1,hidden=false,rebake=false,currentHour=9
 function resize(width=innerWidth,height=innerHeight){
  ratio=Math.min(devicePixelRatio,low?1.5:2,Math.sqrt((low?1350000:3740000)/(width*height)))
  w=Math.round(width*ratio);h=Math.round(height*ratio)
  gl.setSize(w,h,false);cam.aspect=width/height;cam.updateProjectionMatrix()
  plate.setSize(w,h);pass.pitch.value.set(1/w,1/h)
 }
 function weather(hour,seconds){
  if(currentHour!==hour||seconds!==common.windTime.value){
   currentHour=hour;day.set(hour);common.windTime.value=seconds
   rebake=true
  }
 }
 function draw(mode=0,from=0,to=1){
  if(hidden!==(mode===4)){
   hidden=mode===4;detail.forEach(o=>o.visible=!hidden);rebake=true
  }
  if(rebake){light.bake();rebake=false}
  common.mode.value=pass.mode.value=mode;pass.film.value=mode===5||mode===6?0:1;pass.ao.value=mode===2?.06:.91
  pass.lens.value=h*.5/Math.tan(cam.fov*Math.PI/360)
  viewRay.copy(cam.matrixWorld).setPosition(0,0,0).multiply(cam.projectionMatrixInverse)
  gl.setRenderTarget(plate);gl.render(scene,cam)
  if(pass.film.value&&day.values.light.w>.001)halo.refresh()
  present(from,to)
 }
 function clouds(seconds){
  const t=seconds%96
  flow.set(t,t-96,T.MathUtils.smoothstep(t,22,74))
 }
 function present(from=0,to=1){
  gl.setRenderTarget(null)
  // Restrict just the final composite, so shadows and bloom sample the full
  // frame and the two views meet on the same pixel without a canvas readback.
  const split=from>0||to<1
  if(split){
   const x=Math.round(w*from)
   gl.setScissor(x,0,Math.round(w*to)-x,h)
   gl.setScissorTest(true)
  }
  gl.render(screen,flat)
  if(split)gl.setScissorTest(false)
 }
 resize()
 return {cam,gl,scene,draw,present,weather,clouds,resize,low,wind,info:{reflect,hdr,samples,size,
  triangles:objects.reduce((a,[m])=>a+m.triangles,0),batches:objects.length,fixtures:fixtures.lampPos.value.length,
  movingBatches:objects.filter(([m])=>m.flex[0]>0).length}}
}
