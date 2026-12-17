import * as T from 'three'
import {HDRLoader} from 'three/addons/loaders/HDRLoader.js'
import groups from '../assets/city.json'
import images from '../assets/surfaces.json'
import lighting from '../assets/light.json'

export {lighting}
export const sun = new T.Vector3(...lighting.sun)
const yieldFrame=()=>new Promise(r=>setTimeout(r,0))
// Online, load the compressed scene buffers in parallel and report byte
// progress. Offline, the same buffers are embedded in the single HTML file.
const downloads=new Map()
async function preload(progress){
 const manifest=document.getElementById('files')
 if(!manifest)return
 if(location.protocol==='file:')throw Error('오프라인에서는 Cheoldanggan.html을 열어 주세요.')
 const list=JSON.parse(manifest.textContent)
 const total=list.reduce((sum,[,,n])=>sum+n,0)
 let done=0
 const label=document.getElementById('progressTitle')
 await Promise.all(list.map(async([id,url,size])=>{
  const response=await fetch(url,{credentials:'omit'})
  if(!response.ok)throw Error('장면 데이터 '+response.status)
  const reader=response.body.getReader(),buffer=new Uint8Array(size)
  let offset=0
  for(;;){
   const chunk=await reader.read()
   if(chunk.done)break
   buffer.set(chunk.value,offset)
   offset+=chunk.value.length;done+=chunk.value.length
   progress(.04+.46*done/total)
   label.textContent='광장 불러오는 중 · '+Math.floor(done/1e6)+' / '+Math.ceil(total/1e6)+' MB'
  }
  if(offset!==size)throw Error('다운로드가 끝나지 않았습니다. 새로고침해 주세요.')
  downloads.set(id,buffer)
 }))
 label.textContent='청주 용두사지의 가을 하루'
}
function bytes(id){
 if(downloads.has(id)){
  const data=downloads.get(id);downloads.delete(id);return data
 }
 const el=document.getElementById(id), value=el.textContent
 el.remove()
 if(Uint8Array.fromBase64)return Uint8Array.fromBase64(value)
 const bin=atob(value),a=new Uint8Array(bin.length)
 for(let i=0;i<a.length;i++)a[i]=bin.charCodeAt(i)
 return a
}
function inverse(arr,n,w){
 const raw=new Uint8Array(n*w)
 for(let i=0;i<w;i++){
  let prev=0
  for(let j=0,k=i;j<n;j++,k+=w)raw[k]=prev=(prev+arr[i*n+j])&255
 }
 return raw
}
// Each leaf reuses a folded template. Its own root and two axes determine
// its exact size, angle and bend; no billboard ever turns to face the camera.
function leafMesh(packed,m){
 const {outline,faces,st,normals,finish,count,centre,scale,radius}=m.leaves
 if(packed.length!==count*21)throw Error('invalid foliage stream')
 const data=inverse(packed,count,21),v=new DataView(data.buffer)
 const root=new Float32Array(count*3),along=new Float32Array(count*3),across=new Float32Array(count*3)
 const color=new Uint8Array(count*3)
 for(let i=0,x=0,j=0;i<count;i++,j+=21){
  for(let c=0;c<3;c++,x++){
   root[x]=centre[c]+v.getInt16(j+c*2,true)/scale
   along[x]=v.getInt16(j+6+c*2,true)/65536
   across[x]=v.getInt16(j+12+c*2,true)/65536
   color[x]=data[j+18+c]
  }
 }
 const g=new T.InstancedBufferGeometry()
 g.setAttribute('position',new T.Float32BufferAttribute(outline.flat(),3))
 g.setAttribute('uv',new T.Float32BufferAttribute(st.flat(),2))
 g.setAttribute('normal',new T.Float32BufferAttribute(normals.flat(),3))
 g.setAttribute('finish',new T.Uint8BufferAttribute(outline.flatMap(()=>finish),2,true))
 g.setAttribute('leafBase',new T.InstancedBufferAttribute(root,3))
 g.setAttribute('leafAxis',new T.InstancedBufferAttribute(along,3))
 g.setAttribute('leafWing',new T.InstancedBufferAttribute(across,3))
 g.setAttribute('tint',new T.InstancedBufferAttribute(color,3,true))
 g.setIndex(faces.flat())
 g.instanceCount=count
 g.boundingSphere=new T.Sphere(new T.Vector3(...centre),radius)
 return [m,g]
}

async function mesh(chunk,m){
 const stream=new Blob([chunk]).stream().pipeThrough(new DecompressionStream('deflate'))
 const packed=new Uint8Array(await new Response(stream).arrayBuffer())
 if(m.leaves)return leafMesh(packed,m)
 const N=m.vertices, Nindex=m.triangles*3,w=N<65536?2:4
 if(packed.length!==N*23+Nindex*w)throw Error('geometry stream invalid')
 const raw=inverse(packed,N,23),view=new DataView(raw.buffer)
 const indices=inverse(packed.subarray(N*23),Nindex,w)
 const p=new Float32Array(N*3),n=new Int16Array(N*3),v=new Float32Array(N*2)
 const c=new Uint8Array(N*3),rm=new Uint8Array(N*2)
 for(let i=0,j=0,a=0,b=0;i<N;i++,j+=23,a+=3,b+=2){
  p[a]=view.getInt32(j,true)*.00025;p[a+1]=view.getInt32(j+4,true)*.00025;p[a+2]=view.getInt32(j+8,true)*.00025
  let x=view.getInt8(j+12)/127,y=view.getInt8(j+13)/127,z=1-Math.abs(x)-Math.abs(y)
  if(z<0){let tx=(1-Math.abs(y))*(x<0?-1:1);y=(1-Math.abs(x))*(y<0?-1:1);x=tx}
  const inv=32760/Math.sqrt(Math.max(.0001,x*x+y*y+z*z))
  n[a]=x*inv;n[a+1]=y*inv;n[a+2]=z*inv
  v[b]=view.getInt16(j+14,true)/m.scale;v[b+1]=view.getInt16(j+16,true)/m.scale
  c[a]=raw[j+18];c[a+1]=raw[j+19];c[a+2]=raw[j+20];rm[b]=raw[j+21];rm[b+1]=raw[j+22]
 }
 const geo=new T.BufferGeometry()
 geo.setAttribute('position',new T.BufferAttribute(p,3))
 geo.setAttribute('normal',new T.BufferAttribute(n,3,true))
 geo.setAttribute('uv',new T.BufferAttribute(v,2))
 geo.setAttribute('tint',new T.BufferAttribute(c,3,true))
 geo.setAttribute('finish',new T.BufferAttribute(rm,2,true))
 geo.setIndex(new T.BufferAttribute(w===2?new Uint16Array(indices.buffer):new Uint32Array(indices.buffer),1))
 geo.computeBoundingSphere()
 return [m,geo]
}
async function surfaces(status,maxAniso,low){
 const data=bytes('maps'),textures=new Map();let pos=0
 const colors=new Set(groups.map(m=>m.maps.d).filter(Boolean))
 for(let i=0;i<images.length;){
  const next=images.slice(i,i+6)
  await Promise.all(next.map(async([key,size])=>{
   const chunk=data.subarray(pos,pos+size);pos+=size
   const file=new Blob([chunk],{type:'image/webp'})
   const bitmap=await createImageBitmap(file,{imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'})
   const tex=new T.Texture(bitmap)
   if(colors.has(key))tex.colorSpace=T.SRGBColorSpace
   tex.name=key;tex.flipY=false;tex.wrapS=tex.wrapT=T.RepeatWrapping;tex.needsUpdate=true
   tex.anisotropy=Math.min(maxAniso,low?2:/guide|plazatile|gran|epigraph|district/.test(key)?8:4)
   textures.set(key,tex)
  }))
  i+=next.length;status(i/images.length)
 }
 return textures
}
async function model(status){
 const data=bytes('world');let pos=0,all=[]
 for(let i=0;i<groups.length;){
  const next=groups.slice(i,i+5)
  const objs=await Promise.all(next.map(meta=>{
   const chunk=data.subarray(pos,pos+meta.bytes);pos+=meta.bytes
   return mesh(chunk,meta)
  }))
  all.push(...objs);i+=next.length;status(i/groups.length)
  if(i%25===0)await yieldFrame()
 }
 return all
}
export async function read(renderer,low,progress){
 await preload(progress)
 const start=downloads.size ? .5 : .05
 const status=[0,0]
 const paint=(i,x)=>{status[i]=x;progress(start+(.8-start)*(.36*status[0]+.64*status[1]))}
 const [tex,objects]=await Promise.all([surfaces(x=>paint(0,x),renderer.capabilities.getMaxAnisotropy(),low),model(x=>paint(1,x))])
 const hdr=new HDRLoader().parse(bytes('skyHDR').buffer)
 const sky=new T.DataTexture(hdr.data,hdr.width,hdr.height,T.RGBAFormat,hdr.type)
 sky.flipY=true;sky.colorSpace=T.LinearSRGBColorSpace;sky.magFilter=sky.minFilter=T.LinearFilter;sky.wrapS=T.RepeatWrapping;sky.needsUpdate=true
 const [x,y,z]=lighting.grid,morning=bytes('probes'),other=bytes('seasons')
 if(morning.length!==x*y*z*24||other.length!==morning.length*3)throw Error('missing irradiance')
 const probes=new Uint8Array(morning.length*4)
 probes.set(morning);probes.set(other,morning.length)
 const grid=new T.Data3DTexture(probes,6*x,y,z*4)
 grid.minFilter=grid.magFilter=T.LinearFilter;grid.needsUpdate=true
 return {tex,objects,sky,grid}
}
