import * as T from 'three'
import lamps from '../source/lamps.json'

// Each fixture has its own projection. All twenty-four share a single depth atlas.
// Static architecture casts the lamp shadows. The sun and moon use a separate
// map rebuilt with the live wind deformation.
export function lampsAtNight(renderer,world,low){
 const size=low?256:512,cols=6,rows=4
 const texture=new T.DepthTexture(size*cols,size*rows,T.UnsignedIntType)
 texture.compareFunction=T.LessEqualCompare;texture.magFilter=texture.minFilter=T.LinearFilter
 const rt=new T.WebGLRenderTarget(size*cols,size*rows,{format:T.RedFormat,depthTexture:texture,depthBuffer:true})
 const lampPos=[],lampRGB=[],lampAxis=[],lampMatrix=[]
 const camera=new T.PerspectiveCamera()
 const saved=renderer.autoClear
 renderer.autoClear=false;renderer.setRenderTarget(rt);renderer.clear()
 const material=new T.MeshBasicMaterial({side:T.DoubleSide,colorWrite:false})
 world.overrideMaterial=material
 for(const [i,[,pos,aim,rgb,far,fov]] of lamps.entries()){
  camera.near=.12;camera.far=far;camera.fov=fov;camera.aspect=1
  camera.position.fromArray(pos);camera.lookAt(...aim);camera.updateProjectionMatrix();camera.updateMatrixWorld()
  lampMatrix.push(new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse))
  lampPos.push(new T.Vector4(...pos,1/(far*far)))
  const dir=new T.Vector3().fromArray(aim).sub(camera.position).normalize()
  lampAxis.push(new T.Vector4(dir.x,dir.y,dir.z,Math.cos(fov*Math.PI/360)))
  lampRGB.push(new T.Vector4(...rgb,Math.cos(fov*Math.PI/((i>=4&&i<8||i>=20)?812:535))))
  renderer.setViewport(i%cols*size,Math.floor(i/cols)*size,size,size)
  renderer.render(world,camera)
 }
 world.overrideMaterial=null
 renderer.setViewport(0,0,renderer.domElement.width,renderer.domElement.height)
 renderer.setRenderTarget(null);renderer.autoClear=saved;material.dispose()
 return {lampMap:rt.depthTexture,lampPos,lampAxis,lampRGB,lampMatrix,lampPx:1/size}
}
