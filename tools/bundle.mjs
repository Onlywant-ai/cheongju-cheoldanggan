// Build both the standalone download and the GitHub Pages entry point.
import {build} from 'esbuild'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
const result=await build({entryPoints:['src/main.js'],bundle:true,write:false,format:'iife',target:'es2022',loader:{'.glsl':'text'},minify:true,legalComments:'inline',charset:'utf8',sourcemap:false})
const text=path=>readFileSync(path,'utf8')
const shell=text('src/shell.html')
 .replace('/*STYLE*/',()=>text('src/style.css')+text('src/arrival.css'))
 .replace('<!--TITLE-->',()=>text('source/title.svg'))
 .replace('/*THREE*/',()=>text('THREE-LICENSE.txt'))
const url=(path,bytes)=>path+'?v='+createHash('sha256').update(bytes).digest('hex').slice(0,12)
function arrival(offline){
 return text('src/arrival.js').replace(/\/\*(DAY|NIGHT)\*\//g,(_,name)=>{
  const path='source/arrival-'+name.toLowerCase()+'.webp',bytes=readFileSync(path)
  return offline?'data:image/webp;base64,'+bytes.toString('base64'):url(path,bytes)
 })
}
const blobs=[['maps','assets/surfaces.bin'],['skyHDR','source/cloud.hdr'],['world','assets/city.bin'],['probes','assets/bounce.bin'],['seasons','assets/sunpath.bin']].map(([id,file])=>[id,file,readFileSync(file)])
function page(data,offline){
 return shell.replace('/*ARRIVAL*/',()=>arrival(offline)).replace('<!--BINARY-->',()=>data).replace('/*APP*/',()=>result.outputFiles[0].text.replace(/<\/script/gi,'<\\/script'))
}
const embedded=blobs.map(([id,,bytes])=>'<script id="'+id+'" type="application/octet-stream">'+bytes.toString('base64')+'</script>').join('\n')
const files=blobs.map(([id,path,bytes])=>[id,url(path,bytes),bytes.length])
const manifest='<script id="files" type="application/json">'+JSON.stringify(files)+'</script>'
mkdirSync('outputs',{recursive:true})
for(const [name,contents] of [['outputs/Cheoldanggan.html',page(embedded,true)],['index.html',page(manifest,false)]]){
 writeFileSync(name,contents)
 console.log(name,Math.round(Buffer.byteLength(contents)/1e4)/100,'MB')
}
