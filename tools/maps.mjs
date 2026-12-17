// Transcode texture maps for GPU upload. The packed master keeps the source resolutions.
import {readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs'
import {execFileSync} from 'node:child_process'
const path='.work/webp/'
mkdirSync(path,{recursive:true})
const textures=JSON.parse(readFileSync('.work/raw/manifest.json')).textures
const chunks=[],metadata=[]
for(const [key,file] of Object.entries(textures)){
 const first=/iron|plazatile|post_|district|blade|moru|gran[wdl]_|guide|epigraph/.test(key)
 const maxSize=/guide/.test(key)?2400:/plazatile|epigraph|post_d|iron_d|iron_n|district|moru|blade|panels_d|arcade[SW]/.test(key)?2048:/_r[.]/.test(key)?512:/gran|cover|pave|oak|pitfloor|bark|tile|plank|windows|banner|signs|inside_|poster|menu|shop|moru|blade|lavender/.test(key)?1024:512
 const name=path+key+'.webp'
 if(!existsSync(name)||process.argv.includes('refresh'))execFileSync('ffmpeg',['-v','error','-y','-i',file,'-vf',"scale='min(iw,"+maxSize+")':'min(ih,"+maxSize+")':force_original_aspect_ratio=decrease:flags=lanczos",'-c:v','libwebp','-quality',first?'90':'83','-compression_level','4','-threads','2',name],{stdio:'inherit'})
 const bytes=readFileSync(name);metadata.push([key,bytes.length]);chunks.push(bytes)
}
writeFileSync('assets/surfaces.bin',Buffer.concat(chunks));writeFileSync('assets/surfaces.json',JSON.stringify(metadata))
console.log(metadata.length,'maps',Math.round(Buffer.concat(chunks).length/1e4)/100,'MB')
