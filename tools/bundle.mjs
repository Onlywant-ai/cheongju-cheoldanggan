// Build both the standalone download and the GitHub Pages entry point.
import {build} from 'esbuild'
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs'
import {createHash} from 'node:crypto'
const result=await build({entryPoints:['src/main.js'],bundle:true,write:false,format:'iife',target:'es2022',loader:{'.glsl':'text'},minify:true,legalComments:'inline',charset:'utf8',sourcemap:false})
const shell=readFileSync('src/shell.html','utf8').replace('/*STYLE*/',()=>readFileSync('src/style.css','utf8')).replace('/*THREE*/',()=>readFileSync('THREE-LICENSE.txt','utf8'))
const blobs=[['maps','assets/surfaces.bin'],['skyHDR','source/cloud.hdr'],['world','assets/city.bin'],['probes','assets/bounce.bin'],['seasons','assets/sunpath.bin']].map(([id,file])=>[id,file,readFileSync(file)])
function page(data){
 return shell.replace('<!--BINARY-->',()=>data).replace('/*APP*/',()=>result.outputFiles[0].text.replace(/<\/script/gi,'<\\/script'))
}
const embedded=blobs.map(([id,,bytes])=>'<script id="'+id+'" type="application/octet-stream">'+bytes.toString('base64')+'</script>').join('\n')
const files=blobs.map(([id,path,bytes])=>[id,path+'?v='+createHash('sha256').update(bytes).digest('hex').slice(0,12),bytes.length])
const manifest='<script id="files" type="application/json">'+JSON.stringify(files)+'</script>'
mkdirSync('outputs',{recursive:true})
for(const [name,contents] of [['outputs/Cheoldanggan.html',page(embedded)],['index.html',page(manifest)]]){
 writeFileSync(name,contents)
 console.log(name,Math.round(Buffer.byteLength(contents)/1e4)/100,'MB')
}
