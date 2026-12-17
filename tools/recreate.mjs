// Rebuild from the self-contained Blender file distributed with this version.
import {execFileSync} from 'node:child_process'
import {existsSync,mkdirSync} from 'node:fs'
import {resolve} from 'node:path'
const action=process.argv[2],args=process.argv.slice(3)
const node=process.execPath,py=process.env.PYTHON||'python'
const blender=process.env.BLENDER||'blender'
const file='outputs/Cheoldanggan.blend'
for(const d of ['.work','outputs','docs','assets'])mkdirSync(d,{recursive:true})
const run=(exe,...a)=>execFileSync(exe,a,{stdio:'inherit',windowsHide:true})
function render(scene,script,...flags){
 if(!existsSync(scene))throw Error('Missing scene: '+scene)
 run(blender,'--background','--factory-startup','--disable-autoexec',resolve(scene),'--python-exit-code','1','--python-expr',"import sys,os;sys.path.insert(0,os.path.abspath('tools'))",'-P','tools/'+script+'.py','--',...flags)
}
function extract(){
 render(file,'extract')
 run(py,'tools/fixture_check.py')
 run(py,'tools/pack_geo.py')
 run(node,'tools/maps.mjs','refresh')
}
function rebuild(){
 extract()
 run(node,'tools/bake.mjs',String(process.env.SAMPLES||1536))
 run(node,'tools/bundle.mjs')
}
function photos(){
 render(file,'photos',...args)
 run(node,'tools/png.mjs',args.includes('preview')?'.work/plaza-preview.png':'outputs/Cheoldanggan-4K.png')
 if(!args.includes('preview'))run('ffmpeg','-v','error','-y','-i','outputs/Cheoldanggan-4K.png','-map_metadata','-1','-vf','scale=1600:900:flags=lanczos','-q:v','2','-frames:v','1','docs/plaza.jpg')
}
switch(action){
 case 'study':render(file,'check_study',...args);break
 case 'extract':extract();break
 case 'rebuild':rebuild();break
 case 'photos':photos();break
 default:throw Error('Use study, extract, rebuild or photos.')
}
