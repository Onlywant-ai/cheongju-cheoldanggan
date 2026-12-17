// Remove rendering metadata without recompressing or changing the image data.
import {readFileSync,writeFileSync} from 'node:fs'
import {resolve} from 'node:path'
export function clean(p){
 const a=readFileSync(p),r=[a.subarray(0,8)]
 if(a.readUInt32BE(0)!==0x89504e47||a.readUInt32BE(4)!==0x0d0a1a0a)throw Error('Invalid PNG '+p)
 for(let j=8;j+12<=a.length;){
  const k=j+12+a.readUInt32BE(j)
  if(k>a.length)throw Error('Truncated PNG '+p)
  if(!['tEXt','zTXt','iTXt','eXIf'].includes(a.toString('ascii',j+4,j+8)))r.push(a.subarray(j,k))
  j=k
 }
 const data=Buffer.concat(r)
 if(data.toString('ascii',-8+data.length,-4+data.length)!=='IEND')throw Error('Missing IEND '+p)
 if(data.length!==a.length)writeFileSync(p,data)
}
if(process.argv[1]===resolve('tools/png.mjs'))clean(process.argv[2]||'outputs/Cheoldanggan-4K.png')
