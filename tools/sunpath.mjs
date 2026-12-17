// Reuse the original diffuse scene and BVH tracer. Keep the established
// 09:00 solution, add overhead sun, western sun and sky-only irradiance.
import {execFileSync} from 'node:child_process'
import {resolve} from 'node:path'
import {readFileSync,writeFileSync,renameSync} from 'node:fs'
const config=JSON.parse(readFileSync('assets/light.json','utf8'))
const {sun,key,grid,triangles,cell,origin}=config
const noonH=Math.SQRT2*sun[1]
const fields=[
 [[0,noonH,Math.sqrt(1-noonH*noonH)],[8.86,7.85,6.81]],
 [[-sun[0],sun[1],sun[2]],key],
 [[0,-1,0],[0,0,0]]
]
const target=resolve('.work',process.platform==='win32'?'bounce.exe':'bounce')
const mesh=readFileSync('.work/reflectors.bin')
const caches=[]
for(const [dir,watts] of fields){
 const info=new Float32Array([...grid,cell,...origin,...dir,...watts,Number(process.argv[2]||1536),triangles])
 writeFileSync('.work/time.bin',Buffer.concat([Buffer.from(info.buffer),mesh]))
 execFileSync(target,['.work/time.bin','.work/skyprobe.bin'],{stdio:'inherit'})
 const b=readFileSync('.work/skyprobe.bin')
 if(b.length!==grid[0]*grid[1]*grid[2]*24)throw Error('Incomplete time sample')
 caches.push(b)
}
writeFileSync('.work/sunpath.bin',Buffer.concat(caches));renameSync('.work/sunpath.bin','assets/sunpath.bin')
