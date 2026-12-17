// Curved ginkgo leaves in the walking sequence. The branches supply the release points.
// Time, flutter and rotation are deterministic so that the same camera path can be filmed.
import * as T from 'three'
const trees=[[8.03,-3.43],[-7.94,.62],[6.8,8.44],[-3.95,14.9]]
const colors=[0xebbc31,0xe49215,0xf5c74f,0xbc6224,0xc39824]
export function breeze(scene,reflect=false){
 let seed=295
 const rand=()=>((seed=(Math.imul(1664525,seed)+1013904223)>>>0)/4294967296)
 const curl=new T.BufferGeometry()
 const outline=[[-.038,.011,-.046],[-.025,.008,-.067],[-.006,.001,-.074],[0,-.004,-.053],[.009,.001,-.072],[.024,.008,-.069],[.043,.009,-.047]]
 const vert=[0,0,0,...outline.flat(),.0015,0,.027,-.0015,0,.027,-.002,0,.001,.002,0,.001]
 curl.setAttribute('position',new T.Float32BufferAttribute(vert,3))
 curl.setIndex([0,1,2,0,2,3,0,3,4,0,4,5,0,5,6,0,6,7,8,9,10,10,11,8])
 curl.computeVertexNormals()
 const items=Array.from({length:50},(_,i)=>{
  const [x,y]=trees[i%4],angle=rand()*6.283,r=1.32+rand()*1.14
  return {x:x+r*Math.cos(angle),y:y+r*Math.sin(angle),h:3.28+2.31*rand(),offset:rand(),speed:6.8+3.5*rand(),phase:rand()*6.28,spin:rand()*1.9-1.08,size:.62+rand()*.62}
 })
 const fans=new T.InstancedMesh(curl,new T.MeshBasicMaterial({side:T.DoubleSide}),items.length)
 if(reflect)fans.material.onBeforeCompile=shader=>{
  shader.fragmentShader='layout(location=1) out highp vec4 cloudBounce;\n'+shader.fragmentShader.replace('void main() {','void main() {\n cloudBounce=vec4(0.,0.,0.,1.);')
 }
 fans.frustumCulled=false;fans.name='Falling · ginkgo';fans.visible=false
 scene.add(fans)
 const tr=new T.Object3D(),c=new T.Color()
 return time=>{
  fans.visible=time>0
  if(!fans.visible)return
  const fade=Math.min(1,time*3,(21-time)*2)
  for(const [i,q] of items.entries()){
   const t=(time/q.speed+q.offset)%1
   const angle=q.phase+t*17+Math.sin(t*9+q.phase)*.42
   const x=q.x-1.87*t+.39*Math.cos(angle)
   const y=q.y+.48*Math.sin(angle*.61)+.66*t
   const h=q.h*(1.-t)+Math.sin(2.5*angle)*.037
   const air=Math.min(1,t*12,(1.-t)*11)*fade
   tr.position.set(x,h+.03,-y)
   tr.rotation.set(.3+Math.cos(angle)*.9+q.spin*t*6.28,angle*.68,Math.sin(angle*1.31)*.63)
   tr.scale.setScalar(Math.max(.0001,q.size*air))
   tr.updateMatrix();fans.setMatrixAt(i,tr.matrix)
   c.setHex(colors[i%5]).multiplyScalar(.72+Math.sin(angle*.92)*.3)
   fans.setColorAt(i,c)
  }
  fans.instanceMatrix.needsUpdate=true;fans.instanceColor.needsUpdate=true
 }
}
